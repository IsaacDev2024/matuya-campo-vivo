"""Identidad, transiciones y decisiones vitales. Parámetros experimentales."""

from .evidence import stream, profile, event


def stage(age):
    return next(
        label
        for end, label in [
            (2, "Bebé"),
            (6, "Primera infancia"),
            (12, "Infancia"),
            (18, "Adolescencia"),
            (27, "Juventud"),
            (60, "Adultez"),
            (75, "Persona mayor"),
            (float("inf"), "Vejez avanzada"),
        ]
        if age < end
    )


def label(sex, age):
    return (
        ("Niña" if age < 12 else "Adolescente mujer" if age < 18 else "Mujer")
        if sex == "F"
        else ("Niño" if age < 12 else "Adolescente hombre" if age < 18 else "Hombre")
    )


def identity(w, a, born=False):
    if "uid" not in a:
        if "id" in a:
            a["uid"] = "C" + str(a["id"])
        else:
            lab = w["lab"]
            lab["residentSerial"] = lab.get("residentSerial", 0) + 1
            a["uid"] = "R" + str(lab["residentSerial"])
    rng = stream(w, "identity", a["uid"])
    if "sex" not in a:
        a["sex"] = (
            "F"
            if a["role"].startswith(("Mamá", "Hija", "Abuela"))
            else "M"
            if a["role"].startswith(("Papá", "Hijo", "Abuelo"))
            else rng.choice(["F", "M"])
        )
    if "birthday" not in a:
        a["birthday"] = w["day"] + (365 if born else rng.randint(1, 365))
    a.update(stage=stage(a["age"]), category=label(a["sex"], a["age"]))


def setup(w):
    by = {a["id"]: a for a in w["farmers"]}
    for a in by.values():
        identity(w, a)
    for h in w["homes"]:
        for r in h["relatives"]:
            identity(w, r)
            if r["role"].startswith("Hij"):
                r.setdefault(
                    "parents",
                    [
                        by[i]["uid"]
                        for i in h["members"]
                        if i in by
                        and by[i]["role"] in ("Papá", "Mamá")
                        and by[i]["age"] >= r["age"] + 16
                    ],
                )
            r.setdefault("skill", 0)
            if 12 <= r["age"] < 18:
                interest(w, r)


def interest(w, r):
    if "interest" not in r:
        r["interest"] = stream(w, "interest", r["uid"]).choice(
            ["Estudios", "Oficio", "Aprendizaje agrícola"]
        )


def initial_children(w):
    """El escenario clásico elegía edad y sexo con el mismo índice de hogar."""
    for h in w["homes"]:
        for i, r in enumerate(h["relatives"]):
            if r["age"] < 18 and r["role"] in ("Hijo", "Hija") and "uid" not in r:
                r["role"] = stream(w, "initial-child", h["id"], i).choice(
                    ["Hijo", "Hija"]
                )


def milestone(w, a, h, kind, msg):
    event(w, kind, msg, a.get("id", 0), h)
    w["lab"]["outbox"][-1]["uid"] = a["uid"]


def birthdays(w):
    for h in w["homes"]:
        for r in h["relatives"]:
            if r["birthday"] <= w["day"]:
                grow(w, r, h["id"])
    for a in w["farmers"]:
        if a["birthday"] <= w["day"]:
            grow(w, a, a["home"])


def grow(w, a, h):
    a["age"] += 1
    a["birthday"] += 365
    if a["age"] == 12:
        interest(w, a)
    if a["age"] == 18 and a["role"] in ("Hijo", "Hija"):
        a["role"] += " adulta" if a["sex"] == "F" else " adulto"
        a["path"] = a.get("interest", "Estudios")
    if "id" not in a and a["age"] >= 75:
        a["support"] = max(60, a.get("support", 0))
    identity(w, a)
    milestone(w, a, h, "cumpleaños", f"{a['uid']} · {a['age']} años · {a['stage']}")


