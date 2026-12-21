"""Semillas e insumos (bandera `sinMagia`, etapa 3).

Nada se siembra con semilla que no existe:
- Al cosechar se aparta la semilla para la siguiente siembra.
- Si la cosecha no alcanza, la semilla se busca, en este orden, en la despensa del hogar del
  titular, en las existencias de la vereda y en la tienda, que la vende por la caja del titular.
- Si no hay en ninguna parte, la parcela queda sin sembrar, se anota el faltante y se vuelve a
  buscar cada mañana.

El control de plagas gasta un insumo: lo paga el titular a la tienda, y la tienda lo compra a un
proveedor de fuera (cuenta externa). Sin dinero para el insumo, la plaga sigue.

Valores marcados (D): propuesta delegada, funcional mientras el modelador no la revise.
"""

from .evidence import event
from . import externo, ferreteria, choques

EPS = 1e-9
# Semilla por parcela como fracción del rendimiento de referencia de crops.json (D, por verificar):
# maíz 20 kg/ha sobre 4,5 t; fríjol 60 kg/ha sobre 1,5 t; arroz 100 kg/ha sobre 5 t;
# ñame 1,5 t de semilla-tubérculo sobre 12 t. El plátano se resiembra con colinos de la misma
# mata, sin semilla aparte.
SEED_RATE = dict(corn=20 / 4500, beans=60 / 1500, rice=100 / 5000, yam=1500 / 12000, banana=0.0)
INPUT_PRICE = 0.5  # UM por control fitosanitario, precio de venta de la tienda (D)
INPUT_COST = 0.4  # UM que la tienda paga al proveedor de fuera (D)


def enabled(w):
    return "lab" in w and w["lab"].get("flags", {}).get("sinMagia", False)


def need(z):
    from .agro import PROFILES
    p = PROFILES.get(z["crop"])
    return p["yieldKg"] * SEED_RATE.get(z["crop"], 0.0) if p else 0.0


def holder(w, z):
    uid = z.get("tenant") or z.get("owner")
    return next((a for a in w["farmers"] if a["id"] == uid), None) if uid else None


def obtain(w, z, kg, shop=None):
    """Busca `kg` de semilla del cultivo de la parcela. Devuelve lo conseguido.

    Con la opción `metasTesis` la compra en la tienda es una decisión (ObtainSeedsGoal):
    sin `shop=True` solo se usa la despensa y el fondo de la comunidad."""
    if shop is None:
        shop = not w.get("lab", {}).get("flags", {}).get("metasTesis", False)
    crop = z["crop"]
    got = 0.0
    a = holder(w, z)
    if a is not None:
        pantry = w["homes"][a["home"] - 1].get("pantry", {})
        take = min(kg - got, pantry.get(crop, 0.0))
        if take > EPS:
            pantry[crop] -= take
            got += take
    groups = w.get("society", {}).get("groups", [])
    if got < kg - EPS and z.get("community") is not None and z["community"] < len(groups):
        stock = groups[z["community"]]["stock"]
        take = min(kg - got, stock.get(crop, 0.0))
        if take > EPS:
            stock[crop] -= take
            got += take
    s = w.get("shop")
    if shop and got < kg - EPS and s and a is not None:
        price = s.get("prices", {}).get(crop, 0.0) * choques.factor(w, "seeds")
        take = min(kg - got, s["stock"].get(crop, 0.0), a["cash"] / price if price > 0 else 0.0)
        if take > EPS:
            s["stock"][crop] -= take
            s["cash"] += take * price
            a["cash"] -= take * price
            got += take
    return got


def after_harvest(w, z, kg, agro):
    """Llamar después de `agro.harvest`. Aparta la semilla y devuelve los kg que quedan."""
    if not enabled(w):
        return kg
    want = need(z)
    if want <= EPS:
        return kg
    kept = min(kg, want)
    kg -= kept
    lacking = want - kept
    if lacking > EPS:
        lacking -= obtain(w, z, lacking)
    if lacking > EPS:
        z["seedKg"] = want - lacking
        fallow(w, z, lacking, agro)
    else:
        ferreteria.fertilize(w, z, holder(w, z))
    return kg


def fallow(w, z, lacking, agro):
    z["waitingSeed"] = round(lacking, 4)
    z.update(cycle=0, age=0, biomass=0.0)
    agro.stage(z)
    a = holder(w, z)
    event(w, "faltante", f"P{w['plots'].index(z) + 1} sin semilla de {z['crop']} · {lacking:.1f} kg",
          a["id"] if a else 0, a["home"] if a else 0, w["plots"].index(z), amount=lacking)


def morning(w, agro):
    """Cada mañana, las parcelas sin semilla vuelven a buscarla."""
    if not enabled(w):
        return
    for z in w["plots"]:
        lacking = z.get("waitingSeed")
        if not lacking:
            continue
        lacking -= obtain(w, z, lacking)
        if lacking > EPS:
            z["waitingSeed"] = round(lacking, 4)
            continue
        z.pop("waitingSeed", None)
        z.pop("seedKg", None)
        ferreteria.fertilize(w, z, holder(w, z))
        agro.plant(z)
        event(w, "siembra", f"P{w['plots'].index(z) + 1} sembrada con semilla conseguida",
              plot=w["plots"].index(z))


def control(w, z, a):
    """Control de una plaga. Devuelve True si hubo insumo para hacerlo."""
    if not enabled(w):
        return True
    payer = holder(w, z) or a
    if w["lab"]["flags"].get("metasTesis"):
        # Tesis: el insumo se compra antes (ObtainPesticidesGoal) y se guarda en la casa.
        h = w["homes"][payer["home"] - 1]
        if h.get("inputs", 0) >= 1:
            h["inputs"] -= 1
            return True
        h["needInput"] = True
        event(w, "faltante", f"P{w['plots'].index(z) + 1} sin insumo guardado para la plaga",
              payer["id"], payer["home"], w["plots"].index(z), amount=INPUT_PRICE)
        return False
    s = w.get("shop")
    if s is None or payer["cash"] < INPUT_PRICE:
        event(w, "faltante", f"P{w['plots'].index(z) + 1} sin insumo para la plaga",
              payer["id"], payer["home"], w["plots"].index(z), amount=INPUT_PRICE)
        return False
    payer["cash"] -= INPUT_PRICE
    s["cash"] += INPUT_PRICE - INPUT_COST
    externo.salida(w, "insumos fitosanitarios", INPUT_COST)
    return True
