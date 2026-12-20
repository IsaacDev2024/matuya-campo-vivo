"""Peligros del trabajo y de la naturaleza (opción `peligros`).

Cada minuto de exposición tiene una probabilidad de accidente según lo que la
persona está haciendo. El accidente entra a la cadena de auxilio si esa opción
está encendida (gravedad, quién lo ve, quién ayuda, traslado al puesto); si no,
deja reposo, cansancio y estrés.

Nadie conoce un accidente que no vivió, vio o le contaron: el miedo de cada
persona sale de su memoria (propia, del hogar o de lo que vio).

Valores propuestos por delegación (D), pendientes de fuente del modelador.
Referencias para revisarlos: INS, boletines de accidente ofídico (Colombia,
~5.000 casos al año, la mayoría en trabajo agrícola); FASECOLDA y Mintrabajo,
accidentalidad laboral en agricultura y silvicultura.
"""

from math import hypot

from . import auxilio, transito
from .evidence import event, profile, stream

# acción: (accidentes por hora de exposición, causas con su peso) (D)
HAZARDS = {
    "Tumbando monte": (0.0025, (("caída de árbol", 0.35), ("machetazo", 0.35), ("mordedura de serpiente", 0.30))),
    "Preparando terreno": (0.00015, (("machetazo", 0.6), ("mordedura de serpiente", 0.25), ("caída", 0.15))),
    "Cosechando": (0.00015, (("machetazo", 0.6), ("mordedura de serpiente", 0.25), ("caída", 0.15))),
    "Regando": (0.00008, (("caída", 0.5), ("mordedura de serpiente", 0.5))),
    "Revisando": (0.00006, (("mordedura de serpiente", 0.6), ("caída", 0.4))),
    "Ordeñando": (0.0004, (("patada de vaca", 1.0),)),
    "Volteando compost": (0.0001, (("mordedura de serpiente", 0.5), ("golpe con herramienta", 0.5))),
    "Moliendo maíz": (0.0003, (("atrapamiento en el molino", 1.0),)),
    "Prensando palma": (0.0003, (("golpe con herramienta", 1.0),)),
    "Trabajando en la bloquera": (0.0003, (("golpe con herramienta", 1.0),)),
    "Haciendo queso": (0.0001, (("quemadura", 1.0),)),
}
SNAKE_EDGE = 3.0  # cerca del monte (|x| o |y| > 50) hay más serpientes (D)
EDGE = 50.0
ILL_DAYS = {"leve": 0, "moderado": 2, "grave": 7}  # reposo sin cadena de auxilio (D)
EFFECTS = auxilio.EFFECTS
SEEN = auxilio.R_NOTICE  # distancia a la que alguien al aire libre nota el accidente
SLEEP = auxilio.SLEEP
MEMORY = 20
SELVA = ("Tumbando monte",)


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("peligros", False)


def book(w):
    return w.setdefault("peligros", dict(memory={}, stats={}))


def chance(w, a):
    """Probabilidad por minuto para la acción actual y las causas con su peso."""
    h = HAZARDS.get(a.get("action") or "")
    if not h:
        return 0.0, ()
    per_hour, causes = h
    near = max(abs(a.get("x", 0)), abs(a.get("y", 0))) > EDGE
    weights = tuple((c, p * (SNAKE_EDGE if near and c == "mordedura de serpiente" else 1)) for c, p in causes)
    scale = sum(p for _, p in weights) / sum(p for _, p in causes)
    return per_hour / 60 * scale, weights


def remember(w, uid, cause, place, level, how):
    mem = book(w)["memory"].setdefault(uid, [])
    mem.insert(0, dict(day=w["day"], cause=cause, place=place, level=level, how=how))
    del mem[MEMORY:]


def fear(w, uid, place="selva", weight=None, half_life=180):
    """Miedo aprendido a un lugar: accidentes recordados, más pesados si fueron graves."""
    weight = weight or {"leve": 0.1, "moderado": 0.3, "grave": 0.6}
    total = 0.0
    for m in book(w)["memory"].get(uid, []):
        if m["place"] == place:
            total += weight[m["level"]] * 0.5 ** ((w["day"] - m["day"]) / half_life)
    return total


def injure(w, a, cause, p, draw):
    """El accidente ya ocurrió. Devuelve la gravedad."""
    place = "selva" if a.get("action") in SELVA else "campo"
    if auxilio.enabled(w):
        s = transito.state(w)
        before = len(s["alerts"])
        auxilio.accident(w, a, dict(kind=cause, condition=100, hazard=True), s, p, draw, transito.record)
        level = s["alerts"][-1]["severity"] if len(s["alerts"]) > before else "leve"
    else:
        level, _ = auxilio.severity(w, a["uid"], cause)
        energy, stress = EFFECTS[level]
        a["energy"] = max(0, a["energy"] - energy)
        a["stress"] = min(100, a.get("stress", 0) + stress)
        prof = profile(w, a)
        if ILL_DAYS[level]:
            prof["ill"] = max(prof.get("ill", 0), w["day"] + ILL_DAYS[level])
        event(w, "peligro", f"Accidente {level}: {cause} ({a.get('action')})", a["id"], a["home"])
    st = book(w)["stats"].setdefault(cause, dict(leve=0, moderado=0, grave=0))
    st[level] += 1
    # Quién se entera: la persona, su hogar (se lo cuentan) y quien estaba cerca y despierto.
    remember(w, a["uid"], cause, place, level, "vivido")
    for b in w["farmers"]:
        if b is a or b.get("absent"):
            continue
        if b["home"] == a["home"]:
            remember(w, b["uid"], cause, place, level, "contado")
        elif (not b.get("indoors") and b.get("action") not in SLEEP
              and hypot(b["x"] - a["x"], b["y"] - a["y"]) <= SEEN):
            remember(w, b["uid"], cause, place, level, "visto")
    return level


def observe(w):
    if not enabled(w):
        return
    for a in w["farmers"]:
        if a.get("absent"):
            continue
        p, causes = chance(w, a)
        if not p:
            continue
        r = stream(w, "peligro", a["uid"], w["tick"])
        draw = r.random()
        if draw >= p:
            continue
        u = r.random() * sum(c for _, c in causes)
        for cause, weight in causes:
            u -= weight
            if u <= 0:
                break
        injure(w, a, cause, p, draw)
