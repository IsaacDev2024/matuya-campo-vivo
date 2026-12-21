"""Balance diario de CropParcel.advanceDay, con clima sintético reproducible."""

import json
from pathlib import Path
from random import Random

from .selva import SOILS

PROFILES = json.loads(Path(__file__).with_name("crops.json").read_text())


UNFIT = 0.25  # rendimiento en suelo no apto (D)

# FAO-56 (Allen et al., 1998), tablas 12 y 22, como en WellProdSim (CropCell, CropLayer).
# zr: profundidad de raíz (m); p: fracción de agotamiento sin estrés; kc por fase.
# El ñame no está en FAO-56: valores de raíces y tubérculos tropicales (D).
FAO = {
    "corn": dict(zr=1.0, p=0.55, kc=(0.30, 1.20, 0.35), base=10),
    "rice": dict(zr=0.5, p=0.20, kc=(1.05, 1.20, 0.90), base=10),
    "beans": dict(zr=0.6, p=0.45, kc=(0.40, 1.15, 0.35), base=10),
    "banana": dict(zr=0.5, p=0.35, kc=(0.50, 1.10, 1.00), base=14),
    "yam": dict(zr=0.6, p=0.50, kc=(0.50, 1.10, 0.95), base=10),
}
FIT_SOILS = ("franco arenoso", "franco", "franco limoso", "limo", "franco arcillo-limoso")
DEFAULT_SOIL = "franco"
MEAN_TEMP = 27.6  # media anual de María La Baja (clima.TEMP)
RAD_MEAN = 5.64  # media anual de la radiación de María La Baja (clima.RAD)
PREP_STAGE = "Preparando terreno"
FLOOD_MM = 40.0  # mm de exceso en un día que encharcan (D)
FLOOD_LOSS = 0.03  # fracción de biomasa perdida por día encharcado; ×1,5 en suelos que retienen (D)


def kc_mean(f):
    return sum(kc_phase(f, g + 0.5) for g in range(100)) / 100


def assign_soils(w, stream):
    """Parcelas del pueblo sin textura: se sortea una apta (ya se cultivan). Una sola vez."""
    for i, z in enumerate(w["plots"]):
        if "soil" not in z:
            z["soil"] = stream(w, "suelo-parcela", i).choice(FIT_SOILS)
            z["soilFit"] = True


def kc_phase(f, growth):
    """Kc por fase FAO-56: inicial hasta 15 %, sube hasta 40 %, medio hasta 80 %, baja al final."""
    ini, mid, end = f["kc"]
    g = growth / 100
    if g < 0.15:
        return ini
    if g < 0.40:
        return ini + (mid - ini) * (g - 0.15) / 0.25
    if g < 0.80:
        return mid
    return mid + (end - mid) * min(1, (g - 0.80) / 0.20)


def fao_balance(z, profile, climate, soil):
    """Agotamiento de la zona de raíces (Dr) con TAW y RAW de la textura. Devuelve Ks.
    z["water"] sigue siendo el porcentaje de agua disponible: 100 · (1 − Dr/TAW)."""
    f = FAO[z["crop"]]
    s = soil or SOILS[DEFAULT_SOIL]
    taw = 1000 * (s["fc"] - s["wp"]) * f["zr"]
    raw = f["p"] * taw
    dr = taw * (1 - z["water"] / 100)
    ks = 1.0 if dr <= raw else max(0.0, (taw - dr) / (taw - raw))
    etc = kc_phase(f, z.get("growth", 0)) * climate["et"] * ks
    dr = dr - climate["rain"] + etc
    z["drained"] = round(max(0.0, -dr), 2)  # lo que sobra percola fuera de la raíz
    dr = min(taw, max(0.0, dr))
    z["water"] = round(100 * (1 - dr / taw), 3)
    z["taw"] = round(taw, 1)
    return 1.0 if dr <= raw else max(0.0, (taw - dr) / (taw - raw))


def clamp(x, low=0, high=100):
    return min(high, max(low, x))


def weather(day):
    rng = Random(7819 + day)
    return dict(
        rain=round(rng.uniform(3, 20), 1) if rng.random() < 0.28 else 0,
        et=round(rng.uniform(3, 6), 1),
    )


def clear_cycle(z):
    """El suelo y las existencias de la parcela sobreviven a un cambio de uso."""
    for key in ("thermal", "drained", "taw", "flooded", "prep", "prepared"):
        z.pop(key, None)


