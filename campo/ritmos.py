"""Jornadas que cruzan medianoche, turnos presenciales y encuentros."""

from collections import defaultdict
from math import hypot

from .evidence import profile, stream

# Horario en minutos de la tarde de referencia. 1440 representa medianoche.
SITES = {
    "plaza": (
        "Plaza y comidas",
        5,
        0,
        1080,
        1350,
        4,
        32,
        "Sirviendo comidas",
        "Compartiendo en la plaza",
    ),
    "cafe": (
        "Café y música",
        -5,
        0,
        1160,
        1515,
        4,
        30,
        "Atendiendo el café",
        "Escuchando música",
    ),
    "horno": ("Panadería", -8, 8, 1490, 1770, 4, 15, "Horneando pan", "Comprando pan"),
    "mercado": (
        "Mercado de madrugada",
        -5,
        8,
        1605,
        1800,
        8,
        40,
        "Vendiendo en la madrugada",
        "Mercando temprano",
    ),
    "ronda": ("Ronda nocturna", 1, 5, 1170, 1460, 3, 0, "Vigilando la plaza", ""),
    "relevo": ("Ronda de madrugada", 1, 5, 1430, 1780, 3, 0, "Vigilando la plaza", ""),
}
PUBLIC = {"ronda", "relevo"}
LOCAL = {
    "plaza": "Restaurante de la plaza",
    "cafe": "Café bar y música",
    "horno": "Tienda de pan",
    "mercado": "Mercado de madrugada",
}


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("rhythms", False) and "town" in w


def hour(w):
    return w["minute"] + (1440 if w["minute"] < 720 else 0)


def night(w):
    return w["day"] - int(w["minute"] < 720)


def clock(w, a, day):
    uid = a["uid"]
    age = a["age"]
    rng = stream(w, "descanso", uid, day)
    offset = stream(w, "cronotipo", uid).randint(-50, 70) + rng.randint(-16, 16)
    if age < 18:
        bed = (1160 if age < 6 else 1200 if age < 12 else 1250) + offset // 2
        wake = min(
            1815,
            bed + (635 if age < 6 else 590 if age < 12 else 545) + rng.randint(-12, 12),
        )
    else:
        bed = 1260 + offset - 42 * (age >= 60)
        wake = bed + 465 + rng.randint(-20, 27)
    return {"bed": bed, "wake": wake}


def build(w, people, day, previous):
    plans = {u: clock(w, a, day) for u, a in people.items()}
    for h in w["homes"]:
        for a in h["relatives"]:
            plans[a["uid"]] = clock(w, a, day)
    rng = stream(w, "turnos nocturnos", day)
    pool = {}
    for u, a in people.items():
        p = profile(w, a)
        if a["age"] >= 18 and not a.get("absent") and p["ill"] <= w["day"]:
            pool[u] = (p, rng.random())
    # Rotación, proximidad y continuidad de la mañana siguiente.
    for k, (name, x, y, start, end, n, _, job, _) in SITES.items():

        def score(u, x=x, y=y, k=k):
            a = people[u]
            p, draw = pool[u]
            distance = hypot(a["homeX"] - x, a["homeY"] - y)
            return (
                previous.get(u, {}).get("staff", False),
                distance * 0.06
                - draw
                - p["duty"]
                - 0.3 * (u in previous and previous[u].get("site") == k),
                u,
            )

        candidates = [
            u
            for u in pool
            if not people[u].get("contract")
            and people[u]["age"] < 66
            and not people[u].get("absent")
            and hypot(people[u]["homeX"] - x, people[u]["homeY"] - y) <= 25
        ]
        for i, u in enumerate(sorted(candidates, key=score)[:n]):
            pool.pop(u)
            p = plans[u]
            p.update(
                site=k,
                staff=True,
                start=start - rng.randint(12, 36),
                end=end + rng.randint(0, 12),
                action=job,
                slot=i,
            )
            if start < 1400:
                p["bed"] = p["end"] + 25
                p["wake"] = p["bed"] + rng.randint(435, 480)
            else:
                p["wake"] = p["start"]
                p["bed"] = p["wake"] - rng.randint(400, 450)
    learned = (
        w["lab"]["socialBook"].get("pueblo", {}).get("people", {})
        if w["lab"]["flags"].get("habitos")
        else {}
    )
    norms = (
        w["lab"]["socialBook"].get("pueblo", {}).get("traditions", {})
        if w["lab"]["flags"].get("costumbres")
        else {}
    )

    def influence(a, k):
        return min(
            0.22, 1.5 * norms.get(str(a.get("community")) + "/" + k, {}).get("value", 0)
        )

    weekend = (day - 1) % 7 in (4, 5)
    for k, (name, x, y, start, end, n, limit, _, visit) in SITES.items():
        if not limit:
            continue
        festival = weekend and k in ("plaza", "cafe")

        def priority(u, x=x, y=y, k=k):
            p, draw = pool[u]
            a = people[u]
            return (
                draw
                + influence(a, k)
                + 0.35 * learned.get(u, {}).get("habits", {}).get(k, 0)
                + 0.1 * (learned.get(u, {}).get("suggested") == k)
                - 0.5 * (learned.get(u, {}).get("goal") == "Recuperar sueño")
                + 0.55 * p["social"]
                + 0.25 * p["curiosity"]
                - 0.016 * hypot(a["homeX"] - x, a["homeY"] - y)
                - 0.35 * (previous.get(u, {}).get("site") == k)
            )

        order = sorted(pool, key=priority, reverse=True)
        for i, u in enumerate(order[: limit + 10 * festival]):
            if priority(u) < 0.38:
                break
            pool.pop(u)
            p = plans[u]
            arrival = rng.randint(start + 10, end - 35)
            length = (
                rng.randint(40, 100) if k in ("plaza", "cafe") else rng.randint(22, 53)
            )
            p.update(
                site=k,
                staff=False,
                collective=influence(people[u], k),
                start=arrival - 25,
                end=min(end, arrival + length),
                action=visit,
                slot=i + n,
            )
            if start < 1400:
                p["bed"] = max(p["bed"], p["end"] + 18)
                p["wake"] = max(p["wake"], p["bed"] + 420)
            else:
                p["wake"] = min(p["wake"], p["start"])
                p["bed"] = min(p["bed"], p["wake"] - 425)
    return {"day": day, "plans": plans, "hours": {}, "weekend": weekend}


