"""Afecto de WellProdSim: apreciación OCC, olvido, operador difuso y factor de productividad.

Opciones de laboratorio (todas apagadas por defecto):
- `apreciacion`: los tres ejes dejan de seguir un objetivo calculado del estado y cambian solo por
  los eventos que cada persona vive o le cuentan en su casa, con olvido lineal hacia su base.
- `difuso`: la contribución de cada meta se mezcla con la salida ϕ del operador difuso (ebdi, Ebdi.java).
- `productividad`: ϕ escala el tiempo de las tareas, el avance de la preparación del terreno y la
  recuperación de la salud.

Fuentes (tesis = WellProdSim, Serrano 2026, IEEE SMCS en revisión, y su código):
- SMCS, ecuaciones (10) y (13): ẽ = (1−λ)c + λϕ; e_k(t+1) = clip(R_γ(e_k, b_k) + Σ δ_k(ε)),
  R_γ mueve el eje hacia b_k a paso γΔt sin pasarse, Δt en días simulados.
- γ = 0,24 d⁻¹ para felicidad–tristeza y 0,06 d⁻¹ para esperanza y seguridad; b_k = 0 (SMCS).
- δ_k(ε) = w_k(ε)·s(ε), s = ±(0,3|v_persona| + 0,4|v_evento| + 0,3|v_objeto|) (SMCS; eBDIBESA
  EmotionalModel.estimateEmotionIntensity, Utils.Config).
- Influencias w_k por evento: wpsSimulator, PeasantFamily/Emotions/EmotionalComponent.java.
- Valores semánticos: eBDIBESA EmotionalConfig (People, Events, Objects) y los tipos de
  EmotionalEventType, EmotionalObjectType y EmotionalSubjectType de wpsSimulator.
- Operador difuso: EmotionalEvaluator.java y data.fuzzyRules/EmotionalRulesFull.txt (13 reglas,
  mín–máx, centroide); el ejemplo trabajado del SMCS (E = (0,5; 0,3; 0,1) → ϕ = 0,84) es la prueba.
- Factor de productividad 1,12 / 1,06 / 1,00 / 0,90 según ϕ (SMCS, sección III-D, ref. [43]).

Adaptaciones de Matuya (D):
- Cada evento cuenta una vez por persona y por día, como `isAlreadyExecutedToday` de las metas de
  WellProdSim, que ocurren una vez al día por familia.
- Los eventos del hogar (comer o pasar hambre, cosechar, sembrar, vender, deudas, ayuda) los
  aprecian todos los que viven en la casa, porque allí se cuentan; los de trabajo, ocio o
  revisión, solo quien los vive. Nadie aprecia lo que no vivió ni le contaron (sin gran hermano).
- Matuya guarda los ejes como (felicidad, seguridad, esperanza).
"""

from . import incertidumbre

AXES = ("felicidad", "seguridad", "esperanza")
GAMMA_JOY = 0.24  # d⁻¹, olvido de felicidad–tristeza (tesis, SMCS III-D)
GAMMA_SECURITY = 0.06  # d⁻¹, seguridad–inseguridad (tesis, SMCS III-D)
GAMMA_HOPE = 0.06  # d⁻¹, esperanza–incertidumbre (tesis, SMCS III-D)
BASE = (0.0, 0.0, 0.0)  # b_k (tesis, SMCS III-D)
W_PERSON = 0.3  # peso de la persona en s(ε) (tesis, eBDIBESA Utils.Config)
W_EVENT = 0.4  # peso del evento (tesis)
W_OBJECT = 0.3  # peso del objeto (tesis)

# eBDIBESA EmotionalConfig. «Desirable» vale 0,1 en la fuente, menos que «SomewhatDesirable» (0,4):
# se conserva tal cual (tesis) y queda como señal para el modelador.
PEOPLE = dict(Enemy=-1.0, Unfriendly=-0.3, Stranger=0.0, Friend=0.7, Close=0.8)
DESIRE = dict(Undesirable=-1.0, SomewhatUndesirable=-0.4, Indifferent=0.0,
              SomewhatDesirable=0.4, Desirable=0.1)
