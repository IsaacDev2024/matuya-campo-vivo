"""Observación de redes y decisiones locales. Sin estado global ni reloj propio."""

from collections import Counter
from math import log2
from statistics import fmean

from . import bonds, tejido
from .evidence import profile, stream

FLAGS = ("mindSocial", "collective", "localMarket", "landscape", "networkStudy")
PROJECTS = {"Agua": "Acueducto", "Energía": "Red eléctrica", "Semillas": None}


def memory(p):
    return p.setdefault("socialMind", {"gratitude": {}, "learning": 0, "episodes": []})


def remember(w, p, kind, peer, value):
    m = memory(p)
    m["episodes"] = [
        {"day": w["day"], "kind": kind, "peer": peer, "value": round(value, 3)},
        *m["episodes"][:11],
    ]


def favor(w, b, donor, receiver, kg):
    if not w["lab"]["flags"].get("mindSocial"):
        return
    a, c = (b["people"][u] for u in (donor, receiver))
    for p, u, sign in ((a, receiver, -1), (c, donor, 1)):
        ledger = memory(p)["gratitude"]
        ledger[u] = round(max(-5, min(5, ledger.get(u, 0) + sign * kg)), 3)
        if len(ledger) > 12:
            del ledger[next(iter(ledger))]
        remember(w, p, "Recibió ayuda" if sign > 0 else "Compartió", u, kg)


def offer(w, a, b, signals):
    flags = w["lab"]["flags"]
    if (
        not flags.get("collective")
        or not a.get("id")
        or a["age"] < 18
        or a.get("absent")
        or w["minute"] != 930
    ):
        return
    uid = a["uid"]
    p = b["people"][uid]
    traits = profile(w, a)
    m = memory(p)
    friends = w["lab"]["socialBook"]["people"][uid]["links"]
    contacts = [
        b["people"][v].get("socialMind", {}) for v in friends if v in b["people"]
    ]
    norm = fmean(int(x.get("attended", False)) for x in contacts) if contacts else 0
    h = w["homes"][a["home"] - 1]
    rng = stream(w, "opinión", uid, w["day"])
    assets = w.get("village", {}).get("assets", {})
    estimates = {}
    for key, name in PROJECTS.items():
        lack = (
            1 - assets.get(name, {}).get("condition", 100) / 100
            if name
            else float(sum((h.get("pantry") or {}).values()) < 1)
        )
        peers = sum(x.get("previous") == key for x in contacts) / max(1, len(contacts))
        estimates[key] = round(lack * 0.55 + 0.25 * peers + rng.uniform(-0.15, 0.15), 3)
    personal = flags.get("mindSocial")
    m.update(
        estimates=estimates,
        day=w["day"],
        norm=round(norm, 3),
        traits={
            k: traits[k]
            for k in (
                "social",
                "curiosity",
                "duty",
                "solidarity",
                "resilience",
                "trust",
            )
        },
    )
    signals.update(
        assembly=True,
        desire=traits["solidarity"] if personal else 0.5,
        belong=norm,
        reward=m["learning"] if personal else 0,
        thanks=min(1, sum(max(0, v) for v in m["gratitude"].values()))
        if personal
        else 0,
        cause=max(estimates, key=estimates.get),
    )


