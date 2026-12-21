"""Adjudicación de tierras por la autoridad (opción `adjudicacion`).

Fuente: WellProdSim, CivicAuthority (CivicAuthorityState.assignLandToFamily) y
ObtainALandGoal: la familia sin finca la pide; la autoridad le asigna al azar una
finca cuyas parcelas no tienen dueño; si no queda ninguna, no hay asignación.

En Matuya (D, decisiones del modelador pendientes):
- se adjudican los baldíos que la autoridad recuperó (baldios.py) y la tierra sin
  titular, que no es comunal (M); queda comunal una reserva de COMUNES_MIN de las
  parcelas (M), que se completó una vez con parcelas de quienes tenían más de una;
- una parcela por hogar sin tierra, a nombre del adulto mayor presente;
- el trámite se hace en la cabecera (Agencia Nacional de Tierras): con `selva`, un
  adulto viaja un día por la carretera; la respuesta tarda WAIT días.
"""

import math

from .evidence import event, stream

WAIT = 90  # días de trámite (D)
COMUNALES = True  # la tierra sin titular no es comunal: se adjudica (M, 21 de diciembre de 2026)
COMUNES_MIN = 0.10  # fracción de las parcelas que queda comunal y no se adjudica (M, 21 de diciembre de 2026)
ASK_DAY = 2  # los hogares deciden pedir los martes (D)


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("adjudicacion", False)


def book(w):
    return w.setdefault("adjudicacion", dict(pending={}, granted=0, denied=0))


def floor(w):
    return math.ceil(COMUNES_MIN * len(w["plots"]))


def commons(w):
    return [i for i, z in enumerate(w["plots"])
            if not z.get("owner") and not z.get("frontier") and not z.get("estado")]


def free_plots(w):
    """Tierra que la autoridad puede adjudicar: los baldíos que recuperó (opción `baldios`)
    y, con COMUNALES, la tierra sin titular por encima de la reserva comunal (COMUNES_MIN)."""
    state = [i for i, z in enumerate(w["plots"]) if z.get("estado") and not z.get("owner") and not z.get("tenant")]
    if not COMUNALES:
        return state
    spare = len(commons(w)) - floor(w)
    if spare <= 0:
        return state
    return state + [i for i in commons(w) if not w["plots"][i].get("tenant")]


def reserve(w):
    """Una sola vez: si la tierra comunal quedó por debajo de COMUNES_MIN, se completa con
    parcelas de quienes tienen más de una (primero las que no tienen cultivo); nadie queda
    sin tierra. Queda anotado de quién era cada parcela."""
    b = book(w)
    if "reserved" in b:
        return
    b["reserved"] = []
    missing = floor(w) - len(commons(w))
    if missing <= 0:
        return
    from . import land
    held = {}
    for i, z in enumerate(w["plots"]):
        if z.get("owner"):
            held.setdefault(z["owner"], []).append(i)
    pool = [i for i, z in enumerate(w["plots"])
            if z.get("owner") and len(held[z["owner"]]) > 1 and not z.get("tenant") and not z.get("frontier")]
    pool.sort(key=lambda i: (w["plots"][i].get("crop") != "empty", -len(held[w["plots"][i]["owner"]]), i))
    for i in pool:
        if missing <= 0:
            break
        owner = w["plots"][i]["owner"]
        if len(held[owner]) <= 1:
            continue
        held[owner].remove(i)
        land.transfer(w, dict(plot=i, value=0))
        b["reserved"].append(dict(plot=i, owner=owner, day=w["day"]))
        missing -= 1
        event(w, "tierra", f"P{i + 1} pasa a la reserva comunal", owner, plot=i)
    w["townRevision"] = w.get("townRevision", 0) + 1


def landless(w, h):
    from . import granja
    return bool(h.get("members")) and not granja.held(w, h)


def applicant(w, h):
    adults = [a for a in w["farmers"] if a["home"] == h["id"] and a.get("age", 30) >= 18 and not a.get("absent")]
    return max(adults, key=lambda a: a.get("age", 30)) if adults else None


def day(w):
    """Una vez al día, a las 9:00."""
    if not enabled(w):
        return
    b = book(w)
    reserve(w)
    # Respuestas que vencen hoy.
    for key, due in list(b["pending"].items()):
        if w["day"] < due:
            continue
        del b["pending"][key]
        h = next((h for h in w["homes"] if str(h["id"]) == key), None)
        if h is None or not landless(w, h):
            continue
        a = applicant(w, h)
        free = free_plots(w)
        if a is None or not free:
            b["denied"] += 1
            event(w, "tierra", "Adjudicación negada: no hay baldíos", home=h["id"])
            continue
        i = free[stream(w, "adjudica", w["day"], key).randrange(len(free))]
        from . import land
        land.transfer(w, dict(plot=i, value=a["id"]))
        w["plots"][i].pop("estado", None)
        b["granted"] += 1
        w["townRevision"] = w.get("townRevision", 0) + 1
        event(w, "tierra", f"La autoridad adjudica P{i + 1} a C{a['id']}", a["id"], h["id"], i)
    if w["day"] % 7 != ASK_DAY:
        return
    for h in w["homes"]:
        key = str(h["id"])
        if key in b["pending"] or not landless(w, h):
            continue
        a = applicant(w, h)
        if a is None:
            continue
        b["pending"][key] = w["day"] + WAIT
        event(w, "tierra", "Solicitud de adjudicación de tierra", a["id"], h["id"])
        from . import selva
        if selva.enabled(w):
            selva.leave(w, a, 1, "Trámite de tierras en la cabecera")
