"""Fábricas rudimentarias de campesinos (bandera `sinMagia`, etapa 5).

Cada vereda tiene una de cada una. Su dueño es un campesino de esa vereda. Producen solo los días
en que el dueño puede trabajar (presente, sano, con energía), con insumos que alguien provee:

- bloquera: bloques de tierra con tierra del lote y trabajo. Vende materiales a la ferretería,
  que le compra antes que al proveedor de fuera.
- compostera: residuos de cosecha de su vereda. Vende bultos de compost a la ferretería.
- quesera: compra la leche que les sobra a los hogares, hace queso y lo vende fuera.
- molino: compra el maíz que les sobra a los hogares, lo muele y vende la harina a la tienda.
- trapiche: aceite de palma del palmar de su dueño (María la Baja es zona palmera). Vende el
  aceite a la tienda y lo que sobra, fuera.

La maquinaria rudimentaria y el palmar son una dotación inicial declarada (decisión del modelador).
El trabajo del dueño todavía no se descuenta de su agenda BESA (limitación conocida).

Valores marcados (D, por verificar): propuesta delegada, funcional mientras el modelador no los revise.
"""

from .evidence import event
from . import externo

EPS = 1e-9
KINDS = ("bloquera", "compostera", "quesera", "molino", "trapiche")
BLOCKS_PER_DAY = 40.0  # unidades de material por día de trabajo (D)
BLOCKS_MAX = 200.0  # deja de producir con esta existencia sin vender (D)
BLOCK_PRICE = 0.28  # UM por unidad, más barata que la importada (0,32) (D)
RESIDUE_SHARE = 0.10  # kg de residuo aprovechable por kg cosechado (D)
COMPOST_FROM_RESIDUE = 0.4  # kg de compost por kg de residuo (D)
COMPOST_PER_DAY = 400.0  # kg de residuo que procesa por día de trabajo (D)
COMPOST_BAG = 50.0  # kg por bulto
COMPOST_BAG_PRICE = 1.5  # UM por bulto (D)
MILK_PRICE = 1.0  # UM por kg de leche comprada a los hogares (D)
MILK_PER_DAY = 200.0  # kg de leche que procesa por día (D)
CHEESE_YIELD = 0.1  # kg de queso por kg de leche (D)
CHEESE_PRICE = 9.0  # UM por kg vendido fuera (D)
MILL_PER_DAY = 300.0  # kg de maíz por día (D)
MILL_LOSS = 0.02  # merma de molienda (D)
MILL_MARGIN = 1.08  # la tienda paga el precio del maíz más la molienda (D)
PALM_FRUIT_PER_DAY = 18000 / 365  # kg de fruto de 1 ha de palma por día (D)
OIL_YIELD = 0.15  # extracción rudimentaria (D)
OIL_PRICE = 2.9  # UM por kg vendido a la tienda o fuera (D)
OIL_DAYS = 7  # la tienda guarda hasta una semana de aceite (D)
HOUSEHOLD_RESERVE_DAYS = 3  # días de consumo que el hogar se guarda antes de vender (D)


def enabled(w):
    return "lab" in w and w["lab"].get("flags", {}).get("sinMagia", False)


def state(w):
    return w.setdefault("fabricas", dict(plants={}, residues=[0.0, 0.0], log={}))


def setup(w):
    """Una sola vez: una fábrica de cada tipo por vereda, con dueños distintos."""
    st = state(w)
    if st["plants"]:
        return
    taken = set()
    for side in (0, 1):
        pool = sorted(
            (a for a in w["farmers"] if a.get("community") == side and not a.get("absent")),
            key=lambda a: (-a.get("cash", 0), a["id"]),
        )
        for kind in KINDS:
            owner = next((a for a in pool if a["id"] not in taken), None)
            if owner is None:
                continue
            taken.add(owner["id"])
            st["plants"][f"{kind}-{side}"] = dict(kind=kind, side=side, owner=owner["id"], stock=0.0,
                                                  made=0.0, sold=0.0, income=0.0, days=0)
            event(w, "fábrica", f"C{owner['id']} tiene una {kind} en la vereda {side + 1}",
                  owner["id"], owner["home"])


def able(w, a):
    if a is None or a.get("absent"):
        return False
    if w["lab"].get("people", {}).get(str(a["id"]), {}).get("ill", 0) > w["day"]:
        return False
    return a.get("energy", 90) >= 20


def residues(w, z, kg):
    if enabled(w) and z.get("community") in (0, 1):
        state(w)["residues"][z["community"]] += kg * RESIDUE_SHARE


def surplus(w, h, k):
    """Lo que el hogar tiene de `k` por encima de su reserva de consumo."""
    need = (h.get("food") or {}).get("need", 0.0)
    share = 0.05 if k == "milk" else 1.0
    return max(0.0, h["pantry"].get(k, 0.0) - HOUSEHOLD_RESERVE_DAYS * need * share)


