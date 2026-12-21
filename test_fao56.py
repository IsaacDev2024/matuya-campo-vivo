"""Balance de agua FAO-56 y grados-día (opciones fao56 y gradosDia)."""

from unittest import TestCase

from campo.agro import Agronomy, FAO, kc_phase, assign_soils
from campo.evidence import stream


def plot(soil="franco", water=60):
    return dict(crop="corn", cycle=120, age=10, water=water, fertility=70, protection=5,
                pest=False, biomass=0.0, loss=0, growth=8, soil=soil)


class Water(TestCase):
    def test_sand_holds_less_water_than_loam(self):
        sand, loam = plot("arena"), plot("franco")
        for z in (sand, loam):
            Agronomy().day(z, dict(rain=0, et=4, fao56=True))
        self.assertLess(sand["taw"], loam["taw"])
        self.assertLess(sand["water"], loam["water"])

    def test_heavy_rain_drains_instead_of_overflowing(self):
        z = plot(water=95)
        Agronomy().day(z, dict(rain=80, et=3, fao56=True))
        self.assertEqual(z["water"], 100)
        self.assertGreater(z["drained"], 50)

    def test_water_stress_only_below_readily_available_water(self):
        wet, dry = plot(water=90), plot(water=15)
        for z in (wet, dry):
            Agronomy().day(z, dict(rain=0, et=4, fao56=True))
        self.assertGreater(wet["biomass"], 2 * dry["biomass"])

    def test_kc_rises_to_mid_season_and_falls_at_the_end(self):
        f = FAO["corn"]
        self.assertEqual(kc_phase(f, 5), 0.30)
        self.assertEqual(kc_phase(f, 60), 1.20)
        self.assertLess(kc_phase(f, 99), 0.5)

    def test_town_plots_get_a_fit_texture_once(self):
        w = dict(lab=dict(seed=2), plots=[dict(), dict(soil="arena")])
        assign_soils(w, stream)
        self.assertTrue(w["plots"][0]["soilFit"])
        self.assertEqual(w["plots"][1]["soil"], "arena")


class DegreeDays(TestCase):
    def test_hot_day_ages_the_crop_faster(self):
        hot, cool = plot(), plot()
        for _ in range(30):
            Agronomy().day(hot, dict(rain=4, et=4, temp=29.5, gdd=True))
            Agronomy().day(cool, dict(rain=4, et=4, temp=26.0, gdd=True))
        self.assertGreater(hot["age"], cool["age"])
        self.assertTrue(35 <= hot["age"] <= 45)


class Replant(TestCase):
    def test_degree_days_restart_after_harvest(self):
        z = plot()
        z.update(age=118, thermal=118.4, version=1, biomass=4000.0)
        Agronomy().harvest(z)
        Agronomy().day(z, dict(rain=4, et=4, temp=27.6, gdd=True))
        self.assertEqual(z["age"], 1)

    def test_stale_thermal_from_old_cycle_is_dropped(self):
        z = plot()
        z.update(age=0, thermal=147.4)
        Agronomy().day(z, dict(rain=4, et=4, temp=27.6, gdd=True))
        self.assertEqual(z["age"], 1)