OBJECTS = dict(Repulsive=-1.0, Valueless=-0.2, Neutral=0.0, Valuable=0.6, Important=0.8)
WHO = dict(FAMILY="Close", FRIEND="Friend", NEIGHBOR="Friend", STRANGER="Stranger", THIEF="Enemy")
WHAT = dict(MONEY="Valuable", FOOD="Important", WATER="Neutral", SEEDS="Valuable",
            CROPS="Valuable", TIME="Valuable")
EVENTS = dict(
    PLANTING="Desirable", PLANTINGFAILED="Undesirable", UNPAYINGDEBTS="Undesirable",
    HOUSEHOLDING="Desirable", IRRIGATING="SomewhatDesirable", HARVESTING="Desirable",
    SELLING="Desirable", WORK="SomewhatDesirable", BUYING="SomewhatDesirable",
    DOVITALS="Desirable", STARVING="Undesirable", THIEVING="Undesirable", HELPED="Undesirable",
    CROPDISEASES="Undesirable", CHECKCROPS="SomewhatDesirable", LEISURE="SomewhatDesirable",
    # Perturbaciones (perturbaciones.py): la tesis no las incluye en la tabla de eventos (D).
    PUBLICORDER="Undesirable", GOODNEWS="SomewhatDesirable", BADNEWS="SomewhatUndesirable",
)
# Influencia w_k de cada evento en (felicidad, seguridad, esperanza) (tesis, EmotionalComponent).
INFLUENCE = dict(
    LEISURE=(0.7, 0, 0),
    DOVITALS=(0.3, 0.4, 0.4),
    STARVING=(0.6, 0, 0),
    CROPDISEASES=(0.2, 0, 0),
    HARVESTING=(0.5, 0.5, 0.5),
    UNPAYINGDEBTS=(0.1, 0, 0.1),
    HELPED=(0.3, 0, 0.3),
    THIEVING=(0.8, 1.0, 1.0),
    PLANTING=(0, 0.5, 1.0),
    SELLING=(0, 0, 0.8),
    CHECKCROPS=(0, 0, 0.2),
    PLANTINGFAILED=(0, 0, 0.3),
    WORK=(0, 0, 0.4),
    HOUSEHOLDING=(0, 0.5, 0),
    PUBLICORDER=(0.3, 1.0, 0.5),  # D: el orden público pega sobre todo en la seguridad
    GOODNEWS=(0, 0, 0.4),  # D: las noticias mueven la esperanza
    BADNEWS=(0, 0.3, 0.4),  # D
)
# Etiquetas en español para la bitácora.
NAMES = dict(
    PLANTING="siembra", PLANTINGFAILED="siembra fallida", UNPAYINGDEBTS="deuda sin pagar",
    HOUSEHOLDING="cuidado de la casa", HARVESTING="cosecha", SELLING="venta", WORK="trabajo",
    DOVITALS="comida del día", STARVING="hambre", THIEVING="robo", HELPED="ayuda recibida",
    CROPDISEASES="plaga en el cultivo", CHECKCROPS="revisión del cultivo", LEISURE="ocio",
    PUBLICORDER="orden público", GOODNEWS="buena noticia", BADNEWS="mala noticia",
)

# Susceptibilidad λ_g: 0,5 para 31 metas y 0 para nueve: cinco de supervivencia, conseguir tierra y
# tres de ocio (tesis, SMCS III-D). Las tres de ocio con contribución fija en el código de la tesis
# (LeisureActivities 0,2; WasteTimeAndResources 0,1; SpendFriendsTime, la afinidad con amigos).
LAMBDA = 0.5  # λ_g de las metas susceptibles (tesis, SMCS III-D)
ZERO_LAMBDA = frozenset((
    "DoHealthCareGoal", "DoVitalsGoal", "DoVoidGoal", "SeekPurposeGoal", "SelfEvaluationGoal",
    "ObtainALandGoal", "LeisureActivitiesGoal", "WasteTimeAndResourcesGoal", "SpendFriendsTimeGoal",
))
# Convocar ayuda reemplaza la mezcla lineal por la segunda base de reglas (social_contribution).
SOCIAL_GOAL = "LookForCollaborationGoal"


def susceptibility(goal):
    return 0.0 if goal in ZERO_LAMBDA or goal == SOCIAL_GOAL else LAMBDA


