"""Cuenta externa y pagos con pagador (bandera `sinMagia`, etapa 2).

Nada de dinero aparece por magia:
- Lo que entra de fuera del pueblo (remesas, cosecha vendida a compradores de fuera, hospedaje
  de visitantes, reventa de los compradores) queda anotado en la cuenta externa con su concepto.
  Es la frontera del modelo: alguien de fuera paga, y lo sabemos.
- Lo que se paga dentro del pueblo sale de la caja de alguien. Si esa caja no alcanza, la persona
  cobra lo que haya y el resto queda como sueldo impago, sin tapar el faltante.

Valores marcados (D): propuesta delegada, funcional mientras el modelador no la revise.
"""

from .evidence import event

EPS = 1e-9
KEEP_DAYS = 400  # días de serie diaria (D)


def enabled(w):
    return "lab" in w and w["lab"].get("flags", {}).get("sinMagia", False)


def state(w):
    return w.setdefault("externo", dict(entradas={}, salidas={}, dias=[]))


def _book(w, side, concept, amount):
    if not enabled(w) or amount <= EPS:
        return
    x = state(w)
    x[side][concept] = x[side].get(concept, 0.0) + amount
    if not x["dias"] or x["dias"][-1]["day"] != w["day"]:
        x["dias"] = [*x["dias"][-(KEEP_DAYS - 1):], dict(day=w["day"], entradas={}, salidas={})]
    row = x["dias"][-1][side]
    row[concept] = row.get(concept, 0.0) + amount


def entrada(w, concept, amount):
    """Dinero que entra al pueblo desde fuera, con su concepto."""
    _book(w, "entradas", concept, amount)


def salida(w, concept, amount):
    """Dinero que sale del pueblo hacia fuera, con su concepto."""
    _book(w, "salidas", concept, amount)


def pagar(w, payer, key, amount, a, concept, home=0):
    """Pago de `payer[key]` a la persona `a`. Devuelve lo pagado; el resto queda impago."""
    paid = min(amount, max(0.0, payer[key]))
    payer[key] -= paid
    a["cash"] += paid
    a["earnings"] = a.get("earnings", 0) + paid
    if amount - paid > EPS:
        event(w, "faltante", f"{concept} · sueldo impago {amount - paid:.2f} UM",
              a.get("id", 0), home, amount=amount - paid)
    return paid


def summary(w, days=30):
    rows = w.get("externo", {}).get("dias", [])[-days:]
    total = lambda side: {
        k: round(sum(r[side].get(k, 0.0) for r in rows), 2)
        for k in sorted({k for r in rows for k in r[side]})
    }
    entradas, salidas = total("entradas"), total("salidas")
    return dict(days=len(rows), entradas=entradas, salidas=salidas,
                saldo=round(sum(entradas.values()) - sum(salidas.values()), 2))
