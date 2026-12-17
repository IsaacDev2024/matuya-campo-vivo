"""Balance individual por intervalos de 15 minutos, con presión de sueño acotada."""

from .evidence import profile, stream


def clamp(x):
    return round(min(100, max(0, x)), 3)


def initial():
    return {
        "sed": 15,
        "aseo": 10,
        "fisica": 12,
        "mental": 10,
        "deuda": 0,
        "sueno": 0,
        "muestras": 0,
        "alerta": 0,
    }


def update(w, a, h, p):
    t = w["minute"]
    age = a["age"]
    action = a.get("action", "")
    sleep = action in ("Durmiendo", "Siesta")
    strain = not sleep and not a.get("indoors", True)
    care = action in ("Cuidando", "Cocinando", "En la escuela")
    gestation = (
        a["uid"] in h.get("expectedParents", [])
        and a.get("sex") == "F"
        and "dueDay" in h
    )
    nursing = a.get("sex") == "F" and any(
        r["age"] < 1 and a["uid"] in r.get("parents", []) for r in h["relatives"]
    )
    p["etapa"] = (
        "Gestación"
        if gestation
        else "Lactancia posible"
        if nursing
        else "Infancia"
        if age < 12
        else "Mayor"
        if age >= 60
        else "General"
    )
    extra = 1 + 0.2 * (gestation or nursing) + 0.15 * (age >= 60)
    target = (
        630 if age < 6 else 570 if age < 12 else 525 if age < 18 else 465
    ) + 45 * (gestation or nursing)
    p["sed"] = clamp(
        p["sed"]
        + (0.33 if sleep else 1.65 if strain else 1) * extra
        - (
            47
            if action == "Bebiendo agua" or t in (375, 795, 1155) and not sleep
            else 0
        )
    )
    p["aseo"] = clamp(
        p["aseo"] + (0.95 if strain else 0.32) - (70 if action == "Aseándose" else 0)
    )
    p["fisica"] = clamp(
        p["fisica"] + (-1.85 if sleep else (0.88 if strain else 0.22) * extra)
    )
    p["mental"] = clamp(
        p["mental"]
        + (
            -1.65
            if sleep
            else 0.22
            + 0.5 * care
            + 0.006 * a.get("stress", 0)
            - 0.6 * (action == "En familia")
        )
    )
    p["sueno"] += 15 * sleep
    p["muestras"] += 1
    if t == 705:
        if p["muestras"] >= 96:
            p["deuda"] = max(0, min(1440, p["deuda"] * 0.85 + target - p["sueno"]))
            p["ayer"] = p["sueno"]
        p.update(sueno=0, muestras=0)
    p["alerta"] = clamp(
        0.34 * p["fisica"]
        + 0.25 * p["mental"]
        + 0.2 * p["sed"]
        + 0.12 * p["aseo"]
        + 0.09 * min(100, p["deuda"] / 4)
    )
    if t == 720 and a.get("id") and p["alerta"] > 52:
        f = profile(w, a)
        if (
            stream(w, "malestar", a["uid"], w["day"]).random()
            < (p["alerta"] - 52) / 400
        ):
            f["ill"] = max(f["ill"], w["day"] + 1)
    if t % 60 == 0:
        rng = stream(w, "vigilia", a["uid"], w["tick"])
        p["desvelo"] = (
            rng.random() < (0.002 + 0.025 * (p["mental"] > 55))
            and (t >= 1200 or t < 240)
            and age >= 18
        )


def offer(w, a, p):
    t = w["minute"]
    if not p or a["age"] < 2:
        return None
    if p.get("desvelo") and t % 60 < 15:
        return "Desvelo"
    if p["sed"] >= 65:
        return "Bebiendo agua"
    if p["aseo"] >= 52 and 330 <= t <= 1200:
        return "Aseándose"
    if 810 <= t < 855 and (p["deuda"] > 80 or p["fisica"] > 58):
        return "Siesta"
    return None