# Factor de productividad según ϕ (tesis, SMCS III-D).
FACTOR_HIGH = 1.12  # ϕ ≥ 0,7 (tesis, SMCS III-D)
FACTOR_MID = 1.06  # 0,5 < ϕ < 0,7 (tesis)
FACTOR_BASE = 1.00  # 0,3 < ϕ ≤ 0,5 (tesis)
FACTOR_LOW = 0.90  # ϕ ≤ 0,3 (tesis)
PHI_HIGH = 0.7  # umbral alto de ϕ (tesis)
PHI_MID = 0.5  # umbral medio (tesis)
PHI_LOW = 0.3  # umbral bajo (tesis)


def flag(w, k):
    return w.get("lab", {}).get("flags", {}).get(k, False)


def active(w, k):
    """Opción `k` encendida con las metas eBDI y con peso emocional mayor que cero."""
    return flag(w, k) and flag(w, "ebdi") and incertidumbre.knob(w, "emotion") > 0


# ---------------------------------------------------------------- operador difuso

def trap(x, a, b, c, d):
    if x < a or x > d:
        return 0.0
    if b <= x <= c:
        return 1.0
    if x < b:
        return (x - a) / (b - a) if b > a else 1.0
    return (d - x) / (d - c) if d > c else 1.0


def tri(x, a, b, c):
    return trap(x, a, b, b, c)


def axis_terms(x):
    """Términos de entrada en [−1, 1]: negativo, neutro y positivo (EmotionalEvaluator)."""
    return dict(neg=trap(x, -1.0, -1.0, -0.6, 0.2), neu=tri(x, -0.2, 0.0, 0.2),
                pos=trap(x, 0.2, 0.4, 1.0, 1.0))


def unit_terms(x):
    """Términos en [0, 1]: bajo, medio y alto (wpsGoalBDI, LookForCollaborationGoal)."""
    return dict(low=trap(x, 0, 0, 0.2, 0.4), medium=tri(x, 0.3, 0.5, 0.7),
                high=trap(x, 0.6, 0.8, 1.0, 1.0))


OUT = dict(low=lambda y: trap(y, 0, 0, 0.2, 0.4), medium=lambda y: tri(y, 0.3, 0.5, 0.7),
           high=lambda y: trap(y, 0.6, 0.8, 1.0, 1.0))

# EmotionalRulesFull.txt: (felicidad, esperanza, seguridad) → salida. None = sin condición.
RULES = (
    ("pos", None, None, "high"),
    ("neg", None, None, "low"),
    ("neu", None, None, "medium"),
    ("neg", "neg", "neg", "low"),
    ("neu", "neu", "neu", "medium"),
    ("pos", "pos", "pos", "high"),
    ("pos", "pos", "neu", "high"),
    ("neg", "neg", "neu", "low"),
    ("neu", "neu", "pos", "medium"),
    ("neu", "neu", "neg", "medium"),
    ("pos", "neg", "neu", "medium"),
    ("pos", "neg", "neg", "low"),
    ("neg", "pos", "pos", "high"),
)
# GoalsSocialAffinityEmotionalRules.txt: (afinidad social, ϕ) → contribución.
SOCIAL_RULES = (
    ("high", "high", "high"), ("medium", "high", "high"), ("high", "medium", "high"),
    ("medium", "medium", "medium"), ("low", "medium", "low"), ("medium", "low", "low"),
    ("low", "low", "low"),
)
STEPS = 400  # puntos del centroide en [0, 1] (D, resolución numérica)


def centroid(levels):
    """Implicación mínimo, agregación máximo y centroide (fuzzylite)."""
    num = den = 0.0
    for i in range(STEPS):
        y = (i + 0.5) / STEPS
        mu = max(min(h, OUT[k](y)) for k, h in levels.items())
        num += y * mu
        den += mu
    return num / den if den else 0.5


def phi(axes):
    """ϕ: [−1, 1]³ → [0, 1] con las 13 reglas de la tesis. axes = (felicidad, seguridad, esperanza)."""
    joy, safe, hope = axes
    h, s, e = axis_terms(joy), axis_terms(safe), axis_terms(hope)
    levels = dict(low=0.0, medium=0.0, high=0.0)
    for a, b, c, out in RULES:
        fire = h[a]
        if b is not None:
            fire = min(fire, e[b])
        if c is not None:
            fire = min(fire, s[c])
        levels[out] = max(levels[out], fire)
    return round(centroid(levels), 4)


