"""Contexto personal y series de observación. Ninguna medida usa escenas futuras."""

from collections import Counter, defaultdict
from math import log2
from .incertidumbre import knob
from .humans import registry

IMPORTANT = {
    "contrato",
    "obra",
    "salud",
    "fallecimiento",
    "herencia",
    "matrimonio",
    "nacimiento",
    "conflicto",
    "reconciliación",
    "logro",
    "aprendizaje",
    "especialidad",
    "mentoría",
    "aviso",
    "retorno",
    "convivencia",
    "vocación",
}


def entropy(counts):
    counts = tuple(counts)
    n = sum(counts)
    return round(-sum((k / n) * log2(k / n) for k in counts if k), 4) if n else 0


def grief(w, h, lost):
    if not w["lab"]["flags"].get("psychology"):
        return
    book = w["lab"]["socialBook"]["people"]
    kin = {a["uid"] for a in w["farmers"] if a["home"] == h["id"]}
    kin.update(a["uid"] for a in h["relatives"])
    for u, p in book.items():
        if u in kin or lost in p["links"]:
            p.update(loss=lost, mourningUntil=w["day"] + (14 if u in kin else 5))


def update(w):
    book = w["lab"]["socialBook"]["people"]
    if not w["lab"]["flags"]["psychology"]:
        return
    d = w["day"]
    if w["minute"] == 330:
        for a in w["farmers"]:
            p = book[a["uid"]]
            traits = w["lab"]["people"][str(a["id"])]
            traits["tradition"] = round(
                0.98 * traits["tradition"]
                + 0.02 * p.get("values", traits["tradition"]),
                4,
            )
        for h in w["homes"]:
            adults = [w["lab"]["people"][str(i)]["tradition"] for i in h["members"]]
            if not adults:
                continue
            for a in h["relatives"]:
                if a["age"] < 18:
                    p = book[a["uid"]]
                    p["values"] = round(
                        0.98 * p.get("values", 0.5) + 0.02 * sum(adults) / len(adults),
                        4,
                    )
    events = [e for e in w["lab"]["outbox"] if e["kind"] in IMPORTANT]
    if not events:
        return
    by = {a["id"]: a["uid"] for a in w["farmers"]}
    for e in events:
        for uid in {
            e.get("uid") or by.get(e["agent"]),
            e.get("resident"),
            by.get(e["peer"]),
        }:
            if uid in book:
                p = book[uid]
                item = dict(
                    tick=w["tick"],
                    day=d,
                    minute=w["minute"],
                    kind=e["kind"],
                    text=e["text"],
                )
                p["episodes"] = [item, *p.get("episodes", [])[:31]]


def weigh(w, a, scores):
    if not w["lab"]["flags"]["psychology"]:
        return {}
    uid = a["uid"]
    p = w["lab"]["socialBook"]["people"][uid]
    h = w["homes"][a["home"] - 1]
    grief = max(0, p.get("mourningUntil", 0) - w["day"]) / 14
    bias = min(
        0.12,
        sum(
            0.03 * (1 - knob(w, "forget")) ** max(0, w["day"] - e["day"])
            for e in p.get("episodes", [])
            if e["kind"] == "reconciliación" and w["day"] - e["day"] < 14
        ),
    )
    support = 0.06 if w.get("village", {}).get("outreach") else 0
    strain = (
        0.12 * int(not h.get("powerOK", True)) + 0.1 * int(h.get("condition", 100) < 65)
        if w["lab"]["flags"]["infrastructure"]
        else 0
    )
    delta = {}
    for key in scores:
        noise = 0  # El sorteo se aplica una sola vez, al elegir el proyecto.
        effect = {
            "Visita vecinal": bias * knob(w, "influence") / 0.4
            + 0.12 * grief
            + support,
            "Descanso voluntario": 0.35 * grief + strain,
            "Faena habitual": -0.18 * grief,
        }.get(key, 0)
        delta[key] = dict(
            base=scores[key], adjust=round(effect, 4), noise=round(noise, 4)
        )
        scores[key] = round(scores[key] + effect + noise, 4)
    return delta


def observe(w):
    t = w["minute"]
    if t % 15:
        return
    v = w["village"]
    day = w["day"]
    people = registry(w)
    families = defaultdict(Counter)
    homes = {r["uid"]: h["id"] for h in w["homes"] for r in h["relatives"]}
    activity = Counter()
    book = w["lab"]["socialBook"]["people"]
    for uid, a in people.items():
        p = book[uid]
        if p.get("sampleDay") != day:
            p.update(sampleDay=day, samples={})
        action = a.get("action", "Sin registro")
        p["samples"][action] = p["samples"].get(action, 0) + 1
        activity[action] += 1
        families[a.get("home") or homes.get(uid)][action] += 1
    for h in w["homes"]:
        h["diversity"] = entropy(families[h["id"]].values())
    cash = sorted(max(0, a["cash"]) for a in w["farmers"])
    total = sum(cash)
    n = len(cash)
    m = w.get("municipal", {})
    assets = v["assets"] if w["lab"]["flags"]["infrastructure"] else {}
    point = dict(
        day=day,
        tick=w["tick"],
        minute=t,
        individual=round(
            sum(entropy(book[u]["samples"].values()) for u in people)
            / max(1, len(people)),
            3,
        ),
        household=round(sum(h["diversity"] for h in w["homes"]) / len(w["homes"]), 3),
        social=entropy(activity.values()),
        economic=entropy(cash),
        gini=round(
            sum((2 * i - n - 1) * x for i, x in enumerate(cash, 1)) / (n * total), 4
        )
        if total
        else None,
        teaching=m.get("taught", 0),
        uncovered=m.get("uncovered", 0),
        pending=m.get("generated", 0) - m.get("removed", 0),
        energy=v.get("outages") if assets else None,
        water=w["lab"].get("withoutWater", 0),
        condition=round(sum(a["condition"] for a in assets.values()) / len(assets), 2)
        if assets
        else None,
        balance=round(w["society"]["state"]["budget"], 2),
        contracts=len(v["contracts"]) if w["lab"]["flags"]["careers"] else 0,
        working=len(v["working"]),
        n=len(people),
        actions=dict(activity.most_common(6)),
    )
    v["sample"] = point
    if not v["days"] or day != v["days"][-1]["day"]:
        v["days"] = [*v["days"][-29:], point]
    else:
        v["days"][-1] = point
