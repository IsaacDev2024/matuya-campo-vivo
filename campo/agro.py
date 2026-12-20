"""Balance diario de CropParcel.advanceDay, con clima sintético reproducible."""

import json
from pathlib import Path
from random import Random

from .selva import SOILS

PROFILES = json.loads(Path(__file__).with_name("crops.json").read_text())


UNFIT = 0.25  # rendimiento en suelo no apto (D)


def clamp(x, low=0, high=100):
    return min(high, max(low, x))


def weather(day):
    rng = Random(7819 + day)
    return dict(
        rain=round(rng.uniform(3, 20), 1) if rng.random() < 0.28 else 0,
        et=round(rng.uniform(3, 6), 1),
    )


class Agronomy:
    def plant(self, z, progress=0):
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
            "Sin cultivo"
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
        if not z["cycle"]:
            return
        profile = PROFILES[z["crop"]]
        z["age"] += 1
        # Textura (solo parcelas abiertas en la selva, campo/selva.py): la arena drena
        # rápido y la arcilla retiene. Índice relativo al suelo franco (0.18).
        soil = SOILS.get(z.get("soil"))
        keep = soil["ret"] / 0.18 if soil else 1
        z["water"] = clamp(
            z["water"] + 1.5 * (climate["rain"] * keep - climate["et"] * profile["kc"])
        )
        z["protection"] = max(0, z["protection"] - 1)
        if (
            not z["protection"]
            and not z["pest"]
            and z["water"] > 85
            and z["age"] % 15 == 0
        ):
            z["pest"] = z["alert"] = True
        potential = profile["yieldKg"] / z["cycle"]
        gain = (
            potential
            * clamp(z["water"] / 30, 0.1, 1)
            * clamp(z["fertility"] / 100, 0.4, 1.2)
        )
        if soil and not soil["fit"]:
            gain *= UNFIT  # el cultivo casi no prospera: arena seca o arcilla encharcada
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