def social_contribution(affinity, value):
    """Segunda base de reglas: afinidad social y ϕ → contribución de convocar ayuda (tesis)."""
    a, v = unit_terms(affinity), unit_terms(value)
    levels = dict(low=0.0, medium=0.0, high=0.0)
    for x, y, out in SOCIAL_RULES:
        levels[out] = max(levels[out], min(a[x], v[y]))
    return round(centroid(levels), 4)


def factor(value):
    if value >= PHI_HIGH:
        return FACTOR_HIGH
    if value > PHI_MID:
        return FACTOR_MID
    if value > PHI_LOW:
        return FACTOR_BASE
    return FACTOR_LOW


# ---------------------------------------------------------------- apreciación y olvido

def intensity(event, person="FAMILY", obj="TIME"):
    """s(ε) con signo según la valencia conjunta (eBDIBESA estimateValence)."""
    vp = PEOPLE[WHO[person]]
    ve = DESIRE[EVENTS[event]]
    vo = OBJECTS[WHAT[obj]]
    size = W_PERSON * abs(vp) + W_EVENT * abs(ve) + W_OBJECT * abs(vo)
    sign = [1.0 if v == 0 else (1.0 if v > 0 else -1.0) for v in (vp, ve, vo)]
    good = sign[0] == sign[1] == sign[2] or sign == [1.0, -1.0, -1.0]
    return size if good else -size


def book(w):
    return w["lab"]["socialBook"]["people"]


def forget(axes, days):
    """R_γ: paso lineal hacia la base, sin pasarse (SMCS, ec. 13)."""
    out = []
    for e, b, g in zip(axes, BASE, (GAMMA_JOY, GAMMA_SECURITY, GAMMA_HOPE)):
        step = min(g * max(0.0, days), abs(b - e))
        out.append(e + (step if b > e else -step))
    return tuple(out)


def now(w):
    return w["day"] + w["minute"] / 1440


def settle(w, p):
    """Aplica el olvido pendiente desde la última actualización del eje."""
    from .ebdi import INITIAL
    axes = tuple(p.get("axes", INITIAL))
    t = now(w)
    last = p.get("axesAt", t)
    axes = forget(axes, t - last)
    p["axes"] = tuple(round(max(-1.0, min(1.0, x)), 4) for x in axes)
    p["axesAt"] = t
    p["phi"] = phi(p["axes"])
    return p["axes"]


def appraise(w, uid, event, person="FAMILY", obj="TIME"):
    """Una persona aprecia un evento que vivió o le contaron. Una vez por tipo y día."""
    if not active(w, "apreciacion"):
        return False
    people = book(w)
    p = people.get(uid)
    if p is None:
        return False
    seen = p.setdefault("occ", {})
    if seen.get(event) == w["day"]:
        return False
    seen[event] = w["day"]
    axes = settle(w, p)
    s = intensity(event, person, obj)
    p["axes"] = tuple(round(max(-1.0, min(1.0, x + k * s)), 4)
                      for x, k in zip(axes, INFLUENCE.get(event, (0, 0, 0))))
    p["phi"] = phi(p["axes"])
    p["lastAppraisal"] = dict(day=w["day"], minute=w["minute"], event=event, s=round(s, 4))
    return True


def household(w, home):
    """UID de quienes viven en el hogar `home`: trabajadores y familiares."""
    if not home:
        return []
    h = w["homes"][home - 1]
    uids = [a["uid"] for a in w["farmers"] if a["home"] == home and "uid" in a]
    uids.extend(r["uid"] for r in h.get("relatives", []) if "uid" in r)
    return uids


def appraise_home(w, home, event, obj="TIME", person="FAMILY"):
    if not active(w, "apreciacion"):
        return 0
    return sum(appraise(w, uid, event, person, obj) for uid in household(w, home))


def holder_home(w, z):
    uid = z.get("tenant") or z.get("owner")
    if not uid:
        return 0
    a = next((a for a in w["farmers"] if a["id"] == uid), None)
    return a["home"] if a else 0


LEISURE = ("Tiempo libre", "En la cancha", "Juego compartido", "En familia", "Descanso voluntario")
HOUSEHOLD = ("Conservando la vivienda", "Reparación de vivienda", "Cocinando", "En la huerta")


