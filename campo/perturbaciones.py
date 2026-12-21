"""Perturbaciones de orden público, noticias y criminalidad (opción `perturbaciones`).

Fuentes (tesis = WellProdSim):
- El agente PerturbationGeneration introduce «eventos sociales y de orden público» y noticias que
  «afectan directamente el estado emocional» de las familias (tesis, cap. 4; SMCS, fig. 1:
  News Perturbation, Public Order Perturbation, Climatic Perturbation).
- Probabilidad de una perturbación: perturbation.probability = 0,01 (tesis, tabla 3). Aquí se
  sortea una vez por día simulado. Las de mercado ya están en choques.py y las de clima en
  clima.py, con su propio sorteo.
- Criminalidad: society.criminality = 3 % de las familias tienen afinidad criminal
  (wpsConfig.java). Cuando una de ellas está en necesidad, en vez de pedir ayuda roba: 65.000 COP
  con probabilidad 0,4 o 130.000 COP; con probabilidad 0,6 sale herida y pierde salud
  (SearchForHelpAndNecessityTask). Ambas familias aprecian el evento THIEVING.

Adaptaciones de Matuya:
- Sin magia: lo robado sale del dinero de un hogar real que el ladrón conoce, hasta lo que ese
  hogar tenga. En la tesis el dinero aparecía de la nada.
- Sin gran hermano: la víctima sabe que la robaron, no quién. Las noticias y el orden público los
  conoce quien escuchó noticias ese día (FindNewsGoal) y, al día siguiente, sus contactos (D).
- La tesis no fija el efecto emocional de las noticias ni del orden público: se proponen eventos
  con su deseabilidad y sus influencias (D), sin efectos materiales.
"""

from .evidence import event, stream, profile

PROBABILITY = 0.01  # perturbaciones por día (tesis, perturbation.probability)
CRIMINALITY = 0.03  # fracción de familias con afinidad criminal (tesis, society.criminality)
THEFT_LOW_COP = 65_000  # robo pequeño (tesis, SearchForHelpAndNecessityTask)
THEFT_HIGH_COP = 130_000  # robo grande (tesis)
THEFT_LOW_P = 0.4  # probabilidad del robo pequeño (tesis)
HURT_P = 0.6  # probabilidad de salir herido (tesis)
HURT_HEALTH = 5  # puntos de salud que pierde (tesis, decreaseHealth)
SPREAD_DAYS = 1  # días en que la noticia pasa de quien la oyó a sus contactos (D)
KINDS = ("orden público", "noticia buena", "noticia mala")
EVENT = {"orden público": "PUBLICORDER", "noticia buena": "GOODNEWS", "noticia mala": "BADNEWS"}


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("perturbaciones", False)


def state(w):
    return w.setdefault("perturbaciones", dict(active=None, log=[], thefts=0))


def criminal(w, home):
    """Afinidad criminal fija por hogar (3 %)."""
    return stream(w, "criminalidad", home).random() < CRIMINALITY


def day(w):
    """A las 6:00: sorteo del día. A las 18:00: quien oyó noticias se entera; luego sus contactos."""
    if not enabled(w):
        return
    s = state(w)
    if w["minute"] == 360:
        r = stream(w, "perturbación", w["day"])
        if r.random() < PROBABILITY:
            kind = KINDS[int(r.random() * len(KINDS))]
            s["active"] = dict(day=w["day"], kind=kind, heard=[])
            s["log"] = [*s["log"][-29:], dict(day=w["day"], kind=kind)]
            event(w, "perturbación", f"Perturbación del día: {kind}")
    elif w["minute"] == 1080 and s["active"]:
        p = s["active"]
        if w["day"] == p["day"]:
            hear(w, p, listeners(w))
        elif w["day"] <= p["day"] + SPREAD_DAYS:
            people = {a["id"]: a for a in w["farmers"]}
            told = [people[i]["uid"] for uid in p["heard"] for a in [by_uid(w, uid)] if a
                    for i in profile(w, a).get("contacts", []) if i in people]
            hear(w, p, told)
        else:
            s["active"] = None


def by_uid(w, uid):
    return next((a for a in w["farmers"] if a["uid"] == uid), None)


def listeners(w):
    book = w["lab"]["socialBook"]["people"]
    out = []
    for a in w["farmers"]:
        d = book.get(a["uid"], {}).get("intention") or {}
        if d.get("day") == w["day"] and d.get("selected") == "FindNewsGoal" and d.get("done"):
            out.append(a["uid"])
    return out


def hear(w, p, uids):
    from .emociones import appraise
    new = [u for u in dict.fromkeys(uids) if u not in p["heard"]]
    for uid in new:
        appraise(w, uid, EVENT[p["kind"]], "STRANGER", "TIME")
    p["heard"] += new
    if new:
        event(w, "perturbación", f"{len(new)} personas se enteran: {p['kind']}", amount=len(new))


def steal(w, a, victim_home):
    """La familia con afinidad criminal roba en vez de pedir ayuda. Devuelve lo robado (UM)."""
    from .credito import um
    from .trading import wallet, pay
    from .emociones import appraise_home
    r = stream(w, "robo", w["day"], a["id"])
    want = um(THEFT_LOW_COP if r.random() < THEFT_LOW_P else THEFT_HIGH_COP)
    victims = [x for x in w["farmers"] if x["home"] == victim_home]
    value = min(want, wallet(victims))
    if value <= 0:
        return 0.0
    pay(victims, value)
    a["cash"] += value
    state(w)["thefts"] += 1
    appraise_home(w, a["home"], "THIEVING", "MONEY", "FAMILY")
    appraise_home(w, victim_home, "THIEVING", "MONEY", "STRANGER")
    h = w["homes"][a["home"] - 1]
    if r.random() < HURT_P and "health" in h:
        h["health"] = max(0.0, h["health"] - HURT_HEALTH)
    # La víctima sabe que le robaron, no quién: la bitácora del hogar no nombra al ladrón.
    event(w, "robo", f"H{victim_home} sufrió un robo de {value:.2f} UM", home=victim_home, amount=value)
    return value
