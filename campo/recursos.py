"""Herramientas y agua de riego como recursos que se compran (opción `recursos`).

Fuentes (tesis = WellProdSim):
- Herramientas: la preparación del terreno y la siembra las exigen (tesis, tabla 2: «Preparación
  del terreno: herramientas»; PlantCropGoal exige tools ≥ toolsNeeded). Cada familia empieza con
  10 (PeasantFamilyProfile.yml, tools: 10) y las compra en el mercado (ObtainToolsGoal, precio
  market.tools.price = 50.000 COP, el de ferreteria.ITEMS["herramientas"]).
- Agua: cada riego gasta 30 unidades por hectárea (IrrigateCropsTask, cropSizeHA × 30) y la
  unidad cuesta 3 COP (wpsConfig market.water.price). En el experimento 5 de la tesis el agua
  tiene tres niveles (base, ilimitada, comprada) y fue el segundo factor de la cosecha.

Adaptaciones de Matuya (D):
- El agua sigue saliendo del reservorio de la vereda con sus turnos (rural.py); ahora además el
  hogar paga cada turno con agua comprada. El hogar empieza sin agua comprada: nivel «comprada»
  del experimento 5. Lo cobrado va a la partida de obras del gobierno local si está la opción
  `gobierno`, y si no, al fondo del reservorio de la vereda (sin magia: queda guardado ahí).
- Cada persona que prepara terreno usa una herramienta; con menos herramientas que personas,
  las que sobran no avanzan. Una herramienta se gasta tras TOOL_LIFE_MIN minutos de trabajo.
"""

from .evidence import event

TOOLS_START = 10  # herramientas por familia al empezar (tesis, PeasantFamilyProfile.yml)
TOOL_LIFE_MIN = 120 * 480  # minutos de trabajo que dura una herramienta: 120 jornadas de 8 h (D)
WATER_PER_HA = 30  # unidades de agua por riego y hectárea (tesis, IrrigateCropsTask)
WATER_PRICE_COP = 3  # COP por unidad (tesis, market.water.price)
WATER_START = 0  # unidades al empezar: nivel «comprada» del experimento 5 (D)
WATER_BUY = 300  # unidades por compra: diez riegos de una hectárea (D)


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("recursos", False)


def setup(w):
    from . import poblacion
    if w.get("recursos", {}).get("homes") == len(w["homes"]):
        return
    w["recursos"] = dict(homes=len(w["homes"]))
    for h in w["homes"]:
        if "tools" not in h:
            h["tools"] = round(TOOLS_START * poblacion.variation(w, "herramientas", h["id"]))
            h["toolWear"] = 0.0
        h.setdefault("water", WATER_START)


def home_of(w, z):
    from .emociones import holder_home
    return holder_home(w, z)


# ---------------------------------------------------------------- herramientas

def crew(w, z, workers):
    """Quienes pueden avanzar: tantos como herramientas tenga el hogar titular."""
    if not enabled(w):
        return workers
    setup(w)
    home = home_of(w, z)
    if not home:
        return workers  # parcela comunal: cada quien trae la suya (D)
    h = w["homes"][home - 1]
    return workers[: max(0, int(h["tools"]))]


def wear(w, z, minutes):
    if not enabled(w):
        return
    home = home_of(w, z)
    if not home:
        return
    h = w["homes"][home - 1]
    h["toolWear"] = h.get("toolWear", 0.0) + minutes
    while h["toolWear"] >= TOOL_LIFE_MIN and h["tools"] > 0:
        h["toolWear"] -= TOOL_LIFE_MIN
        h["tools"] -= 1
        event(w, "herramienta", f"H{home} gastó una herramienta · le quedan {h['tools']}", home=home)


def needs_tools(w, h):
    """El hogar sabe que le faltan herramientas: tiene terreno por preparar y menos que adultos."""
    if not enabled(w):
        return False
    setup(w)
    adults = sum(1 for a in w["farmers"] if a["home"] == h["id"])
    pending = any(z.get("prep", 0) > 0 and home_of(w, z) == h["id"] for z in w["plots"])
    return h["tools"] < 1 or (pending and h["tools"] < adults)


def buy_tool(w, a):
    from . import ferreteria
    h = w["homes"][a["home"] - 1]
    payers = [x for x in w["farmers"] if x["home"] == a["home"]]
    got = ferreteria.buy(w, "herramientas", 1, payers, "Herramienta agrícola", a["home"])
    h["tools"] = h.get("tools", 0) + int(got)
    return got


# ---------------------------------------------------------------- agua

def water_cost_um(units):
    from .credito import um
    return um(units * WATER_PRICE_COP)


def can_irrigate(w, z):
    """Un turno de riego solo se usa si el hogar titular tiene agua comprada para él."""
    if not enabled(w):
        return True
    home = home_of(w, z)
    if not home:
        return True  # parcela comunal: riega la vereda con su turno
    setup(w)
    return w["homes"][home - 1]["water"] >= WATER_PER_HA


def irrigated(w, z):
    if not enabled(w):
        return
    home = home_of(w, z)
    if home:
        h = w["homes"][home - 1]
        h["water"] = max(0, h["water"] - WATER_PER_HA)


def needs_water(w, h):
    """El hogar ve que sus parcelas están secas y no tiene agua comprada para regarlas."""
    if not enabled(w):
        return False
    setup(w)
    dry = sum(1 for z in w["plots"] if z.get("dry") and z["crop"] != "empty" and home_of(w, z) == h["id"])
    return dry > 0 and h["water"] < WATER_PER_HA * dry


def buy_water(w, a):
    from .trading import wallet, pay
    from . import gobierno
    h = w["homes"][a["home"] - 1]
    family = [x for x in w["farmers"] if x["home"] == a["home"]]
    units = WATER_BUY
    cost = water_cost_um(units)
    if wallet(family) < cost:
        units = int(wallet(family) / water_cost_um(1))
        cost = water_cost_um(units)
    if units <= 0:
        event(w, "faltante", f"H{a['home']} sin dinero para agua de riego", a["id"], a["home"], amount=water_cost_um(WATER_BUY))
        return 0
    pay(family, cost)
    h["water"] = h.get("water", 0) + units
    if gobierno.enabled(w):
        gobierno.state(w)["items"]["obras"] += cost
    else:
        r = w.setdefault("rural", {})
        r["fund"] = r.get("fund", 0.0) + cost
    event(w, "agua", f"H{a['home']} compró {units} unidades de agua de riego", a["id"], a["home"], amount=cost)
    return units