def buy_from_homes(w, side, k, qty, price, buyer):
    """La fábrica compra a los hogares de su vereda. Devuelve los kg comprados."""
    got = 0.0
    people = {}
    for a in w["farmers"]:
        people.setdefault(a["home"], []).append(a)
    for h in w["homes"]:
        if got >= qty - EPS or buyer["cash"] < price * 0.01:
            break
        if h.get("side") != side or h["id"] == buyer["home"]:
            continue
        family = people.get(h["id"], [])
        if not family:
            continue
        take = min(qty - got, surplus(w, h, k), buyer["cash"] / price)
        if take <= EPS:
            continue
        h["pantry"][k] -= take
        buyer["cash"] -= take * price
        for a in family:
            a["cash"] += take * price / len(family)
            a["earnings"] = a.get("earnings", 0) + take * price / len(family)
        got += take
    return got


def day(w):
    """Antes del mercado: cada fábrica trabaja si su dueño puede."""
    if not enabled(w):
        return
    setup(w)
    st = state(w)
    people = {a["id"]: a for a in w["farmers"]}
    shop = w.get("shop")
    for key, p in st["plants"].items():
        a = people.get(p["owner"])
        if not able(w, a):
            continue
        p["days"] += 1
        kind, side = p["kind"], p["side"]
        if kind == "bloquera":
            if p["stock"] >= BLOCKS_MAX:
                p["days"] -= 1
                continue
            p["stock"] += BLOCKS_PER_DAY
            p["made"] += BLOCKS_PER_DAY
        elif kind == "compostera":
            kg = min(st["residues"][side], COMPOST_PER_DAY)
            st["residues"][side] -= kg
            made = kg * COMPOST_FROM_RESIDUE / COMPOST_BAG
            p["stock"] += made
            p["made"] += made
        elif kind == "quesera":
            milk = buy_from_homes(w, side, "milk", MILK_PER_DAY, MILK_PRICE, a)
            pantry = w["homes"][a["home"] - 1]["pantry"]
            own = min(pantry.get("milk", 0.0), MILK_PER_DAY - milk)
            pantry["milk"] = pantry.get("milk", 0.0) - own
            cheese = (milk + own) * CHEESE_YIELD
            p["made"] += cheese
            if cheese > EPS:
                value = cheese * CHEESE_PRICE
                a["cash"] += value
                p["sold"] += cheese
                p["income"] += value
                externo.entrada(w, "venta de queso", value)
        elif kind == "molino" and shop:
            from .circulacion import spendable
            # Compra al precio del productor; la tienda le paga ese precio más la molienda.
            price = w["society"]["market"]["prices"].get("corn", 2.0)
            room = max(0.0, 200 - shop["stock"].get("corn", 0.0))
            can_sell = spendable(w, shop["cash"]) / (price * MILL_MARGIN)
            want = min(MILL_PER_DAY, room / (1 - MILL_LOSS), can_sell / (1 - MILL_LOSS))
            corn = buy_from_homes(w, side, "corn", want, price, a) if want > EPS else 0.0
            flour = corn * (1 - MILL_LOSS)
            if flour > EPS:
                value = flour * price * MILL_MARGIN
                shop["stock"]["corn"] = shop["stock"].get("corn", 0.0) + flour
                shop["cash"] -= value
                a["cash"] += value
                p["made"] += flour
                p["sold"] += flour
                p["income"] += value
        elif kind == "trapiche":
            oil = PALM_FRUIT_PER_DAY * OIL_YIELD
            p["made"] += oil
            p["stock"] += oil
            if shop:
                from .circulacion import spendable
                need = sum((h.get("food") or {}).get("need", 0.0) for h in w["homes"]) * 0.01
                room = max(0.0, OIL_DAYS * need - shop["stock"].get("oil", 0.0))
                qty = min(p["stock"], room, spendable(w, shop["cash"]) / OIL_PRICE)
                if qty > EPS:
                    shop["stock"]["oil"] = shop["stock"].get("oil", 0.0) + qty
                    shop["cash"] -= qty * OIL_PRICE
                    a["cash"] += qty * OIL_PRICE
                    p["stock"] -= qty
                    p["sold"] += qty
                    p["income"] += qty * OIL_PRICE
            if p["stock"] > 3 * oil:
                extra = p["stock"] - 3 * oil
                p["stock"] -= extra
                a["cash"] += extra * OIL_PRICE
                p["sold"] += extra
                p["income"] += extra * OIL_PRICE
                externo.entrada(w, "venta de aceite", extra * OIL_PRICE)


def supply(w, item, qty):
    """La ferretería compra primero a las fábricas locales. Devuelve (cantidad, costo)."""
    if not enabled(w):
        return 0.0, 0.0
    kind, price = {"materiales": ("bloquera", BLOCK_PRICE), "compost": ("compostera", COMPOST_BAG_PRICE)}.get(item, (None, 0))
    if kind is None:
        return 0.0, 0.0
    people = {a["id"]: a for a in w["farmers"]}
    got = cost = 0.0
    for p in state(w)["plants"].values():
        if p["kind"] != kind or got >= qty - EPS:
            continue
        take = min(qty - got, p["stock"])
        if item == "compost":
            take = float(int(take))
        if take <= EPS:
            continue
        p["stock"] -= take
        p["sold"] += take
        p["income"] += take * price
        people[p["owner"]]["cash"] += take * price
        got += take
        cost += take * price
    return got, cost
