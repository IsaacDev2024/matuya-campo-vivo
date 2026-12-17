"""Metas acotadas, evaluaciones diferidas y transmisión por diálogos BESA."""

from collections import Counter
from copy import deepcopy
from math import ceil, log2
from .evidence import event
from . import criterios as policy

MODES = {
    "A": "Catálogo fijo",
    "P": "Preferencias",
    "B": "Individual",
    "C": "Social",
    "D": "Social y junta",
}
# Plantillas de planes autorizados. Las metas son predicados sobre observaciones futuras.
KINDS = {
    "energy": "Energía al cierre",
    "coverage": "Reserva ante escasez",
    "condition": "Conservación preventiva",
}
ACTIONS = {
    "energy": "Pausa fisiológica",
    "condition": "Conservando la vivienda",
    "coverage": "Organizando la despensa",
}


def mode(w):
    l = w.get("lab", {})
    return l.get("learningMode", "A") if l.get("flags", {}).get("ebdi") else "A"


def state(w):
    return w["lab"]["socialBook"].get("learning", {})


def write(w):
    # El estado se comparte entre pasos sin cambios. Nunca modificar el corte anterior.
    book = w["lab"]["socialBook"]
    r = book.get("learning")
    if r is None:
        r = dict(persons={}, days=[], log=[], votes=[], serial=0, closed=-1)
    elif r.get("edited") != w["tick"]:
        r = deepcopy(r)
    r["edited"] = w["tick"]
    book["learning"] = r
    return r


def person(r, u):
    return r["persons"].setdefault(
        u, dict(samples=[], preferences={}, goals={}, heard={}, episodes=[])
    )


def log(w, r, u, kind, g, **extra):
    row = dict(
        day=w["day"],
        tick=w["tick"],
        uid=u,
        event=kind,
        goal=g["id"],
        root=g["root"],
        metric=g["metric"],
        home=g["home"],
        **extra,
    )
    r["log"] = [row, *r["log"][:499]]
    person(r, u)["episodes"] = [row, *person(r, u)["episodes"][:19]]


def create(w, r, a, metric, target, source, origin=None):
    u = a["uid"]
    p = person(r, u)
    if metric in p["goals"]:
        return
    r["serial"] += 1
    key = "G" + str(r["serial"])
    g = dict(
        id=key,
        version=1,
        uid=u,
        home=a["home"],
        metric=metric,
        target=target,
        since=w["day"],
        expires=w["day"] + 14,
        root=origin["root"] if origin else key,
        parent=origin["id"] if origin else None,
        via=origin["uid"] if origin else None,
        source=source,
        trials=0,
        wins=0,
        prob=0.5,
        chain=([*origin["chain"], origin["uid"]] if origin else []),
    )
    p["goals"][metric] = g
    log(
        w,
        r,
        u,
        "recibida" if origin else "descubierta",
        g,
        via=g["via"],
        target=target,
        source=source,
    )


def eligible(w, g, a):
    return (
        g["home"] == a["home"]
        and g["since"] <= w["day"] <= g["expires"]
        and (not g["parent"] or mode(w) in ("C", "D"))
    )


def coverage(h):
    need = (h.get("food") or {}).get("need", 0)
    return sum(h.get("pantry", {}).values()) / need if need > 0 else None


def offer(w, a, options):
    m = mode(w)
    if m == "A":
        return
    p = state(w).get("persons", {}).get(a["uid"])
    if not p:
        return
    profile = policy.profile(w, a)
    for o in options:
        if o["tier"] > 1 and o["id"] in p["preferences"]:
            o["priorBase"] = o["base"]
            o["base"] = round(o["base"] * (0.8 + 0.4 * p["preferences"][o["id"]]), 4)
        if m != "P" and o["tier"] > 1:
            bonus = policy.alignment(profile, o["id"])
            if bonus:
                o["alignment"] = bonus
                o["base"] = round(o["base"] + bonus, 4)
    if m == "P":
        return
    h = w["homes"][a["home"] - 1]
    flags = w["lab"]["flags"]
    for k, g in sorted(p["goals"].items()):
        if not eligible(w, g, a):
            continue
        value = {
            "energy": a.get("energy"),
            "coverage": coverage(h),
            "condition": h.get("condition"),
        }[k]
        if value is None:
            continue
        if k == "energy" and value >= g["target"] + 12:
            continue
        if k == "condition" and (not flags["infrastructure"] or value >= g["target"]):
            continue
        if k == "coverage" and (
            not flags["commerce"]
            or value <= 0
            or w["minute"] > 1010
            or not policy.can_protect(h, g["target"])
        ):
            continue
        action = ACTIONS[k]
        if any(o["action"] == action for o in options):
            continue
        # B = beneficio estimado. Costes de tiempo y riesgo expresados en la misma escala.
        benefit = 0.95
        cost = min(0.18, 0.002 * (abs(a["x"] - a["homeX"]) + abs(a["y"] - a["homeY"])))
        risk = 0.08 * (1.5 - profile["tolerance"]) / (1 + g["trials"])
        social = 0.04 if g["parent"] and not g["trials"] else 0
        bonus = policy.alignment(profile, k)
        base = bonus + 0.22 + g["prob"] * benefit - cost - risk + social
        options.append(
            dict(
                id=g["id"],
                action=action,
                tier=2,
                family="supervivencia" if k == "energy" else "productiva",
                base=round(base, 4),
                x=a["homeX"],
                y=a["homeY"],
                metric=k,
                target=g["target"],
                prob=g["prob"],
                benefit=benefit,
                cost=cost,
                risk=risk,
                alignment=bonus,
                social=social,
                observed=value,
            )
        )


