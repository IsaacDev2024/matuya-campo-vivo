"""La capacitación cambia la cosecha y el cuidado del cultivo (opción `capacitacion`).

Fuentes (tesis = WellProdSim):
- La cosecha aprovechable es la biomasa por el nivel de capacitación de la familia
  (FromAgroEcosystemGuard: biomasa × trainingLevel). Niveles experimentales de 0,1 a 0,4
  (pfagent.trainingLevel = 0,1 en la configuración; 0,4 por defecto en el código).
- Quien se capacita riega cuando el estrés hídrico empieza un 15 % antes
  (course.waterCropIfStressImprovement = 0,15) y su control de plagas rinde un 10 % más
  (course.insecticideIfDiseaseImprovement = 0,1).

Adaptaciones de Matuya (D):
- El nivel sale de la destreza (`skill`, 0–1) del titular de la parcela, que ya crece con la
  formación, el trabajo y la asesoría: nivel = 0,1 + 0,3 × destreza.
- Las cosechas de Matuya ya vienen calibradas en kg por parcela para un campesino promedio, así
  que el nivel se aplica relativo a REFERENCE (destreza 0,5): la cosecha media no cambia y la
  diferencia entre familias es la de la tesis (un nivel 0,4 rinde cuatro veces uno de 0,1).
  Con la opción `biomasaTesis` el nivel se aplica en absoluto (agro.py).
- «Capacitado» es quien tiene destreza ≥ TRAINED.
"""

LEVEL_MIN = 0.1  # nivel sin capacitación (tesis, pfagent.trainingLevel)
LEVEL_MAX = 0.4  # nivel máximo de los experimentos (tesis)
LEVEL_DEFAULT = 0.4  # nivel sin la opción, el del código de la tesis (PeasantFamilyBelieves)
REFERENCE = 0.25  # nivel del campesino promedio, destreza 0,5 (D)
TRAINED = 0.6  # destreza desde la que se cuenta como capacitado (D)
WATER_EARLY = 0.15  # riega con el estrés un 15 % antes (tesis, course.waterCropIfStressImprovement)
PEST_BONUS = 0.10  # control de plagas un 10 % más duradero (tesis, course.insecticideIfDiseaseImprovement)
DRY = 30  # umbral de agua del suelo para regar (agro.Agronomy.stage)


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("capacitacion", False)


def holder(w, z):
    uid = z.get("tenant") or z.get("owner")
    return next((a for a in w["farmers"] if a["id"] == uid), None) if uid else None


def skill(w, z):
    a = holder(w, z)
    if a is None:
        return 0.5  # parcela comunal: la trabaja la comunidad, destreza media (D)
    return w["lab"]["people"].get(str(a["id"]), {}).get("skill", 0.5)


def level(w, z):
    return LEVEL_MIN + (LEVEL_MAX - LEVEL_MIN) * skill(w, z)


def harvest(w, z, kg):
    """Cosecha aprovechable según el nivel del titular."""
    if w["lab"]["flags"].get("biomasaTesis"):
        return kg * (level(w, z) if enabled(w) else LEVEL_DEFAULT)
    if not enabled(w):
        return kg
    return kg * level(w, z) / REFERENCE


def morning(w):
    """Cada mañana: umbral de riego de las parcelas de titulares capacitados."""
    for z in w["plots"]:
        if enabled(w) and skill(w, z) >= TRAINED:
            z["dryAt"] = DRY * (1 + WATER_EARLY)
        else:
            z.pop("dryAt", None)


def protection(w, z, days):
    if enabled(w) and skill(w, z) >= TRAINED:
        return round(days * (1 + PEST_BONUS))
    return days