def activity(a, t):
    if t < 360 or t >= (1200 if a["age"] < 12 else 1260):
        return "Durmiendo"
    if a["age"] < 2:
        return "Cuidado y alimentación"
    if a["age"] < 18:
        if a.get("attended") and 420 <= t < 720:
            return "En la escuela"
        if a["age"] >= 12 and 900 <= t < 990:
            return a.get("interest", "Estudios")
        return "Juego y familia" if t < 1080 else "En familia"
    if a["age"] >= 60:
        return "En familia" if t >= 1080 else "Descanso y vida comunitaria"
    return a.get("path", "En familia")


def learn(w):
    if w["minute"] not in (420, 960):
        return
    people = {a["id"]: a for a in w["farmers"]}
    for h in w["homes"]:
        for r in h["relatives"]:
            if w["minute"] == 420 and r.get("attended") is not None:
                if r["attended"] and not w["lab"]["flags"].get("socialLife"):
                    r["skill"] = min(1, r["skill"] + 0.0004)
                if (
                    r["school"] + r["missed"] == 1
                    or (r["school"] + r["missed"]) % 30 == 0
                ):
                    milestone(
                        w,
                        r,
                        h["id"],
                        "escolaridad",
                        f"{r['school']} días con cupo · {r['missed']} sin cupo",
                    )
            if w["minute"] == 960 and 12 <= r["age"] < 18 and w["day"] % 7 == 0:
                adults = [
                    people[i]
                    for i in h["members"]
                    if i in people and not people[i].get("absent")
                ]
                if adults:
                    mentor = max(adults, key=lambda a: profile(w, a)["skill"])
                    gain = 0.001 + 0.003 * profile(w, mentor)["skill"]
                    r["skill"] = min(1, r["skill"] + gain)
                    milestone(
                        w,
                        r,
                        h["id"],
                        "mentoría",
                        f"{r['interest']} · orientación de C{mentor['id']} · +{gain:.4f}",
                    )


def plan(w, people):
    if w["minute"] != 330:
        return
    for a in people.values():
        p = profile(w, a)
        memory = p.setdefault("experience", {})
        last = p.get("project", {})
        if (
            last
            and w["day"] < last["until"]
            and last["done"] < last["target"]
            and p.get("goal") == last["goal"]
        ):
            continue
        deficit = max(0, 8 - a["cash"])
        fatigue = a.get("stress", 0) / 100
        scores = {
            "Formación práctica": round(
                (1 - p["skill"]) * p["curiosity"]
                + 0.14 * memory.get("setbacks", 0)
                + 0.4 * (p.get("goal") == "Aprender un oficio"),
                3,
            ),
            "Visita vecinal": round(
                p["social"] * (1 - a.get("connection", 50) / 100)
                + 0.2 * bool(p.get("ties")),
                3,
            ),
            "Descanso voluntario": round(fatigue + 0.22 * (a["age"] >= 65), 3),
            "Faena habitual": round(
                0.32
                + deficit / 10
                + 0.12 * memory.get("success", 0)
                + 0.3 * (p.get("goal") == "Asegurar ingresos"),
                3,
            ),
        }
        friends = [
            v
            for v in p["contacts"]
            if v in people
            and people[v]["home"] != a["home"]
            and not people[v].get("absent")
        ]
        if not friends:
            scores.pop("Visita vecinal")
        from .memoria import weigh
        factors = weigh(w,a,scores)
        from .incertidumbre import project
        mode, selection = project(w,a,scores)
        peer = (
            max(
                friends,
                key=lambda v: (
                    w["lab"]["trust"].get(f"{a['id']}-{v}", p["trust"])
                    + p.get("ties", {}).get(str(v), {}).get("days", 0) * 0.05
                ),
            )
            if mode == "Visita vecinal"
            else 0
        )
        p["project"] = dict(
            goal=p.get("goal", ""),
            mode=mode,
            day=w["day"],
            until=w["day"] + 7,
            done=0,
            target=120,
            scores=scores,
            selection=selection,
            factors=factors,
            peer=peer,
        )
        event(
            w,
            "plan",
            f"{mode} · meta de 120 min en siete días · puntuación {scores[mode]}",
            a["id"],
            a["home"],
        )


