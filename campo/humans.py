"""Adaptador de identidades y turnos entre los hogares y el motor BESA."""

from .families import needs
from .evidence import event


def registry(w):
    people = {}
    for group in (w["farmers"], *(h["relatives"] for h in w["homes"])):
        for a in group:
            uid = a["uid"]
            if uid in people:
                raise ValueError("Identidad repetida " + uid)
            people[uid] = a
    return people


def verify(w, registered):
    people = registry(w)
    if len(registered) != len(people) or set(registered) != people.keys():
        raise RuntimeError("El padrón BESA no coincide con los habitantes")
    w["humanRegistry"] = dict(
        agents=len(people), workers=len(w["farmers"]), tick=w["tick"], version=1
    )


def perceptions(w):
    from . import movilidad, ritmos, pueblo
    from .incertidumbre import pressure
    from .ebdi import bias
    # La negociación propone un cuidador. Se ofrece el turno a un destinatario.
    rota = {}
    available = {}
    if 1080 <= w["minute"] < 1140:
        for a in w["farmers"]:
            if (
                not a.get("absent")
                and not a["careDuty"]
                and w["lab"]["people"][str(a["id"])]["ill"] <= w["day"]
            ):
                available.setdefault(a["home"], a["uid"])
    for a in w["farmers"]:
        if a["careDuty"]:
            dest = a.get("helpHome") or a["home"]
            if dest in rota:
                raise RuntimeError("Dos turnos simultáneos para un hogar")
            rota[dest] = a["uid"]
    rows = []
    for h in w["homes"]:
        candidates = []
        for patio, a in enumerate(h["relatives"]):
            if a.get("careDay") != w["day"]:
                a.update(careDay=w["day"], received=0)
                a.pop("message", None)
            row = dict(
                uid=a["uid"],
                companyBias=bias(w,a["uid"]),
                pressure=pressure(w,a,h["id"]),
                homeX=h["x"],
                homeY=h["y"],
                patio=patio,
                mapX=a.get("mapX")
                if w["lab"]["flags"]["avoidance"] and w["lab"]["flags"]["roads"]
                else None,
                mapY=a.get("mapY"),
                security=a.get("security", 0.5)
                if w["lab"]["flags"].get("socialLife")
                else 0.5,
                age=a["age"],
                target=needs(a),
                served=a["received"],
                hunger=a.get("hunger", 15),
                energy=a.get("energy", 80),
                connection=a.get("connection", 55),
                school=bool(a.get("attended")),
                commuting=a.get("departure", 420) <= w["minute"] < 420,
                leavingSchool=a.get("action") == "En la escuela" and w["minute"] >= 720,
                interest=a.get("path") or a.get("interest"),
            )
            if w["lab"]["flags"].get("sinMagia") and h.get("food"):
                # Sin magia: los niños comen de lo que hay en casa, igual que los adultos.
                f = h["food"]
                row["meal"] = max(0.0, 1 - f["missing"] / max(1, f["need"]))
            if a.get("aid"):
                row["aid"] = a["aid"]
            movilidad.rider(w,a,row)
            ritmos.resident(w,a,row)
            pueblo.perceive(w,a,row)
            rows.append(row)
            if row["target"] > row["served"] and not (
                row["commuting"] or row["school"] and 420 <= w["minute"] < 720
            ):
                candidates.append(row)
        if candidates and h["id"] in rota and h["provided"] < h["target"]:
            chosen = min(
                candidates,
                key=lambda r: (r["served"] / r["target"], -r["hunger"], r["uid"]),
            )
            chosen["caregiver"] = rota[h["id"]]
        elif h["provided"] < h["target"] and h["id"] in available:
            babies = [r for r in candidates if r["age"] < 2]
            if babies:
                baby = max(babies, key=lambda a: a["hunger"])
                baby.update(caregiver=available[h["id"]], spontaneous=True)
    return rows


def receive(w, batch):
    verify(w, batch["registry"])
    relatives = {r["uid"]: (h, r) for h in w["homes"] for r in h["relatives"]}
    workers = {a["uid"]: a for a in w["farmers"]}
    results = batch["residents"]
    if (
        len(results) != len(relatives)
        or {r["uid"] for r in results} != relatives.keys()
    ):
        raise RuntimeError("Faltan respuestas de agentes domésticos")
    confirmed = set()
    for row in results:
        uid = row["uid"]
        h, a = relatives[uid]
        if w["minute"]==1080 and row.get("signals"):
            a["signals"]=row["signals"]
        who = row.get("caregiver")
        answer = row.get("answer")
        if row["tick"] != w["tick"] or row["served"] != a["received"] + int(
            answer == "atendido"
        ):
            raise RuntimeError("Respuesta de cuidado inconsistente")
        if row.get("board"):
            a["busYes"]=True
        if row.get("aid"):
            a["aidChoice"] = row["aid"].get("choice")
        if a.get("action") != row["action"]:
            a["since"] = w["tick"]
        a.update(
            action=row["action"],
            reason=row["reason"],
            received=row["served"],
            hunger=round(row["hunger"], 4),
            energy=round(row["energy"], 4),
            connection=round(row["connection"], 4),
        )
        for k in ("passage", "yieldTo", "waiting", "gait"):
            if k in row:
                a[k] = row[k]
            else:
                a.pop(k, None)
        if "mapX" in row:
            a.update(mapX=row["mapX"], mapY=row["mapY"])
        else:
            a.pop("mapX", None)
            a.pop("mapY", None)
        if not answer:
            continue
        adult = workers[who]
        if (adult.get("helpHome") or adult["home"]) != h["id"]:
            raise RuntimeError("Destino de cuidado incorrecto")
        if answer == "atendido":
            if who in confirmed:
                raise RuntimeError("Cuidado duplicado")
            confirmed.add(who)
        previous = a.get("message", {})
        same = previous.get("from") == who and previous.get("tick") == w["tick"] - 1
        key = previous["key"] if same else f"{uid}-{w['tick']}"
        a["message"] = dict(
            initiative=row.get("spontaneous", False),
            key=key,
            tick=w["tick"],
            day=w["day"],
            minute=w["minute"],
            answer=answer,
            **{"from": who},
        )
        if (
            not same
            or previous.get("answer") != answer
            or row["served"] == row["target"]
        ):
            origin = (
                "iniciativa propia" if row.get("spontaneous") else "turno propuesto"
            )
            msg = f"{key} · {origin} · {uid} solicita cuidado a {who} · {answer} · {row['served']}/{row['target']} min"
            event(w, "cuidado BESA", msg, adult["id"], h["id"], amount=row["served"])
            w["lab"]["outbox"][-1]["resident"] = uid
    caring = {a["uid"] for a in batch["farmers"] if a["action"] == "Cuidando"}
    if confirmed != caring:
        raise RuntimeError("El cuidado ejecutado no coincide con el confirmado")
    accepted = {
        r.get("caregiver")
        for r in results
        if r.get("answer") in ("en camino", "atendido")
    }
    for a in w["farmers"]:
        a["careDuty"] = a["uid"] in accepted
    w["humanRegistry"].update(
        requests=sum(bool(r.get("answer")) for r in results), confirmed=len(confirmed)
    )
