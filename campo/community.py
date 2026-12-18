"""Acceso a servicios y vida social. Las citas son sintéticas, sin modelo clínico."""

from random import Random
from .society import record
from .evidence import stream
from . import gobierno

SITES = {
    "free": (0, 0, "Tiempo libre"),
    "clinic": (-16, 11, "En consulta"),
    "school": (17, 11, "En formación"),
    "sport": (-13, -16, "En la cancha"),
    "faith": (-6, -16, "En encuentro religioso"),
    "secular": (9.3, 10.5, "En encuentro vecinal"),
}
CHOICES = ("faith", "secular", "free")


def plaza_sites():
    """Distribuir asistentes entre los paseos sin ocupar la fuente ni jardines."""
    rng = Random(482)
    sites = []
    for gap in (0.88, 0.64, 0.48, 0.36):
        for _ in range(3500):
            x, y = rng.uniform(-8.35, 8.35), rng.uniform(-5.64, 5.64)
            if x * x + y * y < 4.3 or (1.85 < abs(x) < 8.15 and 0.87 < abs(y) < 5.05):
                continue
            if all((x - u) ** 2 + (y - v) ** 2 >= gap * gap for u, v in sites):
                sites.append((round(x, 3), round(y, 3)))
                if len(sites) == 300:
                    return sites
    raise ValueError("Faltan espacios de encuentro en la plaza")


PLAZA = plaza_sites()


def setup(w):
    if "life" not in w:
        w["schema"] = 8
        w["life"] = dict(
            people={},
            seats=-1,
            appointments=3,
            schoolDays=0,
            schoolMissed=0,
            consultations=0,
            minutes={k: 0 for k in SITES},
            attendance=None,
        )
    life = w["life"]
    if "schoolPolicy" not in life:
        if life["seats"] == 12:
            life["seats"] = -1
        life["schoolPolicy"] = 1
    life["minutes"].setdefault("free", 0)
    people = life["people"]
    for a in w["farmers"]:
        i = a["id"]
        people.setdefault(
            str(i),
            dict(
                choice=CHOICES[(i - 1) % 3],
                due=w["day"] + i % 14,
                visits=0,
                activity="",
                spent=0,
                training=0,
                leisure=0,
                meetings=0,
                sleep=0,
                rest=None,
                connections=0,
            ),
        )
    for h in w["homes"]:
        for r in h["relatives"]:
            r.setdefault("school", 0)
            r.setdefault("missed", 0)
            r.setdefault("attended", None)


def configure(w, c):
    life = w["life"]
    op, value = c["op"], c.get("value")
    if (
        op == "gathering"
        and value in CHOICES
        and type(c.get("id")) == int
        and any(f["id"] == c["id"] for f in w["farmers"])
    ):
        life["people"][str(c["id"])]["choice"] = value
        record(w, f"C{c['id']} cambió su preferencia para el domingo")
    elif (
        op in ("seats", "appointments")
        and type(value) == int
        and value in ((-1, 0, 6, 12, 20) if op == "seats" else (0, 1, 3, 6))
    ):
        life[op] = value
        record(
            w,
            ("Cupos escolares" if op == "seats" else "Citas de salud") + (" · Todos" if value == -1 else f" · {value}"),
        )
    else:
        raise ValueError("Opción de vida comunitaria inválida")


def school(w, planning=False):
    life = w["life"]
    roster = []
    for h in w["homes"]:
        for r in h["relatives"]:
            if 5 <= r["age"] < 18:
                roster.append((h, r))
    roster.sort(
        key=lambda pair: (
            -pair[1]["missed"],
            (pair[0]["id"] + w["day"]) % len(w["homes"]),
        )
    )
    limit = len(roster) if life["seats"] == -1 else life["seats"]
    for i, (h, r) in enumerate(roster):
        if planning:
            if i < limit and "lab" in w:
                rng = stream(w, "schoolDeparture", w["day"], h["id"])
                r["departure"] = rng.randint(390, 405)
            continue
        r["attended"] = i < limit
        r["school" if r["attended"] else "missed"] += 1
        life["schoolDays" if r["attended"] else "schoolMissed"] += 1
    if planning:
        return
    life["attendance"] = dict(
        day=w["day"], eligible=len(roster), present=min(len(roster), limit)
    )


