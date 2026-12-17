"""Encargos de conservación para la mañana siguiente, separados de la intención vespertina."""

from . import obras, inmuebles
from .evidence import event

ACTION = "Reparación concertada"
OPEN = "Reservado"


def diary(w):
    return w["lab"]["socialBook"].get("appointments", {})


def invite(w, people):
    if w["minute"] != 1081 or not obras.enabled(w):
        return
    b = obras.book(w)
    if b.get("closed") != w["day"]:
        return
    data = w["lab"]["socialBook"].setdefault(
        "appointments", dict(history=[], reputation={}, slots={})
    )
    if data.get("day") == w["day"]:
        return
    data.update(day=w["day"], slots={})
    memory = obras.learn.state(w).get("persons", {})
    candidates = [
        a
        for a in people.values()
        if a.get("age", 0) >= 18 and not a.get("contract") and not a.get("absent")
    ]
    for p in sorted(b["plans"].values(), key=lambda p: (-p["needed"], p["home"])):
        if not p["active"] or not p["units"] or p["day"] != w["day"]:
            continue
        goal = memory.get(p["owner"], {}).get("goals", {}).get("condition")
        if not goal or goal["id"] != p["goal"] or goal["expires"] <= w["day"]:
            continue
        h = w["homes"][p["home"] - 1]
        if h["condition"] >= p["target"] or not h["members"]:
            continue

        def priority(a):
            rep = data["reputation"].get(a["uid"], {})
            return (
                rep.get("score", 0.5)
                + w["lab"]["people"][str(a["id"])].get("skill", 0.5)
                - 0.02 * (abs(h["x"] - a["homeX"]) + abs(h["y"] - a["homeY"]))
            )

        a = max(
            (a for a in candidates if a["home"] != h["id"]), key=priority, default=None
        )
        if not a:
            continue
        candidates.remove(a)
        u = a["uid"]
        distance = abs(h["x"] - a["homeX"]) + abs(h["y"] - a["homeY"])
        a["quote"] = dict(distance=distance, offer=obras.WAGE)
        data["slots"][u] = dict(
            uid=u,
            home=h["id"],
            owner=p["owner"],
            goal=p["goal"],
            target=p["target"],
            day=w["day"] + 1,
            offer=obras.WAGE,
            status="Invitación",
            start=540,
            end=600,
            minutes=0,
            mode=obras.learn.mode(w),
        )


def log(w, c, status, why):
    c.update(status=status, reason=why)
    d = diary(w)
    d["history"] = [dict(c, tick=w["tick"], at=w["minute"]), *d["history"][:249]]


def agree(w):
    if w["minute"] != 1081 or diary(w).get("day") != w["day"]:
        return
    workers = {a["id"]: a for a in w["farmers"]}
    for a in workers.values():
        bid = a.pop("quote", None)
        c = diary(w)["slots"].get(a["uid"])
        if not c or c["status"] != "Invitación":
            continue
        if not bid or not bid.get("ask"):
            log(w, c, "Rechazado", "Sin disponibilidad del trabajador")
            continue
        h = w["homes"][c["home"] - 1]
        p = obras.current(w, c["home"])
        price = bid["ask"]
        c.update(price=price, distance=bid["distance"])
        members = [workers[i] for i in h["members"] if i in workers]
        limit = 45 if c["target"] - h["condition"] > 0.45 else 35
        c["limit"] = limit
        if price > limit or not p or not p["units"]:
            log(w, c, "Rechazado", "Supera el presupuesto o faltan materiales")
            continue
        if p["fund"] < price:
            obras.save(w, p, members, price)
        if p["fund"] < price:
            log(w, c, "Rechazado", "Fondo insuficiente")
            continue
        log(
            w,
            c,
            OPEN,
            "Contraoferta aceptada"
            if price > c["offer"]
            else "Precio inicial aceptado",
        )


