"""Hogares independientes de la afiliación y la titularidad."""

from .society import record
from . import gobierno

NAMES = (
    "Rojas",
    "Suárez",
    "Díaz",
    "Pérez",
    "Mora",
    "Castro",
    "Luna",
    "Torres",
    "Vega",
    "Ríos",
    "Gómez",
    "García",
    "Pardo",
    "Reyes",
    "Arias",
    "Silva",
    "Cruz",
    "León",
    "Muñoz",
    "Peña",
)
SITES = [
    (13.6, 4.84),
    (16.15, 4.84),
    (18.7, 4.84),
    (18.9, 0.4),
    (14.5, -4),
    (17.1, -4.7),
    (25, 14.8),
    (30, 14.8),
    (35, 14.8),
    (40, 14.8),
]


def setup(w):
    if "homes" not in w:
        w["schema"] = 5
        w["homes"] = [
            dict(
                id=i + 1,
                name=name,
                x=x * (-1 if i < 10 else 1),
                y=y,
                side=i // 10,
                shared=0,
            )
            for i, name in enumerate(NAMES)
            for x, y in [SITES[i % 10]]
        ]
        for side, g in enumerate(w["society"]["groups"]):
            for index, person in enumerate(g["members"]):
                f = next(a for a in w["farmers"] if a["id"] == person)
                f["home"] = side * 10 + (index // 5 * 2 + int(index % 5 >= 3)) % 10 + 1
    refresh(w)


def refresh(w):
    for h in w["homes"]:
        h["members"] = [a["id"] for a in w["farmers"] if a.get("home") == h["id"]]
    for f in w["farmers"]:
        if not f.get("home"):
            home = min(
                w["homes"],
                key=lambda h: (
                    h.get("district", 0) != f.get("district", 0),
                    h["side"] != f["community"],
                    len(h["members"]),
                    h["id"],
                ),
            )
            home["members"].append(f["id"])
            f["home"] = home["id"]
        home = w["homes"][f["home"] - 1]
        f.update(homeX=home["x"], homeY=home["y"])
        f.setdefault("earnings", 0)


def share(w):
    people = {a["id"]: a for a in w["farmers"]}
    total = 0
    for h in w["homes"]:
        members = [people[i] for i in h["members"]]
        if not members:
            continue
        pool = 0
        for f in members:
            amount = min(f["cash"], f["earnings"] * 0.5)
            f["cash"] -= amount
            f["earnings"] = 0
            pool += amount
        for f in members:
            f["cash"] += pool / len(members)
        h["shared"] += pool
        total += pool
    if total:
        record(w, f"Fondos familiares · {total:.1f} UM repartidas en los hogares")


def needs(person):
    """Minutos de cuidado directo del escenario, sin pretensión clínica."""
    age = person["age"]
    return (
        300
        if age < 2
        else 180
        if age < 6
        else 90
        if age < 12
        else 45
        if age < 18
        else person.get("support", 0)
    )


def census(w):
    if "care" not in w:
        w["schema"] = 6
        w["care"] = dict(
            rate=0.5,
            allowance=False,
            paid=0,
            minutes=0,
            unmet=0,
            start=w["day"],
            partial=w["minute"] > 360,
        )
    for h in w["homes"]:
        if "relatives" not in h:
            h.update(relatives=[], provided=0, yesterday=None)
            if h["members"]:
                i = h["id"] - 1
                age = (0, 3, 8, 15, 1, 5, 10, 16, 6, 12)[i % 10]
                h["relatives"].append(dict(role="Hija" if i % 2 else "Hijo", age=age))
                if i % 4 == 1:
                    h["relatives"].append(
                        dict(
                            role="Abuela" if i % 8 == 1 else "Abuelo",
                            age=78 + i % 6,
                            support=120,
                        )
                    )
        h["target"] = sum(map(needs, h["relatives"]))
    for a in w["farmers"]:
        h = w["homes"][a["home"] - 1]
        if "role" not in a:
            i = h["members"].index(a["id"])
            third = ("Hija adulta", 21) if h["id"] % 4 == 3 else ("Abuelo", 67)
            role, age = (
                [("Papá", 43), ("Mamá", 41), third][i] if i < 3 else ("Familiar", 32)
            )
            a.update(role=role, age=age, careToday=0, careTotal=0)


def schedule(w):
    people = {a["id"]: a for a in w["farmers"]}
    t = w["minute"]
    for a in people.values():
        a["careDuty"] = False
    if t == 0:
        for h in w["homes"]:
            missing = max(0, h["target"] - h["provided"])
            partial = w["care"].get("partial", False)
            if not partial:
                w["care"]["unmet"] += missing
            h["yesterday"] = dict(
                served=h["provided"], missing=missing, partial=partial
            )
            h["provided"] = 0
        w["care"]["partial"] = False
        for a in people.values():
            a["careToday"] = 0
        if "lab" in w:
            from .lifecourse import birthdays

            birthdays(w)
            census(w)
        elif (w["day"] - w["care"]["start"]) % 365 == 0:
            for p in [
                *people.values(),
                *(r for h in w["homes"] for r in h["relatives"]),
            ]:
                p["age"] += 1
                if p["age"] == 18:
                    p["role"] += " adulto" if p["role"] == "Hijo" else " adulta"
            census(w)
    if not (360 <= t < 720 or 840 <= t < 1080):
        return
    for h in w["homes"]:
        if h["provided"] >= h["target"] or not h["members"]:
            continue
        # Cada bloque dura hasta dos horas efectivas, sin contar desplazamientos.
        eligible = [
            people[i] for i in h["members"] if people[i].get("energy", 90) >= 18
        ]
        if not eligible:
            continue
        eligible.sort(key=lambda a: a["id"])
        pick = (w["day"] - 1 + h["provided"] // 120) % len(eligible)
        eligible[pick]["careDuty"] = True


def count(w):
    care = w["care"]
    gov = w["society"]["state"]
    for a in w["farmers"]:
        if a["action"] != "Cuidando":
            continue
        h = w["homes"][(a.get("helpHome") or a["home"]) - 1]
        h["provided"] += 1
        a["careToday"] += 1
        a["careTotal"] += 1
        care["minutes"] += 1
        if care["allowance"] and a["careToday"] % 60 == 0:
            amount = min(care["rate"], gobierno.available(w, "cuidado", gov["budget"]))
            gov["budget"] -= amount
            gobierno.charge(w, "cuidado", amount)
            gov["spent"] += amount
            care["paid"] += amount
            a["cash"] += amount
            a["earnings"] += amount
