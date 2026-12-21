"""Detalles de cultivo de la tesis: lluvia generada, Ångström, p ajustada, biomasa absoluta, yuca."""

import calendar
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from campo import clima, agro, yuca, capacitacion


def world(**flags):
    on = dict(clima=True, drought=False)
    on.update(flags)
    return dict(day=1, lab=dict(seed=381, flags=on))


class Lluvia(unittest.TestCase):
    def test_generator_keeps_the_monthly_mean(self):
        # Muchos sorteos por mes con el generador mismo (20.000 días, año normal): el total esperado
        # del mes es días × p × monto medio = total de la tesis.
        w = world(lluviaTesis=True)
        n = 20_000
        for m in range(12):
            days = calendar.monthrange(2025, m + 1)[1]
            draws = []
            for d in range(n):
                draws.append(clima.rain(dict(w, day=d + 1), m, "normal"))
            mean = sum(draws) / n * days
            self.assertAlmostEqual(mean / clima.RAIN_MONTH[m], 1, delta=0.1, msg=m)
            wet = sum(x > 0 for x in draws) / n
            p = min(clima.WET_MAX, max(clima.WET_MIN, clima.WET_MAX * clima.RAIN_MONTH[m] / max(clima.RAIN_MONTH)))
            self.assertAlmostEqual(wet, p, delta=0.012)
        self.assertEqual(p, 0.55 * 94.28 / 251.9)  # diciembre, dentro de los límites

    def test_off_uses_the_station_series(self):
        w = world()
        w["lab"]["flags"]["drought"] = False
        a = clima.weather(w)
        self.assertEqual(a["rain"], round(clima.station(w)["rain"] * clima.RAIN[clima.kind(1)], 2))


class Radiacion(unittest.TestCase):
    def test_extraterrestrial_at_ten_north(self):
        # FAO-56 tabla 2.6, 10° N: enero ≈ 32,8 y junio ≈ 37,0 MJ m⁻² d⁻¹; N entre 11,5 y 12,6 h.
        ra, n = clima.extraterrestrial(15)
        self.assertAlmostEqual(ra, 32.8, delta=1.2)
        self.assertTrue(11.3 < n < 11.7)
        ra, n = clima.extraterrestrial(166)
        self.assertAlmostEqual(ra, 37.0, delta=1.0)
        self.assertTrue(12.4 < n < 12.7)

    def test_angstrom_replaces_sunshine_hours(self):
        w = world(angstrom=True)
        out = clima.weather(w)
        self.assertEqual(out["rad"], out["rs"])
        self.assertTrue(15 < out["rs"] < 21)
        self.assertAlmostEqual(out["radMean"], clima.RS_MEAN, places=2)
        out = clima.weather(world())
        self.assertLess(out["rad"], 9)  # horas de sol
        self.assertNotIn("radMean", out)


class Agotamiento(unittest.TestCase):
    def plot(self):
        return dict(crop="corn", water=60.0, growth=50)

    def test_p_adjusted_by_demand(self):
        soil = agro.SOILS[agro.DEFAULT_SOIL]
        f = agro.FAO["corn"]
        taw = 1000 * (soil["fc"] - soil["wp"]) * f["zr"]
        # Con ETc = 1,2 × 6 = 7,2 mm, p = 0,55 + 0,04 (5 − 7,2) = 0,462: hay estrés antes.
        dr = taw * 0.5  # agotamiento justo entre la RAW tabulada y la ajustada
        z = self.plot()
        z["water"] = 100 * (1 - dr / taw)
        # La lluvia repone justo lo que el cultivo gasta: el agotamiento no cambia en el día.
        ks = agro.fao_balance(dict(z), None, dict(rain=7.2, et=6.0), soil)
        self.assertEqual(ks, 1.0)
        ks = agro.fao_balance(dict(z), None, dict(rain=7.2, et=6.0, pAjustada=True), soil)
        self.assertLess(ks, 1.0)


