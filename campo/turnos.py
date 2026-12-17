"""Cooperación laboral entre quienes ofrecieron trabajar hoy en BESA."""

from math import hypot
from . import bonds


def active(w):
    return w["lab"]["flags"].get("coordination", False)


def reason(a):
    if not a or a.get("absent"):
        return "Ausencia"
    for key, label in (
        ("careDuty", "Cuidados"),
        ("houseTask", "Hogar"),
        ("contract", "Contrato"),
        ("outing", "Salida"),
        ("assignment", "Otra tarea"),
    ):
        if a.get(key):
            return label
    if a.get("energy", 100) < 18:
        return "Energía"


def reputation(w, owner, uid):
    if not active(w):
        return 0.5
    book = w["lab"]["socialBook"]
    p = book["people"].get(owner, {})
    link = p.get("links", {}).get(uid, {})
    work = book.get("appointments", {}).get("reputation", {}).get(uid, {})
    rep = book["people"].get(uid, {}).get("reliability", 0.5)
    return round(
        0.45 * rep
        + 0.2 * work.get("score", 0.5)
        + 0.25 * link.get("trust", 0.5)
        + 0.1 * link.get("strength", 0),
        4,
    )


def relay(w, b, by, log):
    if not active(w) or w["minute"] not in (805, 845):
        return
    firms = b["firms"].values()
    reserved = {u for f in firms for u in (f["owner"], f.get("worker"))}
    for f in firms:
        old = f.get("worker")
        if not old or f["minutes"] or f.get("relieved") or f["cash"] < f["offer"] + 2:
            continue
        h = w["homes"][f["home"] - 1]

        def distance(a):
            return hypot(a["x"] - h["x"], a["y"] - h["y"])

        former = by.get(old)
        if former and not reason(former) and distance(former) < 5:
            continue
        options = []
        for u, ask in b.get("reserves", {}).items():
            a = by.get(u)
            if u in reserved or reason(a) or a["home"] == f["home"] or ask > f["offer"]:
                continue
            d = distance(a)
            if d > 12 or (former and not reason(former) and d + 3 >= distance(former)):
                continue
            score = reputation(w, f["owner"], u)
            options.append((d - 4 * score, u, ask, score))
        if not options:
            continue
        _, u, ask, score = min(options)
        reserved.add(u)
        del b["reserves"][u]
        f.update(relieved=old, worker=u, wage=ask, selection=score)
        log(
            w,
            f,
            "Relevo",
            ask,
            worker=u,
            previous=old,
            reason=reason(former) or "Distancia",
        )
        w["lab"]["socialBook"]["people"][u]["storeDecision"] = dict(
            day=w["day"], choice="work", ask=ask, score=score, relief=True
        )


def finish(w, f, by, log):
    owner, uid = f["owner"], f.get("worker")
    if (
        not active(w)
        or uid == owner
        or uid not in by
        or owner not in by
        or f.get("review") == w["day"]
    ):
        return
    f["review"] = w["day"]
    # Un turno impedido por cuidados o compromisos prioritarios es neutral.
    protected = sum(
        n
        for k, n in f["delays"].items()
        if k
        in (
            "Cuidados",
            "Hogar",
            "Contrato",
            "Energía",
            "Salida",
            "Otra tarea",
            "Urgencia",
        )
    )
    if not f["minutes"] and protected:
        f["outcome"] = "Turno protegido"
        log(w, f, "Turno protegido", worker=uid)
        return
    people = w["lab"]["socialBook"]["people"]
    p, q = people[owner], people[uid]
    ok = f["minutes"] > 0
    # La evidencia de un turno parcial pesa en proporción al tiempo atendido.
    alpha = 0.2 * f["minutes"] / 60 if ok else 0.2
    label = "Cooperación" if ok else "Conflicto por inasistencia"
    for person, other in ((p, uid), (q, owner)):
        person.setdefault("links", {})
        link = bonds.touch(person, other, w["day"])
        if not ok:
            link["strength"] = bonds.limit(link["strength"] - 0.2)
        old = link.get("trust", 0.5)
        if ok and old < 0.5:
            label = "Reconciliación"
        link["trust"] = bonds.limit((1 - alpha) * old + alpha * int(ok))
    q["reliability"] = bonds.limit(
        (1 - alpha) * q.get("reliability", 0.5) + alpha * int(ok)
    )
    f.update(
        outcome=label, trust=p["links"][uid]["trust"], reliability=q["reliability"]
    )
    log(w, f, label, worker=uid, trust=f["trust"], reliability=q["reliability"])
    for person in (p, q):
        person["memory"] = [
            dict(
                day=w["day"],
                minute=900,
                kind="tienda",
                text=f"{label} · T{f['id']} · {owner} y {uid} · {f['minutes']} min",
            ),
            *person.get("memory", [])[:7],
        ]
