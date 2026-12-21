"""Ocupación de baldíos y recuperación por el Estado (opción `baldios`).

Regla del modelador (M, 21 de diciembre de 2026): las personas pueden tomar baldíos,
pero el gobierno los recupera si se entera antes de cierto tiempo.

Fundamento del plazo: Ley 160 de 1994, art. 69 (C-595 de 1995): para pedir la
adjudicación de un baldío hay que acreditar ocupación y explotación previa no inferior
a cinco años; antes de eso la ocupación es una mera expectativa y el dominio de los
baldíos no se adquiere por prescripción. Aquí, pasado PLAZO, la autoridad ya no
recupera y el ocupante puede pedir el título.

En Matuya el baldío es el monte del anillo de selva (selva.py). La ocupación empieza
cuando el hogar empieza a tumbar (lote `since`).

Sin gran hermano: la autoridad está en la cabecera y no ve el monte. Solo sabe de una
ocupación si alguien que la vio se lo cuenta: un vecino que conoce el lote y sale por
la carretera puede informarla (DENUNCIA). Quien la vio queda en `lot["knownBy"]`:
pasar cerca del lote mientras está ocupado basta. El ocupante no se entera del aviso;
se entera cuando llega la recuperación.
"""

from .evidence import event, stream

PLAZO = 5 * 365  # días de ocupación tras los que ya no se recupera (Ley 160 de 1994, art. 69)
DENUNCIA = 0.2  # probabilidad de que quien conoce una ocupación la cuente al salir a la cabecera (D)
RECUPERA = 30  # días entre el aviso y la diligencia de recuperación (D)
TITULO = 90  # días de trámite del título para quien cumplió el plazo (D)
ASK_DAY = 2  # el ocupante con plazo cumplido pide el título los martes (D)
SEE = 5.6  # distancia a la que alguien ve que el lote está ocupado: un lote completo (D)


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("baldios", False)


def book(w):
    return w.setdefault("baldios", dict(reports={}, orders={}, titles={}, recovered=0, kept=0, titled=0))


def occupied(w):
    from . import selva
    return {k: l for k, l in selva.land(w)["lots"].items() if l.get("home") and not l.get("titled")}


def age(w, lot):
    return w["day"] - lot.get("since", w["day"])


def observe(w):
    """Cada hora: quien pasa cerca de un lote ocupado sabe que alguien lo tomó."""
    if not enabled(w) or w["minute"] % 60:
        return
    lots = occupied(w)
    if not lots:
        return
    for a in w["farmers"]:
        if a.get("absent") or a.get("indoors"):
            continue
        for lot in lots.values():
            if abs(a["x"] - lot["x"]) <= SEE and abs(a["y"] - lot["y"]) <= SEE:
                known = lot.setdefault("knownBy", [])
                if a["home"] not in known:
                    known.append(a["home"])


def travel(w, a):
    """Alguien sale por la carretera a la cabecera: puede contar lo que vio."""
    if not enabled(w):
        return
    b = book(w)
    for key, lot in occupied(w).items():
        if a["home"] == lot["home"] or a["home"] not in lot.get("knownBy", []) or key in b["reports"]:
            continue
        if stream(w, "denuncia", a["id"], w["day"], key).random() > DENUNCIA:
            continue
        b["reports"][key] = w["day"]
        if age(w, lot) < PLAZO:
            b["orders"][key] = w["day"] + RECUPERA
            event(w, "tierra", "Aviso en la cabecera: ocupación de un baldío", a["id"], a["home"])
        else:
            b["kept"] += 1
            event(w, "tierra", "Aviso de ocupación de más de cinco años: no procede recuperar", a["id"], a["home"])


def recover(w, key, lot):
    from . import land
    b = book(w)
    home, worker = lot["home"], lot.get("worker")
    lot.update(home=None, worker=None, recovered=w["day"], left=w["day"])
    i = lot.get("plot")
    if i is not None and i < len(w["plots"]):
        z = w["plots"][i]
        if z.get("owner"):
            land.transfer(w, dict(plot=i, value=0))
        z.update(tenant=0, leaseEnd=0, ownerHome=0, crop="empty", biomass=0.0, growth=0, age=0,
                 cycle=0, stage="Baldío recuperado", estado=True)
        z.pop("thermal", None)
        z.pop("prep", None)
    b["recovered"] += 1
    w["townRevision"] = w.get("townRevision", 0) + 1
    event(w, "tierra", "La autoridad recupera el baldío ocupado" + (f": P{i + 1}" if i is not None else ""),
          worker, home, i)


def day(w):
    """Una vez al día, a las 9:00: diligencias de recuperación y títulos."""
    if not enabled(w):
        return
    from . import selva
    b = book(w)
    lots = selva.land(w)["lots"]
    for key, due in list(b["orders"].items()):
        if w["day"] < due:
            continue
        del b["orders"][key]
        lot = lots.get(key)
        if not lot or not lot.get("home") or lot.get("titled"):
            continue
        if age(w, lot) >= PLAZO:
            b["kept"] += 1
            event(w, "tierra", "La diligencia llegó tarde: la ocupación ya cumplió el plazo", home=lot["home"])
            continue
        recover(w, key, lot)
    for key, due in list(b["titles"].items()):
        if w["day"] < due:
            continue
        del b["titles"][key]
        lot = lots.get(key)
        if not lot or not lot.get("home"):
            continue
        lot["titled"] = w["day"]
        b["titled"] += 1
        if lot.get("plot") is not None:
            w["plots"][lot["plot"]]["titled"] = w["day"]
        event(w, "tierra", "Título de baldío adjudicado al ocupante", lot.get("worker"), lot["home"], lot.get("plot"))
    if w["day"] % 7 != ASK_DAY:
        return
    for key, lot in occupied(w).items():
        if key in b["titles"] or key in b["orders"] or age(w, lot) < PLAZO or lot.get("plot") is None:
            continue
        b["titles"][key] = w["day"] + TITULO
        event(w, "tierra", "Solicitud de título del baldío ocupado", lot.get("worker"), lot["home"])
        a = next((a for a in w["farmers"] if a["id"] == lot.get("worker")), None)
        if a and selva.enabled(w):
            selva.leave(w, a, 1, "Trámite del título en la cabecera")
