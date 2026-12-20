"""Clima de la tesis (WellProdSim, María La Baja)."""

from unittest import TestCase

from campo import clima


def world(day):
    return dict(day=day, lab=dict(seed=5, flags=dict(clima=True, drought=False)))


class Weather(TestCase):
    def test_year_types_follow_the_thesis_sequence(self):
        self.assertEqual(clima.kind(1), "normal")  # 2025
        self.assertEqual(clima.kind(366), "húmedo")  # 2026
        self.assertEqual(clima.kind(731), "seco")  # 2027
        self.assertEqual(clima.kind(1 + 365 * 11 + 150), "húmedo")  # 2036 vuelve a 2022

    def test_daily_values_stay_within_monthly_ranges(self):
        for day in range(1, 366, 7):
            w = clima.weather(world(day))
            m = (day - 1) * 12 // 365
            self.assertTrue(3.1 <= w["et"] <= 4.3)
            self.assertTrue(26.7 <= w["temp"] <= 28.5)
            self.assertTrue(4.1 <= w["rad"] <= 8.4)
            self.assertGreaterEqual(w["rain"], 0)

    def test_dry_year_scales_the_station_rain(self):
        from campo.evidence import climate
        day = 731 + 150
        w = world(day)
        base = climate(w)["rain"]
        self.assertAlmostEqual(clima.weather(w)["rain"], round(base * 0.95, 2), places=2)

    def test_et0_is_seasonal(self):
        jan = sum(clima.weather(world(d))["et"] for d in range(1, 31)) / 30
        nov = sum(clima.weather(world(d))["et"] for d in range(305, 335)) / 30
        self.assertGreater(jan, nov + 0.4)
