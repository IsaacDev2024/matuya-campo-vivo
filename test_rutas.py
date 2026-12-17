import unittest
from campo import transporte, turnos, empresas, trading
import test_empresas


class Logistics(unittest.TestCase):
    def setUp(self):
        case = test_empresas.Firms()
        case.setUp()
        self.w, self.b, self.f, self.by = case.w, case.b, case.f, case.by
        self.w["lab"]["flags"].update(vehicles=True, coordination=True)
        self.w["minute"] = 1020
        for a in self.by.values():
            a.update(x=a["home"], y=0)

    def test_route(self):
        s = self.w["shop"]
        s["truck"] = 250
        for t, status in [
            (890, "En bodega"),
            (970, "Hacia la plaza"),
            (1020, "En plaza"),
            (1090, "Regresando"),
            (1200, "En bodega"),
        ]:
            self.w["minute"] = t
            transporte.advance(self.w)
            self.assertEqual([v["status"] for v in s["fleet"]], [status] * 2)
            self.assertEqual(transporte.capacity(self.w), 250 if t == 1020 else 0)
            if t == 1020:
                transporte.unload(self.w, 180)
                transporte.unload(self.w, 180)
                self.assertEqual([v["kg"] for v in s["fleet"]], [100, 80])
        self.w.update(day=2, minute=10)
        transporte.advance(self.w)
        self.assertEqual(s["fleet"][0]["trips"], 1)
        self.assertEqual(s["fleet"][0]["kg"], 0)
        self.assertLess(s["fleet"][0]["condition"], 100)
        self.w["lab"]["flags"]["vehicles"] = False
        transporte.advance(self.w)
        self.assertNotIn("fleet", s)
        self.assertEqual(transporte.capacity(self.w), 250)

    def test_weather_and_manifest(self):
        self.f["minutes"] = 60
        self.w["weather"]["rain"] = 20
        m = trading.Exchange(self.w)
        m.open()
        m.gap = 0
        m.ship(200)
        v = self.w["shop"]["fleet"][0]
        self.assertAlmostEqual(v["kg"], 6)
        self.assertAlmostEqual(
            v["kg"],
            sum(row[3] for row in m.ledger if row[0] == "imports") + self.f["bought"],
        )

    def test_relay(self):
        self.by["C2"]["careDuty"] = True
        self.b["reserves"] = {"C3": 0.7}
        self.w["minute"] = 805
        empresas.prepare(self.w, self.by)
        self.assertEqual(self.f["relieved"], "C2")
        self.assertEqual(self.f["worker"], "C3")
        self.assertEqual(self.by["C3"]["assignment"], empresas.ACTION)
        self.assertFalse(self.b["reserves"])
        self.by["C3"]["action"] = empresas.ACTION
        empresas.observe(self.w)
        self.w["minute"] = 900
        empresas.observe(self.w)
        self.assertGreater(self.by["C3"]["earnings"], 0)
        self.assertEqual(self.by["C2"]["earnings"], 0)
        self.assertEqual(self.f["outcome"], "Cooperación")
        self.assertAlmostEqual(self.f["trust"], 0.5017)

    def test_protection_and_trust(self):
        self.f["delays"] = {"Cuidados": 120}

        def close(day):
            self.w.update(day=day, minute=900)
            turnos.finish(self.w, self.f, self.by, empresas.log)

        close(1)
        self.assertNotIn("reliability", self.w["lab"]["socialBook"]["people"]["C2"])
        self.f["delays"] = {"Otra actividad": 120}
        close(2)
        self.assertLess(self.f["trust"], 0.5)
        score = turnos.reputation(self.w, "C1", "C2")
        self.f["minutes"] = 60
        close(3)
        self.assertEqual(self.f["outcome"], "Reconciliación")
        self.assertGreater(turnos.reputation(self.w, "C1", "C2"), score)
        close(3)
        self.assertEqual(self.f["reliability"], 0.52)