def assign(w, a, b):
    if not w["lab"]["flags"].get("collective") or not 945 <= w["minute"] < 1050:
        return
    plan = b.get("gathering", {})
    if plan.get("day") != w["day"] or a["uid"] not in plan["invited"]:
        return
    if (a.get("travel") or {}).get("ride") or any(
        a.get(k) for k in ("assignment", "outing", "houseTask", "careDuty", "absent")
    ):
        return
    i = plan["invited"][a["uid"]]
    a.update(
        assignment="Minga de " + plan["cause"],
        destX=8 + (i % 6) * 0.48,
        destY=8 - (i // 6) * 0.46,
    )


def convene(w, b, by):
    groups = {}
    profiles = w["lab"]["socialBook"]["people"]
    for u, p in b["people"].items():
        m = p.get("socialMind", {})
        if m.get("day") != w["day"]:
            continue
        m.update(previous=m.get("chosen"), attended=False)
        if m.get("chosen"):
            groups.setdefault(m["chosen"], []).append(u)
    # Componentes conexas de voluntarios que coinciden sobre un problema.
    components = []
    for cause, members in groups.items():
        adj = {u: set() for u in members}
        for u in members:
            for v in profiles[u]["links"]:
                if v in adj:
                    adj[u].add(v)
                    adj[v].add(u)
        unseen = set(members)
        while unseen:
            todo = [min(unseen)]
            group = set()
            while todo:
                u = todo.pop()
                if u in group:
                    continue
                group.add(u)
                unseen.discard(u)
                todo.extend(adj[u] - group)
            if len(group) >= 3:
                components.append(
                    (cause, sorted(group, key=lambda u: (-len(adj[u]), u)))
                )
    b["gathering"] = {
        "day": w["day"],
        "invited": {},
        "cause": None,
        "votes": {k: len(v) for k, v in groups.items()},
        "groups": len(components),
        "visits": {},
    }
    if not components:
        return
    cause, team = max(components, key=lambda x: len(x[1]))
    plan = b["gathering"]
    plan.update(
        cause=cause, leader=team[0], invited={u: i for i, u in enumerate(team[:24])}
    )
    tejido.record(
        w, b, "Convocatoria", f"{cause} · {len(team)} personas conectadas", team[0]
    )


def settle(w, b, by):
    g = b.get("gathering", {})
    if g.get("day") != w["day"] or not g["cause"] or g.get("closed"):
        return
    if 945 <= w["minute"] < 1050:
        for u in g["invited"]:
            if by.get(u, {}).get("action") == "Minga de " + g["cause"]:
                g["visits"][u] = g["visits"].get(u, 0) + 1
    if w["minute"] != 1050:
        return
    g["closed"] = True
    team = [u for u, n in g["visits"].items() if n >= 2 and u in by]
    success = len(team) >= 3
    g.update(success=success, participants=len(team))
    if success:
        name = PROJECTS[g["cause"]]
        asset = w.get("village", {}).get("assets", {}).get(name)
        if asset:
            asset["condition"] = min(100, asset["condition"] + 0.12 * len(team))
        elif not name:
            for u in team:
                f = profile(w, by[u])
                f["skill"] = min(1, f["skill"] + 0.015)
        if w["lab"]["flags"].get("socialLife"):
            profiles = w["lab"]["socialBook"]["people"]
            for i, u in enumerate(team):
                v = team[i - 1]
                bonds.touch(profiles[u], v, w["day"])
                bonds.touch(profiles[v], u, w["day"])
    for u in g["invited"]:
        if u not in by:
            continue
        p = b["people"][u]
        m = memory(p)
        m["attended"] = u in team
        outcome = 1 if success and u in team else -0.25
        m["learning"] = round(0.8 * m["learning"] + 0.2 * outcome, 3)
        remember(w, p, "Minga de " + g["cause"], g["leader"], outcome)
    tejido.record(
        w,
        b,
        "Minga",
        g["cause"]
        + f" · {len(team)} asistentes · "
        + ("realizada" if success else "sin quórum"),
        *team,
    )


def market(w, b, by):
    if not w["lab"]["flags"].get("commerce"):
        return
    # Crédito comercial entre hogares distintos, con vencimiento y reserva de efectivo.
    data = b.setdefault(
        "creditCircle", {"loans": [], "defaults": 0, "paid": 0, "volume": 0}
    )
    if data.get("day") == w["day"]:
        return
    data["day"] = w["day"]
    barter(w, b)
    pending = []
    for loan in data["loans"]:
        u, v = loan["from"], loan["to"]
        if loan["due"] > w["day"]:
            pending.append(loan)
            continue
        paid = 0
        if u in by and v in by:
            paid = tejido.transfer(
                by[v],
                "cash",
                by[u],
                "cash",
                min(loan["amount"], max(0, by[v]["cash"] - 2)),
            )
        data["paid"] += paid
        if paid < loan["amount"]:
            data["defaults"] += 1
            if v in b["people"]:
                b["people"][v]["reputation"] = max(
                    0, b["people"][v]["reputation"] - 0.05
                )
        tejido.record(
            w,
            b,
            "Vencimiento",
            f"Restitución · {paid:.2f} UM de {loan['amount']:.2f}",
            v,
            u,
        )
    data["loans"] = pending
    busy = {u for q in pending for u in (q["from"], q["to"])}
    profiles = w["lab"]["socialBook"]["people"]
    candidates = {
        a["uid"]: a for a in w["farmers"] if a["age"] >= 18 and not a.get("absent")
    }
    for u, a in sorted(candidates.items(), key=lambda x: x[1]["cash"]):
        if a["cash"] >= 3 or u in busy or b["people"][u]["reputation"] < 0.35:
            continue
        for v, x in sorted(
            profiles[u]["links"].items(), key=lambda z: -z[1]["strength"]
        ):
            c = candidates.get(v)
            if (
                not c
                or v in busy
                or c["home"] == a["home"]
                or c["cash"] < 25
                or x["strength"] < 0.3
            ):
                continue
            amount = tejido.transfer(c, "cash", a, "cash", 2)
            data["volume"] += amount
            pending.append({"from": v, "to": u, "due": w["day"] + 3, "amount": amount})
            busy.update((u, v))
            tejido.record(
                w, b, "Crédito vecinal", "2 UM sin interés por tres días", v, u
            )
            break


def terrain(w, b):
    data = b.setdefault("landUse", {"paths": {}, "idle": {}, "last": {}})
    trails = data["paths"]
    last = {}
    for a in w["farmers"]:
        if a.get("indoors"):
            continue
        cell = (round(a["x"] / 2), round(a["y"] / 2))
        uid = a["uid"]
        last[uid] = list(cell)
        prev = data["last"].get(uid)
        if (
            prev
            and prev != last[uid]
            and abs(cell[0] - prev[0]) + abs(cell[1] - prev[1]) == 1
        ):
            key = ",".join(
                map(str, sorted([prev, last[uid]])[0] + sorted([prev, last[uid]])[1])
            )
            trails[key] = trails.get(key, 0) + 1
    data["last"] = last
    if w["minute"] == 0:
        for i, z in enumerate(w["plots"]):
            key = str(i)
            days = data["idle"].get(key, 0) + 1 if z["crop"] == "empty" else 0
            data["idle"][key] = days
            if days >= 3:
                z["fertility"] = min(100, z.get("fertility", 75) + 0.3)
        data["paths"] = {k: round(n * 0.85, 2) for k, n in trails.items() if n > 1}
    if w["minute"] % 60 == 0:
        w["footpaths"] = [
            [*[int(v) * 2 for v in k.split(",")], round(n, 1)]
            for k, n in Counter(data["paths"]).most_common(96)
            if n >= 4
        ]


def measure(w, b, by):
    people = w["farmers"]
    if not people:
        return
    ids = {a["uid"] for a in people}
    profiles = w["lab"]["socialBook"]["people"]
    edges = {
        tuple(sorted((u, v)))
        for u in ids
        for v in profiles[u]["links"]
        if v in ids and u != v
    }
    degree = Counter(u for e in edges for u in e)
    side = {a["uid"]: a["community"] for a in people}
    m = len(edges)
    volumes = Counter(side[u] for e in edges for u in e)
    q = (
        sum(side[u] == side[v] for u, v in edges) / m
        - sum((x / (2 * m)) ** 2 for x in volumes.values())
        if m
        else 0
    )
    counts = Counter(a.get("action") for a in people)
    n = len(ids)
    entropy = -sum(x / n * log2(x / n) for x in counts.values())
    g = b.get("gathering", {})
    votes = g.get("votes", {}) if g.get("day") == w["day"] else {}
    total = sum(votes.values())
    row = {
        "day": w["day"],
        "minute": w["minute"],
        "tick": w["tick"],
        "entropy": round(entropy, 3),
        "density": round(2 * m / max(1, n * (n - 1)), 5),
        "modularity": round(q, 4),
        "leader": max(sorted(ids), key=lambda u: degree[u]),
        "degree": max(degree.values(), default=0),
        "adoption": round(total / n, 4),
        "diversity": round(1 - sum((v / total) ** 2 for v in votes.values()), 4)
        if total
        else 0,
        "paths": len(w.get("footpaths", [])),
    }
    row.update(indicators(w, b))
    history = b.setdefault("networkDays", [])
    if history and abs(row["modularity"] - history[-1]["modularity"]) > 0.05:
        tejido.record(
            w,
            b,
            "Cambio de red",
            "Variación de modularidad superior a 0,05",
            row["leader"],
        )
    b["networkDays"] = [*history[-89:], row]


def advance(w, b, by):
    flags = w["lab"]["flags"]
    t = w["minute"]
    if flags.get("landscape"):
        terrain(w, b)
    else:
        w.pop("footpaths", None)
    if flags.get("collective"):
        if t == 930:
            convene(w, b, by)
        settle(w, b, by)
    if t == 1005 and flags.get("localMarket"):
        market(w, b, by)
    if t == 1065 and flags.get("networkStudy"):
        measure(w, b, by)


def barter(w, b):
    """Diversificación de la despensa por intercambio a precios de referencia."""
    prices = w["shop"]["prices"]
    households = []
    for h in w["homes"]:
        stock = h.get("pantry")
        if not stock:
            continue
        k = max(stock, key=stock.get)
        if (
            stock[k] > 2 * max(1, (h.get("food") or {}).get("need", 0)) + 1
            and prices.get(k, 0) > 0
        ):
            households.append((h, k))
    used = set()
    swapped = []
    for h, k in households:
        if h["id"] in used:
            continue
        for c, j in households:
            if j == k or c["id"] in used or c["side"] != h["side"]:
                continue
            if h["pantry"].get(j, 0) >= 1 or c["pantry"].get(k, 0) >= 1:
                continue
            value = min(prices[k], prices[j])
            for source, target, food in ((h, c, k), (c, h, j)):
                qty = value / prices[food]
                source["pantry"][food] -= qty
                target["pantry"][food] = target["pantry"].get(food, 0) + qty
            used.update([h["id"], c["id"]])
            swapped.append([h["id"], c["id"], k, j, round(value, 3)])
            break
    b["barter"] = dict(day=w["day"], swaps=swapped)
    if swapped:
        tejido.record(w, b, "Trueque", f"{len(swapped)} intercambios entre hogares")


def indicators(w, b):
    """Medidas territoriales con vecindad física de cinco unidades."""
    homes = w["homes"]
    values = [h.get("worth", 0) for h in homes]
    avg = fmean(values) if values else 0
    dev = [x - avg for x in values]
    pairs = [
        (i, j)
        for i, h in enumerate(homes)
        for j, c in enumerate(homes[:i])
        if (h["x"] - c["x"]) ** 2 + (h["y"] - c["y"]) ** 2 <= 25
    ]
    denom = sum(x * x for x in dev)
    moran = (
        round(
            len(homes) * sum(dev[i] * dev[j] for i, j in pairs) / len(pairs) / denom, 4
        )
        if denom and pairs
        else None
    )
    previous = b.get("lastRanks", {})
    current = {
        str(h["id"]): h.get("quintile") for h in homes if h.get("quintile") is not None
    }
    common = current.keys() & previous.keys()
    b["lastRanks"] = current
    by = {a["uid"]: a for a in w["farmers"]}
    related = [(a, by[u]) for a in by.values() for u in a.get("parents", []) if u in by]
    minds = b["people"]
    opinions = {u: p.get("socialMind", {}).get("chosen") for u, p in minds.items()}
    compared = [
        (opinions.get(a["uid"]), opinions.get(c["uid"]))
        for a, c in related
        if opinions.get(a["uid"]) and opinions.get(c["uid"])
    ]
    stats = Counter(a.get("employer") for a in by.values() if a.get("employer"))
    jobs = sum(stats.values())
    incidence = sum((h.get("food") or {}).get("missing", 0) > 0 for h in homes) / max(
        1, len(homes)
    )
    if incidence > 0.25:
        b.setdefault("shortageStart", w["day"])
    if incidence <= 0.1 and "shortageStart" in b:
        b["recovery"] = w["day"] - b.pop("shortageStart")
        tejido.record(
            w, b, "Recuperación", f"{b['recovery']} días hasta reducir el déficit"
        )
    assets = sorted(max(0, x) for x in values)
    gini = (
        sum((2 * i - len(assets) - 1) * x for i, x in enumerate(assets, 1))
        / (len(assets) * sum(assets))
        if sum(assets)
        else None
    )
    return dict(
        gini=round(gini, 4) if gini is not None else None,
        moran=moran,
        mobility=sum(current[k] != previous[k] for k in common),
        matched=len(common),
        shared=sum(x == y for x, y in compared),
        pairs=len(compared),
        concentration=round(sum((x / jobs) ** 2 for x in stats.values()), 4)
        if jobs
        else None,
        shortage=round(incidence, 4),
        recovery=b.get("recovery"),
    )
