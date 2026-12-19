"""Animales de granja: gallinas y vacas (bandera `sinMagia`, etapa 5).

Los huevos, la leche y el estiércol no aparecen por magia:
- Los animales comen de la despensa del hogar (maíz primero; las vacas, además, pastan en el
  potrero del hogar, que no se modela aparte). Si no hay comida, producen en proporción a lo que
  comieron.
- Los huevos y la leche entran a la despensa. El hogar los consume primero y vende el excedente
  a la tienda y a la quesera.
- El estiércol se vuelve compost del hogar, que sirve para abonar sus parcelas.
- La dotación inicial es una condición inicial declarada (decisión del modelador). Después, cada
  semana, los hogares con plata compran animales en una feria ganadera de fuera.

Valores marcados (D, por verificar): propuesta delegada, funcional mientras el modelador no los revise.
"""

from .evidence import event, stream
from . import externo

EPS = 1e-9
SPECIES = dict(
    # alimento de la despensa, producto, kg de producto, estiércol kg, precio en feria (UM)
    gallinas=dict(feed=0.10, product="eggs", output=0.7 * 0.055, manure=0.10, price=3.0),
    vacas=dict(feed=2.0, product="milk", output=4.0, manure=10.0, price=80.0),
)
FEED_ORDER = ("corn", "yam", "banana", "rice", "beans")
COMPOST_FROM_MANURE = 0.5  # kg de compost por kg de estiércol (D)
ENDOWMENT = dict(gallinas=(0.6, 6), vacas=(0.2, 1))  # fracción de hogares y animales (M: dotación)
BUY_DAY = 0  # día de la semana de la feria (w["day"] % 7)
HENS_MAX, HENS_LOT, HENS_CASH = 12, 4, 30.0  # compra de gallinas (D)
COWS_MAX, COWS_CASH = 2, 200.0  # compra de vacas (D)
FEED_DAYS = 7  # solo se compran animales si hay comida para alimentarlos una semana (D)


def enabled(w):
    return "lab" in w and w["lab"].get("flags", {}).get("sinMagia", False)


def endow(w):
    """Una sola vez: dotación inicial declarada."""
    if w.get("granja", {}).get("endowed"):
        return
    totals = {k: 0 for k in SPECIES}
    for h in w["homes"]:
        r = stream(w, "granja", h["id"])
        animals = h.setdefault("animals", {k: 0 for k in SPECIES})
        for k, (share, n) in ENDOWMENT.items():
            if r.random() < share:
                animals[k] += n
                totals[k] += n
    w["granja"] = dict(endowed=w["day"], bought={k: 0 for k in SPECIES}, produced={}, fed=1.0)
    event(w, "granja", f"Dotación inicial · {totals['gallinas']} gallinas y {totals['vacas']} vacas")


def feed(pantry, kg):
    got = 0.0
    for k in FEED_ORDER:
        take = min(kg - got, pantry.get(k, 0.0))
        if take > EPS:
            pantry[k] -= take
            got += take
    return got


def day(w):
    """Cada tarde, antes del mercado: comer, producir y abonar."""
    if not enabled(w):
        return
    endow(w)
    g = w["granja"]
    want = got = 0.0
    for h in w["homes"]:
        animals = h.get("animals")
        if not animals or not any(animals.values()):
            continue
        pantry = h["pantry"]
        for k, x in SPECIES.items():
            n = animals.get(k, 0)
            if not n:
                continue
            need = n * x["feed"]
            eaten = feed(pantry, need)
            want += need
            got += eaten
            share = eaten / need if need > EPS else 1.0
            out = n * x["output"] * share
            pantry[x["product"]] = pantry.get(x["product"], 0.0) + out
            g["produced"][x["product"]] = g["produced"].get(x["product"], 0.0) + out
            h["compost"] = h.get("compost", 0.0) + n * x["manure"] * share * COMPOST_FROM_MANURE
    g["fed"] = got / want if want > EPS else 1.0
    if w["day"] % 7 == BUY_DAY:
        fair(w)


def fair(w):
    """Feria ganadera semanal: los hogares con plata compran animales afuera."""
    from .trading import wallet, pay
    g = w["granja"]
    members = {}
    for a in w["farmers"]:
        members.setdefault(a["home"], []).append(a)
    for h in w["homes"]:
        family = members.get(h["id"], [])
        if not family:
            continue
        animals = h.setdefault("animals", {k: 0 for k in SPECIES})
        cash = wallet(family)
        pantry = h.get("pantry", {})
        feed_kg = sum(pantry.get(k, 0.0) for k in FEED_ORDER)
        herd = sum(animals.get(k, 0) * x["feed"] for k, x in SPECIES.items())

        def fed(extra):
            return feed_kg >= FEED_DAYS * (herd + extra)

        if animals["vacas"] < COWS_MAX and cash >= COWS_CASH and fed(SPECIES["vacas"]["feed"]):
            cost = SPECIES["vacas"]["price"]
            pay(family, cost)
            animals["vacas"] += 1
            g["bought"]["vacas"] += 1
            externo.salida(w, "feria ganadera", cost)
            event(w, "granja", f"H{h['id']} compró una vaca", home=h["id"], amount=cost)
            cash = wallet(family)
            herd += SPECIES["vacas"]["feed"]
        n = min(HENS_LOT, HENS_MAX - animals["gallinas"])
        if n > 0 and cash >= HENS_CASH and fed(n * SPECIES["gallinas"]["feed"]):
            cost = n * SPECIES["gallinas"]["price"]
            pay(family, cost)
            animals["gallinas"] += n
            g["bought"]["gallinas"] += n
            externo.salida(w, "feria ganadera", cost)
            event(w, "granja", f"H{h['id']} compró {n} gallinas", home=h["id"], amount=cost)


def own_extras(w, h, k, target):
    """El hogar consume primero sus propios huevos o leche. Devuelve lo cubierto."""
    if not enabled(w):
        return 0.0
    pantry = h.get("pantry", {})
    own = min(target, pantry.get(k, 0.0))
    if own > EPS:
        pantry[k] -= own
        return own
    return 0.0
