"""Adjudicación de tierras por la autoridad (opción `adjudicacion`).

Fuente: WellProdSim, CivicAuthority (CivicAuthorityState.assignLandToFamily) y
ObtainALandGoal: la familia sin finca la pide; la autoridad le asigna al azar una
finca cuyas parcelas no tienen dueño; si no queda ninguna, no hay asignación.

En Matuya (D, decisiones del modelador pendientes):
- se adjudican los baldíos que la autoridad recuperó (baldios.py); la tierra comunal
  sin titular solo entra si COMUNALES (hasta el día 1069 entraba siempre: así se
  adjudicaron 92 parcelas comunales en producción);
- una parcela por hogar sin tierra, a nombre del adulto mayor presente;
- el trámite se hace en la cabecera (Agencia Nacional de Tierras): con `selva`, un
  adulto viaja un día por la carretera; la respuesta tarda WAIT días.
"""

from .evidence import event, stream

WAIT = 90  # días de trámite (D)
COMUNALES = False  # si la tierra comunal sin titular cuenta como baldío adjudicable (pendiente del modelador)
ASK_DAY = 2  # los hogares deciden pedir los martes (D)


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("adjudicacion", False)


def book(w):
    return w.setdefault("adjudicacion", dict(pending={}, granted=0, denied=0))


def free_plots(w):
    """Baldíos que la autoridad puede adjudicar: los que recuperó (opción `baldios`) y,
    solo si el modelador lo decide (COMUNALES), la tierra comunal sin titular."""
    return [i for i, z in enumerate(w["plots"])
            if not z.get("owner") and not z.get("tenant")
            and (z.get("estado") or (COMUNALES and not z.get("frontier")))]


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
