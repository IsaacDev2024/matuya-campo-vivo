"""Procesos experimentales por minuto simulado. Estado serializable por mundo."""

from math import exp
from .evidence import event, stream

DEFAULTS = dict(
    variability=25,
    influence=40,
    wear=30,
    incidence=15,
    emotion=70,
    forget=20,
    recovery=50,
    volatility=15,
)
KINDS = (
    "personal",
    "familiar",
    "comunitario",
    "económico",
    "ambiental",
    "institucional",
)


def setup(w):
    return w["lab"].setdefault(
        "risk", dict(settings=DEFAULTS.copy(), active=[], history=[], serial=0)
    )


def knob(w, key):
    return w.get("lab", {}).get("risk", {}).get("settings", DEFAULTS)[key] / 100


def configure(w, k, v):
    if type(v) is not int or not 0 <= v <= 100:
        raise ValueError("Se requiere un entero entre 0 y 100")
    setup(w)["settings"][k] = v


def intensity(w, kind):
    return sum(
        e["level"]
        for e in w.get("lab", {}).get("risk", {}).get("active", [])
        if e["kind"] == kind
    )


def pressure(w, a, home):
    return min(
        1,
        sum(
            e["level"]
            for e in w["lab"]["risk"]["active"]
            if (e["kind"] == "personal" and e["uid"] == a["uid"])
            or (e["kind"] == "familiar" and e["home"] == home)
        ),
    )


def sample(w, e):
    group = [
        a
        for a in w["farmers"]
        if (not e["uid"] or e["uid"] == a["uid"])
        and (not e["home"] or a["home"] == e["home"])
    ]
    values = [a["stress"] for a in group if "stress" in a]
    return dict(
        tick=w["tick"],
        workers=len(values),
        stress=round(sum(values) / len(values), 3) if values else None,
        shortage=round(
            sum((h.get("food") or {}).get("missing", 0) for h in w.get("homes", [])), 3
        ),
        cash=w.get("shop", {}).get("cash"),
        repairs=w.get("village", {}).get("repairs"),
    )


def start(w, kind, manual=False, peak=None, hours=None):
    r = setup(w)
    if (
        (peak is not None and (type(peak) is not int or not 1 <= peak <= 100))
        or (hours is not None and (type(hours) is not int or not 1 <= hours <= 72))
        or kind not in KINDS
        or not w["farmers"]
        or any(e["kind"] == kind for e in r["active"])
    ):
        raise ValueError("Incidente no disponible o ya activo")
    r["serial"] += 1
    t = w["tick"]
    rng = stream(w, "impact", kind, t, manual)
    a = rng.choice(sorted(w["farmers"], key=lambda x: x["uid"]))
    home = a["home"] if kind in KINDS[:2] else 0
    agent = a["id"] if kind == "personal" else 0
    level = round(rng.uniform(0.25, 0.85), 4)
    if peak is not None:
        level = peak / 100
    e = dict(
        id=r["serial"],
        kind=kind,
        start=t,
        until=t + (hours or rng.randint(6, 36)) * 60,
        manual=manual,
        uid=a["uid"] if agent else "",
        agent=agent,
        home=home,
        peak=level,
        level=level,
        load=0,
    )
    e["before"] = sample(w, e)
    r["active"].append(e)
    event(
        w,
        "incidente",
        f"#{e['id']} {kind} · intensidad {level}",
        agent,
        home,
        amount=level,
    )


def advance(w):
    r = setup(w)
    t = w["tick"]
    for e in r["history"]:
        if "follow" not in e and t >= e["end"] + 1440:
            e["follow"] = sample(w, e)
    for e in r["active"][:]:
        if t % 15 == 0:
            e["during"] = sample(w, e)
        if t >= e["until"]:
            # La red comunitaria de apoyo acelera la disipación del efecto directo.
            support = bool(w.get("village", {}).get("outreach"))
            e["level"] = max(
                0,
                e["level"]
                - e["peak"]
                * (1 + 5 * knob(w, "recovery"))
                * (1 + 0.2 * support)
                / 1440,
            )
            if e["level"] < 1e-9:
                e.update(level=0, end=t, final=sample(w, e))
                r["active"].remove(e)
                r["history"] = [e, *r["history"][:11]]
                event(
                    w,
                    "remisión",
                    f"#{e['id']} {e['kind']} · fin del efecto directo",
                    e["agent"],
                    e["home"],
                )
                continue
        e["load"] += e["level"]
    if w["minute"] == 300 and w["farmers"]:
        rng = stream(w, "incident", w["day"])
        if rng.random() < knob(w, "incidence"):
            kind = rng.choice(KINDS)
            if not intensity(w, kind):
                start(w, kind)


def project(w, a, scores):
    temp = knob(w, "variability") * (
        0.18 + 0.24 * knob(w, "emotion") * a.get("stress", 0) / 100
    )
    best = max(scores, key=scores.get)
    weights = {
        k: exp((v - scores[best]) / temp) if temp else float(k == best)
        for k, v in scores.items()
    }
    total = sum(weights.values())
    probs = {k: v / total for k, v in weights.items()}
    draw = stream(w, "project", w["day"], a["uid"]).random()
    cumulative = 0
    for k, p in probs.items():
        cumulative += p
        if draw < cumulative:
            break
    return k, dict(temperature=temp, probabilities=probs, draw=draw, best=best)
