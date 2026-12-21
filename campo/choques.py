"""Choques de precios (opción `choques`).

Fuente: WellProdSim, PerturbationGenerator/PeriodicGuards/NaturalPhenomena.java y
MarketPlaceState.changePrice, con perturbation.probability.value = 0.01:
- cada día, con probabilidad 0,01, ocurre un choque;
- el tipo se sortea entre subir o bajar el precio de un cultivo (arroz o raíces, al
  azar), de las herramientas o de la semilla;
- la magnitud es 5 + 5·k por ciento, con k entero en [0, 31] (5 % a 160 %);
- el cambio es permanente: se acumula sobre el precio vigente.
En la tesis una bajada de más del 100 % deja el precio negativo; aquí el factor
no baja de 0,1 (D). En Matuya "raíces" es el ñame.
"""

from .evidence import event, stream

P = 0.01  # probabilidad diaria de un choque (tesis: perturbation.probability.value)
FLOOR = 0.1  # factor mínimo de precio; la tesis permite negativos (D)
KINDS = ("sube cultivo", "sube herramientas", "sube semilla",
         "baja cultivo", "baja herramientas", "baja semilla")


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("choques", False)


def state(w):
    return w.setdefault("choques", dict(crop={}, tools=1.0, seeds=1.0, log=[]))


def factor(w, kind, crop=None):
    if not enabled(w):
        return 1.0
    s = w.get("choques")
    if not s:
        return 1.0
    return s["crop"].get(crop, 1.0) if kind == "crop" else s[kind]


def day(w):
    if not enabled(w):
        return None
    r = stream(w, "choque", w["day"])
    if r.random() >= P:
        return None
    s = state(w)
    kind = KINDS[r.randrange(len(KINDS))]
    pct = 5 + 5 * r.randrange(32)
    sign = 1 if kind.startswith("sube") else -1
    what = kind.split()[1]
    f = 1 + sign * pct / 100
    if what == "cultivo":
        crop = "rice" if r.random() < 0.5 else "yam"
        s["crop"][crop] = round(max(FLOOR, s["crop"].get(crop, 1.0) * f), 4)
        label = "arroz" if crop == "rice" else "ñame"
    else:
        key = "tools" if what == "herramientas" else "seeds"
        s[key] = round(max(FLOOR, s[key] * f), 4)
        label = what
    s["log"] = [dict(day=w["day"], kind=kind, pct=pct, label=label), *s["log"][:19]]
    event(w, "mercado", f"Choque de precios: {'sube' if sign > 0 else 'baja'} {label} {pct} %")
    return kind, pct