class Agronomy:
    def plant(self, z, progress=0):
        clear_cycle(z)
        profile = PROFILES.get(z["crop"])
        cycle = profile["days"] if profile else 0
        age = round(cycle * progress / 100)
        z.setdefault("fertility", 75.0)
        z.update(
            age=age,
            cycle=cycle,
            biomass=(
                profile["yieldKg"] * age / cycle * z["fertility"] / 100
                if profile
                else 0
            ),
            pest=False,
            protection=0,
            urgent=False,
            loss=0,
        )
        self.stage(z)

    def stage(self, z):
        g = min(100, 100 * z["age"] / z["cycle"]) if z["cycle"] else 0
        z["growth"] = g
        z["stage"] = (
            PREP_STAGE
            if z.get("prep") and z["cycle"]
            else "Sin cultivo"
            if not z["cycle"]
            else "Germinación"
            if g < 15
            else "Desarrollo vegetativo"
            if g < 50
            else "Formación de rendimiento"
            if g < 85
            else "Maduración"
            if g < 100
            else "Lista para cosecha"
        )
        z["dry"] = bool(z["cycle"]) and z["water"] < 30

    def day(self, z, climate):
        # Solo el balance de HOY puede causar una pérdida por anegamiento.
        z.pop("drained", None)
        z.pop("taw", None)
        if not z["cycle"]:
            return
        if z.get("prep", 0) > 0:
            # Sin preparar no se siembra (preparacion.py): el cultivo aún no corre.
            z["stage"] = PREP_STAGE
            return
        profile = PROFILES[z["crop"]]
        f = FAO.get(z["crop"])
        if climate.get("gdd") and f and "temp" in climate:
            # Grados-día: un día a la temperatura media de la zona vale un día de edad.
            if z.get("thermal", z["age"]) - z["age"] >= 2:
                z["thermal"] = z["age"]  # acumulado de un ciclo anterior
            z["thermal"] = z.get("thermal", z["age"]) + max(0, climate["temp"] - f["base"]) / (MEAN_TEMP - f["base"])
            z["age"] = int(z["thermal"])
        else:
            z.pop("thermal", None)
            z["age"] += 1
        soil = SOILS.get(z.get("soil"))
        ks = None
        if climate.get("fao56") and f:
            ks = fao_balance(z, profile, climate, soil)
        else:
            # Textura (solo parcelas abiertas en la selva, campo/selva.py): la arena drena
            # rápido y la arcilla retiene. Índice relativo al suelo franco (0.18).
            keep = soil["ret"] / 0.18 if soil else 1
            z["water"] = clamp(
                z["water"] + 1.5 * (climate["rain"] * keep - climate["et"] * profile["kc"])
            )
        z["protection"] = max(0, z["protection"] - 1)
        if (
            not climate.get("contagio")
            and not z["protection"]
            and not z["pest"]
            and z["water"] > 85
            and z["age"] % 15 == 0
        ):
            z["pest"] = z["alert"] = True
        potential = profile["yieldKg"] / z["cycle"]
        gain = (
            potential
            * (max(0.1, ks) if ks is not None else clamp(z["water"] / 30, 0.1, 1))
            * clamp(z["fertility"] / 100, 0.4, 1.2)
        )
        if climate.get("radiacion") and f and "rad" in climate:
            # WellProdSim (CropLayer): biomasa ∝ RUE · (ETc/ET0) · radiación. Relativo a la
            # media del ciclo, para conservar el rendimiento de referencia de crops.json.
            gain *= climate["rad"] / RAD_MEAN * kc_phase(f, z.get("growth", 0)) / kc_mean(f)
        if soil and not soil["fit"]:
            gain *= UNFIT  # el cultivo casi no prospera: arena seca o arcilla encharcada
        if climate.get("anegamiento") and z.get("drained", 0) > FLOOD_MM and z["crop"] != "rice":
            # Exceso que no cabe en la raíz: suelo encharcado, raíces sin aire (D).
            # El arroz se cultiva inundado y no sufre.
            hit = z["biomass"] * FLOOD_LOSS * (1.5 if soil and soil["ret"] >= 0.2 else 1)
            z["biomass"] -= hit
            z["loss"] += hit
            z["flooded"] = z.get("flooded", 0) + 1
        z["biomass"] += gain * (0.7 if z["pest"] else 1)
        z["loss"] += gain * 0.3 if z["pest"] else 0
        z["fertility"] = clamp(z["fertility"] - 0.05, 20, 100)
        self.stage(z)

    def harvest(self, z):
        kg = z["biomass"]
        z["fertility"] = clamp(z["fertility"] - 5, 20, 100)
        z["version"] += 1
        self.plant(z)
        return kg