def assign(w, people):
    if not 840 <= w["minute"] < 960:
        return
    for a in people.values():
        x = profile(w, a).get("project")
        if (
            not x
            or x["done"] >= x["target"]
            or w["day"] >= x["until"]
            or a["absent"]
            or a["assignment"]
            or a["outing"]
            or a["careDuty"]
            or a["houseTask"]
        ):
            continue
        mode = x["mode"]
        if mode == "Faena habitual":
            continue
        dest = (16, 9) if mode == "Formación práctica" else (a["homeX"], a["homeY"])
        if x["peer"]:
            b = people.get(x["peer"])
            if not b or b.get("absent"):
                continue
            dest = b["homeX"], b["homeY"]
        a.update(assignment=mode, destX=dest[0], destY=dest[1])


def observe(w):
    people = {a["id"]: a for a in w["farmers"]}
    lab = w["lab"]
    for a in people.values():
        p = profile(w, a)
        x = p.get("project")
        if (
            not x
            or not 840 <= w["minute"] < 960
            or x["done"] >= x["target"]
            or w["day"] >= x["until"]
        ):
            continue
        if x["mode"] == "Faena habitual":
            if a["focus"] < 0 or a["action"] == "Caminando":
                continue
        elif x["mode"] != a["action"]:
            continue
        if x["peer"]:
            b = people.get(x["peer"])
            if (
                not b
                or b.get("absent")
                or abs(a["x"] - b["x"]) + abs(a["y"] - b["y"]) > 3
            ):
                continue
            if x.get("met") != w["day"]:
                x["met"] = w["day"]
                key = f"{a['id']}-{b['id']}"
                lab["trust"][key] = min(0.95, lab["trust"].get(key, p["trust"]) + 0.03)
                event(
                    w,
                    "visita",
                    f"C{a['id']} visitó a C{b['id']} · confianza +0,03",
                    a["id"],
                    a["home"],
                    peer=b["id"],
                )
        if x["mode"] == "Formación práctica":
            p["skill"] = min(1, p["skill"] + 0.0003)
        x["done"] += 1
        if x["done"] == x["target"]:
            event(w, "logro", x["mode"] + " · meta cumplida", a["id"], a["home"])
    for e in lab["outbox"][:]:
        if e["kind"] not in (
            "logro",
            "gestación",
            "parentalidad",
            "incorporación",
            "herencia",
            "matrimonio",
            "conflicto",
            "reconciliación",
            "visita",
            "salud",
            "rechazo",
            "taller",
            "aprendizaje",
            "amistad",
            "plan",
            "falsa",
            "verificada",
        ):
            continue
        for u in {e["agent"], e.get("peer")}:
            if u not in people:
                continue
            p = profile(w, people[u])
            if lab["flags"]["relations"] and e["kind"] in (
                "amistad",
                "conflicto",
                "reconciliación",
                "taller",
                "visita",
            ):
                change = -0.04 if e["kind"] == "conflicto" else 0.02
                p["reputation"] = round(
                    min(1, max(0, p.get("reputation", 0.5) + change)), 3
                )
            mem = p.setdefault("experience", {})
            if e["kind"] in ("logro", "taller", "verificada", "rechazo", "falsa"):
                k = "setbacks" if e["kind"] in ("rechazo", "falsa") else "success"
                mem[k] = min(4, mem.get(k, 0) + 1)
                p["risk"] = round(
                    max(
                        0.05,
                        min(0.95, p["risk"] + (-0.02 if k == "setbacks" else 0.01)),
                    ),
                    3,
                )
            p["memories"] = [
                dict(day=w["day"], minute=w["minute"], kind=e["kind"], text=e["text"]),
                *p.get("memories", [])[:9],
            ]
