"""Mercado de suelo y mejoras. Todos los precios son supuestos en UM."""

from . import land
from .society import record

PRICE = 32
FENCE = 8
RESERVE = 20


def setup(w):
    book = w["land"]
    book.update(price=PRICE, fencePrice=FENCE, reserve=RESERVE)
    for key in ("issued", "sales", "construction", "revision"):
        book.setdefault(key, 0)
    book.setdefault("investors", [])
    book.setdefault("journal", [])
    for z in w["plots"]:
        z.setdefault("fenced", False)
        z.setdefault("listed", False)


def transact(w, c, automatic=False):
    book = w["land"]
    if type(c.get("revision")) is not int or c["revision"] != book["revision"]:
        raise ValueError("El registro cambió. Revisa los saldos y vuelve a intentar.")
    op = c["op"]
    people = {f["id"]: f for f in w["farmers"]}
    actor = c.get("id")
    if type(actor) is not int or actor not in people:
        raise ValueError("Campesino inválido")
    a = people[actor]
    if op == "fund":
        amount = c.get("amount")
        if type(amount) is not int or amount not in (10, 50, 100):
            raise ValueError("Importe inválido")
        a["cash"] += amount
        book["issued"] += amount
        text = f"Emisión experimental · +{amount} UM a C{actor}"
    elif op == "invest":
        enabled = c.get("value")
        if type(enabled) is not bool:
            raise ValueError("Preferencia inválida")
        ids = set(book["investors"])
        (ids.add if enabled else ids.discard)(actor)
        book["investors"] = sorted(ids)
        text = f"C{actor} · inversión automática " + (
            "activa" if enabled else "inactiva"
        )
    else:
        i = c.get("plot")
        if type(i) is not int or not 0 <= i < len(w["plots"]):
            raise ValueError("Parcela inválida")
        z = w["plots"][i]
        seller = z["owner"]
        if z.get("tenant"):
            raise ValueError("Arriendo vigente")
        price = PRICE + FENCE * int(z["fenced"])
        group = w["society"]["groups"][z["community"]]
        if op == "list" and seller == actor:
            z["listed"] = not z["listed"]
            text = f"C{actor} · P{i + 1} " + (
                "en venta" if z["listed"] else "retirada de venta"
            )
        elif op == "fence" and seller == actor and not z["fenced"]:
            if a["cash"] < FENCE:
                raise ValueError("Saldo insuficiente para cercar")
            a["cash"] -= FENCE
            group["cash"] += FENCE
            book["construction"] += FENCE
            z.update(fenced=True, listed=False)
            text = f"C{actor} cercó P{i + 1} · {FENCE} UM a {group['name']}"
        elif op == "buy" and seller != actor and (not seller or z["listed"]):
            if a["cash"] < price:
                raise ValueError("Saldo insuficiente para comprar")
            if (
                not seller
                and sum(
                    not p["owner"] and p.get("district") == z.get("district")
                    for p in w["plots"]
                )
                <= 1
            ):
                raise ValueError("Se reserva la última parcela comunal de la zona")
            a["cash"] -= price
            (people[seller] if seller else group)["cash"] += price
            book["sales"] += price
            land.transfer(w, dict(plot=i, value=actor))
            z["listed"] = False
            payee = f"C{seller}" if seller else group["name"]
            text = f"C{actor} compró P{i + 1} · {price} UM a {payee}"
        else:
            raise ValueError("Revisa la titularidad, la cerca y la oferta")
    book["revision"] += 1
    text = ("BESA · " if automatic else "") + text
    book["journal"] = [
        dict(day=w["day"], minute=w["minute"], text=text),
        *book["journal"][:29],
    ]
    record(w, text)


def settle(w, history=None):
    book = w["land"]
    for f in w["farmers"]:
        i = f.pop("proposal", -1)
        if i < 0 or f["id"] not in book["investors"]:
            continue
        z = w["plots"][i]
        own = z["owner"] == f["id"]
        if z["owner"] and not own:
            continue
        cost = FENCE if own else PRICE + FENCE * int(z["fenced"])
        if f["cash"] < RESERVE + cost:
            continue
        try:
            command = dict(
                op="fence" if own else "buy",
                id=f["id"],
                plot=i,
                revision=book["revision"],
            )
            transact(w, command, True)
            if history:
                history.save(w, "inversion_besa", command)
        except ValueError:
            # Otra compra pudo agotar las tierras disponibles durante este turno.
            continue