class Biomasa(unittest.TestCase):
    def test_absolute_gain_and_harvest_by_training_level(self):
        z = dict(crop="rice", cycle=135, age=60, growth=44, water=90.0, fertility=75.0, biomass=0.0,
                 protection=5, pest=False, loss=0.0)
        agro.Agronomy().day(z, dict(rain=5, et=4, rs=17.0, biomasaTesis=True))
        kc = agro.kc_phase(agro.FAO["rice"], 44)
        self.assertAlmostEqual(z["biomass"], agro.RUE * agro.AGB_CONVERSION * kc * 17.0, places=6)
        w = dict(lab=dict(flags=dict(biomasaTesis=True), people={}), farmers=[])
        self.assertAlmostEqual(capacitacion.harvest(w, dict(owner=0), 1000), 400)  # nivel 0,4 del código

    def test_rice_cycle_order_of_magnitude(self):
        # Señal para el modelador: con agua ideal, ~3.200 kg por parcela con nivel 0,4, frente a los
        # 5.000 de Matuya; con el nivel 0,1 de la configuración de la tesis, ~800 kg.
        z = dict(crop="rice", cycle=135, age=0, growth=0, water=90.0, fertility=75.0, biomass=0.0,
                 protection=999, pest=False, loss=0.0)
        a = agro.Agronomy()
        for d in range(135):
            a.day(z, dict(rain=8, et=4, rs=clima.RS_MEAN, biomasaTesis=True))
            z["water"] = 90.0
        self.assertTrue(2500 < z["biomass"] * 0.4 < 4000, z["biomass"])


class Yuca(unittest.TestCase):
    def test_registers_and_fills_every_store(self):
        self.addCleanup(yuca.unregister)
        from campo.agro import PROFILES
        from campo.society import BASE
        w = dict(homes=[dict(pantry=dict(corn=1.0))], society=dict(groups=[dict(stock=dict(rice=2.0))],
                 market=dict(prices=dict(rice=2.5)), state=dict(stock={})), shop=dict(stock={}, prices={}))
        yuca.ensure(w)
        self.assertIn("cassava", PROFILES)
        self.assertAlmostEqual(BASE["cassava"], round(BASE["rice"] * 1000 / 1100, 2))
        self.assertEqual(w["homes"][0]["pantry"]["cassava"], 0.0)
        self.assertEqual(w["society"]["groups"][0]["stock"]["cassava"], 0.0)
        self.assertEqual(w["society"]["state"]["stock"]["cassava"], 0.0)
        self.assertIn("cassava", w["shop"]["prices"])
        self.assertIn("cassava", agro.FAO)


class Mundo(unittest.TestCase):
    def test_world_runs_with_every_crop_option(self):
        self.addCleanup(yuca.unregister)
        from campo.live import World
        from campo.history import History
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "world.json"
        obj = World(path, population=50, regional=True, expand=True, realism=True)
        self.addCleanup(obj.close)
        obj.history = History(path.with_suffix(".sqlite"))
        f = obj.state["lab"]["flags"]
        for k in ("clima", "fao56", "radiacion", "lluviaTesis", "angstrom", "pAjustada", "yuca", "metasTesis",
                  "ebdi", "sinMagia"):
            f[k] = True
        z = obj.state["plots"][0]
        obj.state["minute"] = 1439
        for _ in range(3):
            obj.advance(False)
        self.assertTrue(obj.state.get("yucaReady"))
        self.assertTrue(all("cassava" in h["pantry"] for h in obj.state["homes"]))
        z.update(crop="cassava")
        agro.Agronomy().plant(z)
        obj.state["minute"] = 1430
        for _ in range(30):
            obj.advance(False)
        self.assertEqual(z["crop"], "cassava")
        self.assertIn("rs", obj.state["weather"])


if __name__ == "__main__":
    unittest.main()
