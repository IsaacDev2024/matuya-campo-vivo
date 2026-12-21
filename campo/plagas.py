"""Plagas que se contagian entre parcelas vecinas (opción `contagio`).

Fuente: WellProdSim, AgroEcosystem/layer/disease/DiseaseLayer.java y wpsConfig.properties:
- sin protección, la probabilidad de infección crece 0,02 por día;
- cada parcela vecina infectada suma 0,1;
- el control (insecticida) la devuelve a 0 mientras dure (`protection`, días);
- el daño es el que ya usa Matuya: 30 % de la biomasa diaria (disease.damagesCrop=0.3).
Vecinas: las parcelas a un paso de cuadrícula en las cuatro direcciones.
"""

from .evidence import event, stream

DAILY = 0.02  # aumento diario del riesgo sin protección (tesis: DiseaseLayer)
NEIGHBOR = 0.1  # riesgo que suma cada vecina infectada (tesis: DiseaseLayer)


def enabled(w):
    return w.get("lab", {}).get("flags", {}).get("contagio", False)


def neighbors(w):
    town = w.get("town") or {}
    pitch = town.get("pitch", 5.6)
    cells = {(round(z["x"] / pitch * 2), round(z["y"] / pitch * 2)): i for i, z in enumerate(w["plots"])}
    near = {}
    for (cx, cy), i in cells.items():
        near[i] = [cells[c] for c in ((cx + 2, cy), (cx - 2, cy), (cx, cy + 2), (cx, cy - 2)) if c in cells]
    return near


def day(w):
    """Después del día de cada parcela. Usa el estado de infección del día anterior."""
    if not enabled(w):
        return 0
    plots = w["plots"]
    infected = {i for i, z in enumerate(plots) if z.get("pest")}
    new = 0
    for i, near in neighbors(w).items():
        z = plots[i]
        if not z.get("cycle") or z.get("pest"):
            continue
        if z.get("protection", 0) > 0:
            z["risk"] = 0.0
            continue
        z["risk"] = round(min(1.0, z.get("risk", 0.0) + DAILY), 3)
        sick = sum(j in infected for j in near)
        if stream(w, "plaga", i, w["day"]).random() <= min(1.0, z["risk"] + sick * NEIGHBOR):
            z["pest"] = z["alert"] = True
            new += 1
            event(w, "plaga", f"Plaga en P{i + 1}" + (f" · {sick} vecina(s) con plaga" if sick else ""), plot=i)
    return new
