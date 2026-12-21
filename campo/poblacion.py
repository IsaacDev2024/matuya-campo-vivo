"""Parámetros de población de la tesis (opción `poblacionTesis`).

Fuentes (tesis = WellProdSim):
- Heterogeneidad v_i = v_def (1 + ξ_i), ξ_i ∼ U(−δ, δ), δ = 0,40 (SMCS ec. 14; wpsConfig
  pfagent.variance = 0.4, getFarmerProfile).
- Afinidades por familia: social 0,6, familiar 0,7, ocio 0,4 y amigos 0,6
  (PeasantFamilyProfile.yml), cada una con su variación.
- Gasto en ocio: con probabilidad 0,5 una actividad de ocio cuesta U(0, mín{30.000 COP;
  0,05 M}), con un tope de 60.000 COP al mes por familia (SMCS III-B).
- Mínimo vital 12.000 COP por día con su variación (wpsConfig pfagent.minimalVital). En Matuya
  el mínimo vital es la canasta de comida (indices.py); aquí se guarda el valor del hogar para
  la búsqueda de ayuda (metasbdi.py).

Adaptaciones de Matuya (D):
- La variación se sortea una vez por hogar y por variable, con su propia semilla. No cambia el
  dinero de hogares que ya existen: inventarlo sería magia; solo se aplica a las variables nuevas
  de la tesis (salud, afinidades, mínimo vital, herramientas iniciales).
- El gasto en ocio se paga a la tienda del pueblo, que vende lo que se consume (sin magia).
"""

from .evidence import stream, event

DELTA = 0.40  # δ (tesis, pfagent.variance)
AFFINITY = dict(social=0.6, family=0.7, leisure=0.4, friends=0.6)  # tesis (PeasantFamilyProfile.yml)
MINIMAL_VITAL_COP = 12_000  # COP por día (tesis, pfagent.minimalVital)
LEISURE_P = 0.5  # probabilidad de que el ocio cueste (tesis, SMCS III-B)
LEISURE_MAX_COP = 30_000  # tope por actividad (tesis)
LEISURE_SHARE = 0.05  # fracción del dinero de la familia (tesis)
LEISURE_MONTH_COP = 60_000  # tope mensual por familia (tesis)
MONTH = 30  # días por mes (tesis)


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("poblacionTesis", False)


def variation(w, key, home):
    """1 + ξ con ξ ∼ U(−δ, δ), fijo por hogar y variable. 1 si la opción está apagada."""
    if not enabled(w):
        return 1.0
    return 1.0 + stream(w, "poblacion", key, home).uniform(-DELTA, DELTA)


def setup(w):
    for h in w["homes"]:
        if "affinity" not in h:
            h["affinity"] = {k: round(min(1.0, v * variation(w, "afinidad-" + k, h["id"])), 4)
                             for k, v in AFFINITY.items()}
        if "minimalVital" not in h:
            from .credito import um
            h["minimalVital"] = round(um(MINIMAL_VITAL_COP) * variation(w, "minimo", h["id"]), 4)


def affinity(w, home, key):
    if not home:
        return AFFINITY[key]
    h = w["homes"][home - 1]
    if "affinity" not in h:
        setup(w)
    return h["affinity"][key] if enabled(w) else AFFINITY[key]


def leisure_spend(w, a, concept="Ocio"):
    """Una actividad de ocio puede costar. Paga la persona; cobra la tienda. Devuelve UM pagadas."""
    if not enabled(w) or "shop" not in w:
        return 0.0
    from .credito import um
    r = stream(w, "ocio", a.get("uid", a["id"]), w["day"], w["minute"])
    if r.random() >= LEISURE_P:
        return 0.0
    h = w["homes"][a["home"] - 1]
    money = sum(x["cash"] for x in w["farmers"] if x["home"] == a["home"])
    month = w["day"] // MONTH
    spent = h.get("leisure", {}) if h.get("leisure", {}).get("month") == month else dict(month=month, um=0.0)
    room = max(0.0, um(LEISURE_MONTH_COP) - spent["um"])
    amount = min(r.uniform(0, min(um(LEISURE_MAX_COP), LEISURE_SHARE * money)), room, max(0.0, a["cash"]))
    if amount <= 1e-6:
        return 0.0
    a["cash"] -= amount
    w["shop"]["cash"] += amount
    spent["um"] += amount
    h["leisure"] = spent
    event(w, "ocio", f"{concept} · C{a['id']} gasta {amount:.2f} UM en la tienda", a["id"], a["home"], amount=amount)
    return amount