def prepare(w):
    day, t = w["day"], w["minute"]
    life = w["life"]
    people = life["people"]
    weekday = (day - 1) % 7
    if t == 0:
        for h in w["homes"]:
            for r in h["relatives"]:
                r["attended"] = None
                r.pop("departure", None)
    if t == 390 and weekday < 5:
        school(w, planning=True)
    if weekday < 5 and 420 <= t < 720 and (life["attendance"] or {}).get("day") != day:
        school(w)
    from . import ritmos
    if t == (720 if ritmos.enabled(w) else 300):
        for p in people.values():
            p["rest"] = p["sleep"]
            p["sleep"] = 0
    if t in (510, 570, 690, 840, 1020):
        if t != 570:
            for p in people.values():
                p.update(activity="", spent=0)
        if t == 510:
            from .territorio import service
            shifts = w.get("village",{}).get("shifts",{})
            bonus = sum(shifts.get(j,0)>=30 for j in ("Medicina","Enfermería","Auxiliar de cuidado"))
            bonus += gobierno.slots(w)
            life["remaining"] = round((life["appointments"]+bonus)*min(1,service(w,"Centro de salud")/75)) if life["appointments"] else 0
        free = [
            f
            for f in w["farmers"]
            if not f.get("absent")
            and not f["careDuty"]
            and not f["houseTask"]
            and f.get("energy", 90) > 18
        ]
        if t in (510, 570) and weekday < 5:
            due = sorted(
                (
                    people[str(a["id"])]
                    for a in free
                    if people[str(a["id"])]["due"] <= day
                    and not people[str(a["id"])]["activity"]
                ),
                key=lambda p: p["due"],
            )
            for p in due[: life.get("remaining", 0)]:
                life["remaining"] -= 1
                p["activity"] = "clinic"
        elif t == 840:
            for a in free:
                p = people[str(a["id"])]
                if w.get("lab", {}).get("flags", {}).get("culture"):
                    from .evidence import profile, stream

                    traits = profile(w, a)
                    draw = stream(w, "outing", day, a["id"]).random()
                    if weekday == 6:
                        p["activity"] = (
                            p["choice"]
                            if draw < 0.55 + 0.45 * traits["social"]
                            else "free"
                        )
                    elif weekday == 5 and draw < traits["curiosity"]:
                        p["activity"] = "school"
                    elif draw < 0.3 * traits["social"]:
                        p["activity"] = "sport"
                elif weekday == 6:
                    p["activity"] = p["choice"]
                elif weekday == 5 and (a["id"] + day // 7) % 2 == 0:
                    p["activity"] = "school"
                elif (day + a["id"]) % 6 == 0:
                    p["activity"] = "sport"
    plaza_count = 0
    for f in w["farmers"]:
        p = people[str(f["id"])]
        f["outing"] = ""
        if p["activity"] == "free":
            f.update(outing="Tiempo libre", siteX=f["homeX"], siteY=f["homeY"])
        elif p["activity"] == "secular" and "town" in w:
            x, y = PLAZA[plaza_count]
            plaza_count += 1
            f.update(outing=SITES["secular"][2], siteX=x, siteY=y)
        elif p["activity"]:
            x, y, action = SITES[p["activity"]]
            f.update(
                outing=action,
                siteX=x + ((f["id"] % 5) - 2) * 0.44,
                siteY=y - 1.6 + (f["id"] // 5 % 4) * 0.35,
            )


def account(w):
    life = w["life"]
    people = life["people"]
    present = {}
    for a in w["farmers"]:
        p = people[str(a["id"])]
        if a["action"] == "Durmiendo":
            p["sleep"] += 1
        activity = p["activity"]
        if not activity or a["action"] != SITES[activity][2]:
            continue
        p["spent"] += 1
        life["minutes"][activity] += 1
        if activity == "clinic" and p["spent"] >= 30:
            life["consultations"] += 1
            p.update(activity="", visits=p["visits"] + 1, due=w["day"] + 21)
        if activity == "school":
            p["training"] += 1
        if activity == "sport":
            p["leisure"] += 1
        if activity in ("faith", "secular"):
            p["meetings"] += 1
        if activity in ("sport", "secular", "faith", "school"):
            present[a["id"]] = activity
    # Solo cuentan los encuentros efectivos, no la preferencia ni el desplazamiento.
    if w["minute"] % 30 == 0 and present:
        for e in w["society"]["links"]:
            if e["a"] in present and present[e["a"]] == present.get(e["b"]):
                e.update(last=w["day"], trust=min(1, e["trust"] + 0.005))
                for key in ("a", "b"):
                    people[str(e[key])]["connections"] += 1