def prepare(w, people):
    if not enabled(w):
        w.pop("night", None)
        return
    t = hour(w)
    if 720 <= t < 960:
        w.pop("night", None)
        return
    book = w["lab"]["socialBook"]
    day = night(w)
    b = book.get("rhythm", {})
    by = {a["uid"]: a for a in people.values()}
    if b.get("day") != day:
        b = book["rhythm"] = build(w, by, day, b.get("plans", {}))
    for u, a in by.items():
        p = b["plans"].get(u)
        if not p or a.get("absent"):
            continue
        sleeping = p["bed"] <= t < p["wake"]
        r = {"sleeping": sleeping, "snack": p.pop("snack", False)}
        if p.get("site") and p["start"] <= t < p["end"] and not p.get("declined"):
            k = p["site"]
            _, x, y, _, _, _, _, _, _ = SITES[k]
            i = p["slot"]
            if k in PUBLIC:
                x, y = [(-8, 6), (-2, 3), (7, 6), (0, -3)][(i + t // 33) % 4]
            elif k in ("plaza", "cafe"):
                x += (i % 9 - 4) * 0.5
                y = (i // 9 - 2) * 0.36
            else:
                x += (i % 6 - 2.5) * 0.46
                y += (i // 6 - 3) * 0.24
            r.update(
                company=p.pop("company", False),
                activity=p["action"],
                staff=p["staff"],
                x=x,
                y=y,
                accepted=p.get("accepted", False),
            )
        a["rhythm"] = r


def resident(w, a, row):
    if not enabled(w):
        return
    p = w["lab"]["socialBook"].get("rhythm", {}).get("plans", {}).get(a["uid"])
    if p and 720 <= hour(w) < 960:
        return
    if p:
        row.update(customSleep=True, asleep=p["bed"] <= hour(w) < p["wake"])


def pay(w, a, p):
    public = p["site"] in PUBLIC
    source = w["society"]["state"] if public else w["shop"]
    key = "budget" if public else "cash"
    if public and not source["enabled"]:
        return
    amount = min(max(0, source[key]), 0.015 if public else 0.012)
    source[key] -= amount
    if public:
        source["spent"] += amount
    a["cash"] += amount
    a["earnings"] += amount
    p["paid"] = p.get("paid", 0) + amount


def food(w, a, p):
    if p.get("purchase") or not w["lab"]["flags"].get("commerce"):
        return
    s = w["shop"]
    market = p["site"] == "mercado"
    qty = 0.45 if market else 0.08
    product = next(
        (
            k
            for k in ("corn", "rice", "banana", "yam", "beans")
            if s["stock"].get(k, 0) >= qty and s["prices"].get(k, 0) > 0
        ),
        None,
    )
    if not product:
        return
    amount = round(qty * s["prices"][product] * (1 if market else 1.4), 4)
    if a["cash"] < amount:
        return
    a["cash"] -= amount
    s["cash"] += amount
    s["stock"][product] -= qty
    if market:
        pantry = w["homes"][a["home"] - 1]["pantry"]
        pantry[product] = pantry.get(product, 0) + qty
    else:
        p["snack"] = True
    p["purchase"] = {
        "product": product,
        "qty": qty,
        "amount": amount,
        "minute": w["minute"],
    }


def pair(w, group):
    from . import bonds

    if not bonds.enabled(w):
        return
    free = [
        (a["uid"], p) for a, p in group if not p.get("partner") and p["minutes"] >= 3
    ]
    stream(w, "tertulia", w["tick"]).shuffle(free)
    profiles = w["lab"]["socialBook"]["people"]
    for (u, p), (v, q) in zip(free[::2], free[1::2]):
        bonds.touch(profiles[u], v, w["day"])
        bonds.touch(profiles[v], u, w["day"])
        p["partner"], q["partner"] = v, u
        from . import tejido

        b = w["lab"]["socialBook"].get("pueblo")
        if b:
            tejido.encounter(w, b, u, v)


def observe(w):
    if not enabled(w) or 720 <= hour(w) < 960:
        return
    b = w["lab"]["socialBook"]["rhythm"]
    t = hour(w)
    present = defaultdict(list)
    sleeping = 0
    for a in w["farmers"]:
        r = a.pop("rhythm", None)
        p = b["plans"].get(a["uid"])
        if not p:
            continue
        if a["action"] == "Durmiendo":
            p["slept"] = p.get("slept", 0) + 1
            sleeping += 1
        if not r or not r.get("activity"):
            continue
        if r.get("declined"):
            p["declined"] = True
        if r.get("accepted"):
            p["accepted"] = True
        if a["action"] != r["activity"]:
            continue
        p.setdefault("arrival", w["minute"])
        p["minutes"] = p.get("minutes", 0) + 1
        present[p["site"]].append((a, p))
    for h in w["homes"]:
        for a in h["relatives"]:
            p = b["plans"].get(a["uid"])
            if p and a.get("action") == "Durmiendo":
                p["slept"] = p.get("slept", 0) + 1
    places = []
    for k, (name, x, y, start, end, *_) in SITES.items():
        group = present[k]
        staff = sum(p["staff"] for a, p in group)
        if k not in PUBLIC and len(group) > 1:
            for a, p in group:
                p["company"] = True
            if t % 15 == 0:
                pair(w, group)
        for a, p in group:
            if p["staff"]:
                pay(w, a, p)
            elif staff and p["minutes"] >= 3 and not p.get("purchase"):
                food(w, a, p)
                if p.get("purchase") and w["lab"]["flags"].get("locales"):
                    p["attendants"] = [
                        person["uid"] for person, plan in group if plan["staff"]
                    ]
        if group or start <= t < end:
            places.append(
                {
                    "key": k,
                    "name": LOCAL.get(k, name)
                    if w["lab"]["flags"].get("locales")
                    else name,
                    "x": x,
                    "y": y,
                    "staff": staff,
                    "visitors": len(group) - staff,
                }
            )
    w["night"] = {
        "day": b["day"],
        "places": places,
        "sleeping": sleeping,
        "festival": b["weekend"],
    }
    if t % 30 == 0:
        b["hours"][str(t)] = {
            "minute": w["minute"],
            "sleeping": sleeping,
            "staff": sum(x["staff"] for x in places),
            "visitors": sum(x["visitors"] for x in places),
        }


def report(w, uid):
    b = w["lab"].get("socialBook", {}).get("rhythm", {})
    if not enabled(w) or not b:
        return None
    plans = b["plans"]
    rows = [dict(uid=u, **p) for u, p in plans.items() if "site" in p]
    return {
        "day": b["day"],
        "person": plans.get(uid),
        "hours": list(b["hours"].values()),
        "rows": rows,
    }