def effect(w, a, z, kind, pest=False):
    """Lo que alguien hizo sobre una parcela (live.py): revisar, inspeccionar, regar o cosechar."""
    if not active(w, "apreciacion") or "uid" not in a:
        return
    own = holder_home(w, z) == a["home"]
    if kind == "harvest" and own:
        appraise_home(w, a["home"], "HARVESTING", "CROPS")
    elif kind == "inspect" and pest:
        if own:
            appraise_home(w, a["home"], "CROPDISEASES", "CROPS")
        else:
            appraise(w, a["uid"], "CROPDISEASES", "FAMILY", "CROPS")
    elif kind in ("visit", "inspect") and own:
        appraise(w, a["uid"], "CHECKCROPS", "FAMILY", "FOOD")


def observe(w):
    """Cada minuto: eventos de la bitácora, ocio y cuidado de la casa. Al cierre, el día del hogar."""
    if not active(w, "apreciacion"):
        return
    for e in w["lab"]["outbox"]:
        kind = e["kind"]
        if kind == "jornal pagado" and e.get("agent"):
            a = next((a for a in w["farmers"] if a["id"] == e["agent"]), None)
            if a:
                appraise(w, a["uid"], "WORK", "FAMILY", "MONEY")
        elif kind == "siembra" and e.get("plot", -1) >= 0:
            appraise_home(w, holder_home(w, w["plots"][e["plot"]]), "PLANTING", "FOOD")
        elif kind == "venta" and e.get("home"):
            appraise_home(w, e["home"], "SELLING", "FOOD")
        elif kind == "faltante" and "sin semilla" in e.get("text", "") and e.get("plot", -1) >= 0:
            appraise_home(w, holder_home(w, w["plots"][e["plot"]]), "PLANTINGFAILED", "MONEY")
        elif kind == "robo" and e.get("peer"):
            victim = next((a for a in w["farmers"] if a["id"] == e["peer"]), None)
            if victim:
                appraise_home(w, victim["home"], "THIEVING", "MONEY", "STRANGER")
    people = [*w["farmers"], *(r for h in w["homes"] for r in h.get("relatives", []))]
    for a in people:
        if "uid" not in a:
            continue
        action = a.get("action")
        if action in LEISURE:
            appraise(w, a["uid"], "LEISURE", "FAMILY", "TIME")
        elif action in HOUSEHOLD:
            appraise(w, a["uid"], "HOUSEHOLDING", "FAMILY", "MONEY")
    if w["minute"] == 1080:
        close(w)


def close(w):
    """Al cierre del mercado: comer o pasar hambre, deudas vencidas que crecen, ventas del día."""
    for h in w["homes"]:
        food = h.get("food")
        if food and food.get("day") == w["day"]:
            appraise_home(w, h["id"], "STARVING" if food.get("missing", 0) > 1e-6 else "DOVITALS", "FOOD")
        overdue = h.get("overdue", 0)
        if overdue > h.get("overdueSeen", 0) + 1e-9:
            appraise_home(w, h["id"], "UNPAYINGDEBTS", "MONEY")
        h["overdueSeen"] = overdue
        sold = (h.get("receipt") or {}).get("sold", 0)
        if sold > h.get("soldSeen", 0) + 1e-9:
            appraise_home(w, h["id"], "SELLING", "FOOD")
        h["soldSeen"] = sold


def helped(w, home):
    """Un hogar recibe ayuda en especie o dinero (tesis: HELPED con objeto MONEY)."""
    appraise_home(w, home, "HELPED", "MONEY")


# ---------------------------------------------------------------- productividad

def productivity(w, uid):
    """Factor de productividad de una persona (1 si la opción está apagada)."""
    if not active(w, "productividad"):
        return 1.0
    p = book(w).get(uid)
    if p is None:
        return 1.0
    if "phi" not in p:
        from .ebdi import INITIAL
        p["phi"] = phi(tuple(p.get("axes", INITIAL)))
    return factor(p["phi"])


def prepare(w):
    """Antes del paso BESA: el factor viaja con cada persona (Live.java lo usa en sus tareas)."""
    on = active(w, "productividad")
    for a in w["farmers"]:
        a["productivity"] = productivity(w, a["uid"]) if on and "uid" in a else 1.0