def selected(d):
    return next((o for o in d.get("options", []) if o["id"] == d["selected"]), {})


def protect(w, h, base):
    # Solo afecta las ventas de hoy, nunca el autoconsumo ni el saldo por sí solo.
    if mode(w) not in ("B", "C", "D"):
        return base
    b = w["lab"]["socialBook"]
    floor = base
    for u, p in b["people"].items():
        d = p.get("intention", {})
        if (
            d.get("home") != h["id"]
            or d.get("day") != w["day"]
            or not d.get("done")
            or d["done"] >= w["tick"]
        ):
            continue
        o = selected(d)
        if o.get("metric") != "coverage" or d.get("learningMode") != mode(w):
            continue
        floor = max(floor, o["target"] * h["food"]["need"])
    return floor


def learn(w, r, a, sample):
    u = a["uid"]
    p = person(r, u)
    d = w["lab"]["socialBook"]["people"][u].get("intention", {})
    today = (
        d.get("day") == w["day"]
        and d.get("home") == a["home"]
        and d.get("learningMode") == mode(w)
    )
    if today:
        opt = selected(d)
        k = opt.get("metric")
        outcome = None
        if d.get("done"):
            if k and sample[k] is not None:
                outcome = sample[k] + 1e-8 >= opt["target"]
            elif not k:
                outcome = a.get("stress", 100) <= d["stressBefore"]
        g = p["goals"].get(k)
        if g and g["id"] == d["selected"]:
            if outcome is not None:
                before = g["prob"]
                g["prob"] = round(before + 0.2 * (int(outcome) - before), 5)
                g["trials"] += 1
                g["wins"] += int(outcome)
                log(
                    w,
                    r,
                    u,
                    "evaluada",
                    g,
                    before=before,
                    after=g["prob"],
                    success=outcome,
                    observed=sample[k],
                    target=g["target"],
                    decision=d["tick"],
                    improvement=d.get("improvement"),
                    minutes=d["minutes"],
                )
            else:
                log(
                    w,
                    r,
                    u,
                    "sin desenlace",
                    g,
                    improvement=d.get("improvement"),
                    minutes=d["minutes"],
                    decision=d["tick"],
                )
        elif not k and outcome is not None:
            prev = p["preferences"].get(d["selected"], 0.5)
            new = round(0.8 * prev + 0.2 * int(outcome), 5)
            p["preferences"][d["selected"]] = new
            p["episodes"] = [
                dict(
                    day=w["day"],
                    tick=w["tick"],
                    event="preferencia",
                    goal=d["selected"],
                    before=prev,
                    after=new,
                    success=outcome,
                    decision=d["tick"],
                ),
                *p["episodes"][:19],
            ]
    p["samples"] = [
        sample,
        *[
            s
            for s in p["samples"]
            if s["home"] == a["home"] and w["day"] - s["day"] < 7
        ][:6],
    ]
    for k, g in list(p["goals"].items()):
        if (
            g["expires"] <= w["day"]
            or g["home"] != a["home"]
            or (g["trials"] >= 3 and not g["wins"])
        ):
            log(
                w,
                r,
                u,
                "retirada",
                g,
                reason="mudanza"
                if g["home"] != a["home"]
                else "vencimiento"
                if g["expires"] <= w["day"]
                else "sin éxitos",
            )
            del p["goals"][k]
            p.setdefault("cooldown", {})[k] = w["day"] + 7
    if mode(w) == "P":
        return
    for k in KINDS:
        if k in p["goals"] or p.get("cooldown", {}).get(k, 0) > w["day"]:
            continue
        cases = [s for s in p["samples"] if policy.signal(k, s)]
        if len(cases) < 2:
            continue
        values = [s[k] for s in cases]
        if k == "coverage":
            target = policy.reserve_target(w["homes"][a["home"] - 1], cases, sample)
            if target is None:
                continue
        elif k == "energy":
            target = min(50, ceil(sum(values) / len(values)) + 2)
        else:
            target = round(min(100, max(values) + 0.1), 2)
        create(w, r, a, k, target, [s["tick"] for s in cases])