def schedule(w, people):
    t = w["minute"]
    if not 510 <= t < 660:
        return
    slots = diary(w).get("slots", {})
    if not slots:
        return
    for a in people.values():
        c = slots.get(a["uid"])
        if (
            not c
            or c["status"] != OPEN
            or c["day"] != w["day"]
            or not c["start"] - 30 <= t < c["end"]
        ):
            continue
        if not obras.enabled(w) or c["mode"] != obras.learn.mode(w):
            continue
        if any(
            a.get(k)
            for k in (
                "assignment",
                "outing",
                "absent",
                "careDuty",
                "houseTask",
                "contract",
            )
        ):
            continue
        h = w["homes"][c["home"] - 1]
        if h["condition"] < c["target"] and a["home"] != c["home"]:
            a.update(assignment=ACTION, destX=h["x"], destY=h["y"])


def record(w, c, success):
    rep = diary(w)["reputation"].setdefault(
        c["uid"], dict(score=0.5, paid=0, missed=0, onTime=0)
    )
    timely = success and c.get("arrival", 9999) <= 555
    rep["paid" if success else "missed"] += 1
    rep["onTime"] += int(timely)
    rep["score"] = round(
        0.8 * rep["score"] + 0.2 * (1 if timely else 0.7 if success else 0), 4
    )


def observe(w):
    t = w["minute"]
    if not 540 <= t <= 660:
        return
    data = diary(w)
    if not data.get("slots"):
        return
    by = {a["uid"]: a for a in w["farmers"]}
    for u, c in data["slots"].items():
        if c["status"] != OPEN or c["day"] != w["day"]:
            continue
        a = by.get(u)
        p = obras.book(w)["plans"][str(c["home"])]
        h = w["homes"][c["home"] - 1]
        g = (
            obras.learn.state(w)
            .get("persons", {})
            .get(c["owner"], {})
            .get("goals", {})
            .get("condition")
        )
        if (
            not obras.enabled(w)
            or obras.learn.mode(w) != c["mode"]
            or not g
            or g["id"] != c["goal"]
            or not by.get(c["owner"])
            or by[c["owner"]]["home"] != h["id"]
        ):
            log(w, c, "Cancelado", "Cambio de meta, hogar o política")
        elif not a or a.get("absent") or a.get("contract") or a["home"] == h["id"]:
            log(w, c, "Cancelado", "Cambio de disponibilidad")
        elif (
            not p["units"]
            or p["fund"] < c["price"]
            or h["condition"] >= c["target"] - 1e-8
        ):
            log(w, c, "Cancelado", "Obra resuelta o faltan recursos")
        elif t >= c["end"]:
            if t == 600:
                c.update(start=600, end=660)
                log(w, c, OPEN, "Segunda franja por retraso o interrupción")
            else:
                log(w, c, "Vencido", "No completó diez minutos en destino")
                record(w, c, False)
        elif a.get("assignment") == ACTION and a.get("action") == ACTION:
            c.setdefault("arrival", t)
            c["minutes"] += 1
            if c["minutes"] < 10:
                continue
            p["units"] -= 1
            p["blocks"] += 1
            p["fund"] -= c["price"]
            p["wages"] += c["price"]
            a["cash"] += c["price"] / 100
            a["earnings"] += c["price"] / 100
            inmuebles.improve(h, obras.STEP)
            obras.note(w, p, "Ejecución", "Encargo concertado", u, c["price"])
            log(w, c, "Pagado", "Bloque completado")
            record(w, c, True)
            event(
                w,
                "jornal privado",
                "Encargo concertado",
                a["id"],
                h["id"],
                amount=c["price"] / 100,
            )


def report(w, uid, home):
    d = diary(w)
    from collections import Counter

    return dict(
        counts=Counter(c["status"] for c in d.get("slots", {}).values()),
        reputation=d.get("reputation", {}).get(uid),
        entries=[
            s for s in d.get("history", []) if s["uid"] == uid or s["home"] == home
        ],
        slots=list(d.get("slots", {}).values()),
    )
