"""Crédito formal con cuotas (opción `creditoFormal`).

Fuente: WellProdSim (BankOffice, LoanTable, LookForLoanGoal/Task, PayDebtsGoal):
- una familia con 300.000 COP o menos y sin préstamo pide uno formal de 2.000.000 COP;
- el banco lo aprueba si tiene capital y la familia no tiene otro préstamo;
- se paga en 12 cuotas mensuales iguales, sin interés (LoanTable.MoneyToPay = monto/12).

Escala (D): en Matuya el jornal es 4 UM (land.WAGE); con un jornal rural de unos
50.000 COP, 1 UM ≈ 12.500 COP. El banco queda en la cabecera, fuera del pueblo: su
dinero entra y sale como externo (sin magia). Con la opción `selva`, el trámite exige
que un adulto viaje un día por la carretera.
"""

from .evidence import event
from .trading import wallet, pay
from . import externo

COP = 12_500  # pesos por UM; jornal rural de unos 50.000 COP entre 4 UM de land.WAGE (D)
ASK_COP = 300_000  # pide préstamo con esta caja o menos (tesis: pfagent.lookforloan)
LOAN_COP = 2_000_000  # monto del préstamo (tesis: LookForLoanTask)
CAPITAL_COP = 1_000_000_000  # capital inicial del banco; solo cuenta al abrirlo (tesis: bank.money.initial)
TERMS = 12  # cuotas mensuales sin interés (tesis: LoanTable)
MONTH = 30  # días entre cuotas (tesis: cuota mensual)


def um(cop):
    return cop / COP


def ask_below():
    return um(ASK_COP)


def amount():
    return um(LOAN_COP)


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("creditoFormal", False)


def bank(w):
    return w.setdefault("credito", dict(capital=um(CAPITAL_COP), loans={}, granted=0, denied=0, late=0, closed=0))


def ask(w, h, people):
    b = bank(w)
    key = str(h["id"])
    members = [people[i] for i in h["members"] if i in people]
    if not members or key in b["loans"] or wallet(members) > ask_below():
        return False
    loan = amount()
    if b["capital"] <= loan:
        b["denied"] += 1
        event(w, "crédito", "Banco sin capital: préstamo negado", home=h["id"])
        return False
    adults = [a for a in members if a.get("age", 30) >= 18 and not a.get("absent")]
    if not adults:
        return False
    a = max(adults, key=lambda x: x["cash"])
    b["capital"] -= loan
    b["granted"] += 1
    b["loans"][key] = dict(amount=loan, paid=0, next=w["day"] + MONTH, since=w["day"], late=0)
    a["cash"] += loan
    externo.entrada(w, "crédito formal", loan)
    event(w, "crédito", f"Préstamo formal de {loan:.0f} UM a {TERMS} cuotas", a["id"], h["id"], amount=loan)
    from . import selva
    if selva.enabled(w):
        selva.leave(w, a, 1, "Trámite de crédito en el banco de la cabecera")
    return True


def collect(w, h, people):
    b = bank(w)
    key = str(h["id"])
    loan = b["loans"].get(key)
    if not loan or w["day"] < loan["next"]:
        return
    members = [people[i] for i in h["members"] if i in people]
    due = loan["amount"] / TERMS
    if wallet(members) >= due:
        pay(members, due)
        b["capital"] += due
        externo.salida(w, "cuota de crédito", due)
        loan["paid"] += 1
        loan["next"] += MONTH
        if loan["paid"] >= TERMS:
            del b["loans"][key]
            b["closed"] += 1
            event(w, "crédito", "Préstamo formal pagado", home=h["id"])
    else:
        loan["late"] += 1
        b["late"] += 1
        loan["next"] = w["day"] + 1  # vuelve a intentar al día siguiente
        if loan["late"] in (1, 30):
            event(w, "crédito", f"Cuota en mora ({due:.1f} UM)", home=h["id"], amount=due)


def day(w):
    """Una vez al día: pagar cuotas y, si hace falta, pedir."""
    if not enabled(w):
        return
    people = {a["id"]: a for a in w["farmers"]}
    for h in w["homes"]:
        if not h.get("members"):
            continue
        collect(w, h, people)
        ask(w, h, people)