def transmit(w, dialogue):
    if mode(w) not in ("C", "D") or dialogue.get("status") != "aceptada":
        return
    r = state(w)
    if not r or not any(
        r["persons"].get(u, {}).get("goals")
        for u in (dialogue["source"], dialogue["target"])
    ):
        return
    people = {a["uid"]: a for a in w["farmers"] if not a.get("absent")}
    u, v = dialogue["source"], dialogue["target"]
    if u not in people or v not in people or people[u]["home"] == people[v]["home"]:
        return
    for src, dst in [(u, v), (v, u)]:
        source = people[src]
        target = people[dst]
        for k, g in list(r["persons"].get(src, {}).get("goals", {}).items()):
            if (
                not g["wins"]
                or not eligible(w, g, source)
                or dst in g["chain"]
                or len(g["chain"]) >= 5
            ):
                continue
            recipient = r["persons"].get(dst, {})
            if g["root"] in recipient.get("heard", {}) or k in recipient.get(
                "goals", {}
            ):
                continue
            r = write(w)
            q = person(r, dst)
            trust = w["lab"]["people"][str(target["id"])]["trust"]
            trust = w["lab"]["trust"].get(f"{target['id']}-{source['id']}", trust)
            q["heard"][g["root"]] = w["day"]
            accepts = trust >= 0.45 and q.get("cooldown", {}).get(k, 0) <= w["day"]
            log(
                w,
                r,
                dst,
                "exposición" if accepts else "rechazo",
                g,
                via=src,
                recipientHome=target["home"],
                trust=trust,
                dialogue=dialogue["key"],
            )
            if accepts:
                create(w, r, target, k, g["target"], [dialogue["key"]], g)
            break


def council(w, r):
    # La obra sigue el proceso de asistencia, voto y pago de commons.
    from . import commons

    l = w["lab"]
    if mode(w) != "D" or not l["flags"]["council"] or not l["flags"]["water"]:
        return
    board = l.get("board")
    if board and board["state"] == "convocada":
        return
    if r["votes"] and w["day"] - r["votes"][0]["day"] < 7:
        return
    proponents = {}
    available = {a["uid"] for a in w["farmers"] if not a.get("absent")}
    for u, p in r["persons"].items():
        g = p["goals"].get("coverage")
        if (
            g
            and u in available
            and g["wins"]
            and g["parent"]
            and not w["homes"][g["home"] - 1].get("waterOK", True)
        ):
            proponents[g["home"]] = u
    if len(proponents) >= 3:
        commons.propose(w)
        l["board"]["learning"] = w["tick"]
        r["votes"] = [
            dict(
                day=w["day"],
                tick=w["tick"],
                proponents=list(proponents.values()),
                state="convocada",
            ),
            *r["votes"][:9],
        ]


def close(w):
    if mode(w) == "A" or state(w).get("closed") == w["day"]:
        return
    r = write(w)
    r["closed"] = w["day"]
    live = {a["uid"] for a in w["farmers"]}
    r["persons"] = {u: p for u, p in r["persons"].items() if u in live}
    for a in w["farmers"]:
        h = w["homes"][a["home"] - 1]
        food = h.get("food") or {}
        measured = food.get("day") == w["day"] and food.get("need", 0) > 0
        sample = dict(
            **policy.profile(w, a),
            stapleGap=policy.staple_gap(h, w["day"]) if measured else None,
            day=w["day"],
            tick=w["tick"],
            home=a["home"],
            energy=a["energy"],
            condition=h.get("condition")
            if w["lab"]["flags"]["infrastructure"]
            else None,
            coverage=coverage(h) if measured else None,
            missing=food.get("missing", 0),
            need=food.get("need", 0),
        )
        p = person(r, a["uid"])
        p["heard"] = {k: t for k, t in p["heard"].items() if w["day"] - t <= 90}
        if not a.get("absent"):
            learn(w, r, a, sample)
        else:
            p["goals"] = {
                k: g
                for k, g in p["goals"].items()
                if g["expires"] > w["day"] and g["home"] == a["home"]
            }
    council(w, r)
    goals = [g for p in r["persons"].values() for g in p["goals"].values()]
    counts = Counter(g["metric"] for g in goals)
    n = len(goals)
    r["days"] = [
        dict(
            day=w["day"],
            mode=mode(w),
            active=n,
            roots=len({g["root"] for g in goals}),
            adopters=len({g["home"] for g in goals if g["parent"] and g["trials"]}),
            contacts=len({g["home"] for g in goals if g["parent"]}),
            successes=sum(g["wins"] for g in goals),
            entropy=round(-sum((x / n) * log2(x / n) for x in counts.values()), 4)
            if n
            else None,
        ),
        *r["days"][:29],
    ]


def report(w, u):
    r = state(w)
    goals = [g for p in r.get("persons", {}).values() for g in p["goals"].values()]
    return dict(
        mode=mode(w),
        modes=MODES,
        kinds=KINDS,
        days=r.get("days", []),
        log=r.get("log", [])[:80],
        votes=r.get("votes", []),
        person=r.get("persons", {}).get(u),
        goals=goals,
    )
