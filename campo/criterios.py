"""Política experimental determinista. No cambia agendas ni usa el azar global."""

from .trading import SHARE, EXTRAS


def profile(w, a):
    p = w["lab"]["people"][str(a["id"])]
    risk = min(1, max(0, p.get("risk", 0.5)))
    duty = p.get("duty", 0.5)
    resilience = p.get("resilience", 0.5)
    project = p.get("project") or {}
    active = project.get("day", 0) <= w["day"] < project.get(
        "until", 0
    ) and project.get("done", 0) < project.get("target", 0)
    return dict(
        tolerance=risk,
        energyLimit=round(40 + 8 * (0.5 - resilience) + 4 * (0.5 - risk), 2),
        conditionLimit=round(90 + 8 * (duty - 0.5) + 4 * (0.5 - risk), 2),
        shortageLimit=round(0.01 + 0.08 * risk, 4),
        buffer=round(1.5 - risk, 2),
        purpose=p.get("goal", ""),
        project=project.get("mode", "") if active else "",
    )


def staple_gap(h, day):
    food = h["food"]
    receipt = h.get("receipt") or {}
    missing = food.get("missing", 0)
    if receipt.get("day") != day or "items" not in receipt:
        # Sin desglose solo es identificable lo que excede todos los complementos.
        return max(0, missing - SHARE * food["need"])
    extras = sum(
        max(0, share * food["need"] - receipt["items"].get(k, 0))
        for k, (share, _) in EXTRAS.items()
    )
    return max(0, missing - extras)


def signal(k, s):
    if s[k] is None:
        return False
    if k == "energy":
        return s[k] < s.get("energyLimit", 40)
    if k == "condition":
        return s[k] < s.get("conditionLimit", 90)
    # No convertir faltantes históricos sin desglose en escasez de básicos.
    return s.get("stapleGap", 0) > 1e-6 and (
        s["stapleGap"] / s["need"] >= s["shortageLimit"] or s[k] < s["buffer"]
    )


def alignment(profile, key):
    """Afinidad con el proyecto semanal y la aspiración de largo plazo."""
    weekly = {
        "Descanso voluntario": ("energy", "LeisureActivitiesGoal"),
        "Formación práctica": ("GetTrainingGoal",),
        "Faena habitual": ("GetPriceListGoal", "FindNewsGoal"),
    }
    purpose = {
        "Aprender un oficio": "GetTrainingGoal",
        "Asegurar ingresos": "GetPriceListGoal",
        "Sostener la producción": "FindNewsGoal",
    }
    return round(
        0.08 * (key in weekly.get(profile["project"], ()))
        + 0.04 * (key == purpose.get(profile["purpose"])),
        2,
    )


def can_protect(h, days):
    # El piso minorista es el menor de los dos canales de venta.
    floor = h.get("reserveDays", 0) * (1 - SHARE)
    return min(days, sum(h["pantry"].values()) / h["food"]["need"]) > floor + 1e-6


def reserve_target(h, cases, sample):
    from math import ceil

    gap = sum(s["stapleGap"] / s["need"] for s in cases)
    floor = h.get("reserveDays", 0) * (1 - SHARE)
    if floor >= 5:
        return None
    return min(5, max(2, ceil(gap) + 1, ceil(floor + sample["buffer"])))
