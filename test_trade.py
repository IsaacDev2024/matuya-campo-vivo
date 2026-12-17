"""Pruebas reproducibles de inventario, caja y persistencia regional."""

import csv
import io
import tempfile
import unittest
from pathlib import Path

from campo import trading
from campo.history import History
from campo.live import World


class Buyers(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "test.json"
        self.world = World(self.path, regional=True, population=50)
        self.addCleanup(self.world.close)
        self.world.history = History(self.path.with_suffix(".sqlite"))
        w = self.world.state
        w.update(minute=1019, weather={"rain": 0, "et": 4})
        for g in w["society"]["groups"]:
            g["stock"]["corn"] = 0

    def close_market(self):
        self.world.advance()
        w = self.world.state
        s = w["shop"]
        q = s["summary"]
        self.assertAlmostEqual(
            q["opening"]
            + q["retail"]
            + q["exports"]
            - q["imports"]
            - q["family"]
            - q["village"],
            s["cash"],
        )
        self.assertGreaterEqual(s["cash"], -1e-7)
        for v in s["flows"].values():
            self.assertAlmostEqual(
                v["opening"]
                - v["loss"]
                + v["imports"]
                + v["family"]
                + v["village"]
                - v["retail"]
                - v["exports"],
                v["closing"],
            )
            self.assertGreaterEqual(v["closing"], -1e-7)
        for h in w["homes"]:
            f, r = h["food"], h["receipt"]
            self.assertAlmostEqual(
                f["need"],
                f["garden"] + f["community"] + f["own"] + r["purchased"] + f["missing"],
            )
            self.assertAlmostEqual(f["missing"], r["unavailable"] + r["unaffordable"])
        self.assertTrue(all(a["cash"] >= 0 for a in w["farmers"]))
        self.assertIsNone(self.world.history.error)
        return w

    def test_trade(self):
        w = self.world.state
        z = next(z for z in w["plots"] if z["owner"])
        z["crop"] = "rice"
        self.assertEqual(trading.harvest(w, z, 1200), 900)
        self.assertAlmostEqual(sum(h["pantry"]["rice"] for h in w["homes"]), 300)
        w = self.close_market()
        s = w["shop"]
        self.assertGreater(s["summary"]["family"], 0)
        self.assertGreater(s["summary"]["exports"], 0)
        for k in trading.EXTRAS:
            self.assertGreater(s["flows"][k]["imports"], 0)
            self.assertGreater(s["flows"][k]["retail"], 0)
        self.assertAlmostEqual(
            sum(h["receipt"]["spent"] for h in w["homes"]), s["summary"]["retail"]
        )
        for key, n in (
            ("caja", 1),
            ("mercado", 8),
            ("canastas", 20),
            ("transacciones", None),
        ):
            rows = list(
                csv.reader(io.StringIO("".join(self.world.history.export(key, 1, 1))))
            )
            if n:
                self.assertEqual(len(rows), n + 1)
            else:
                self.assertGreater(len(rows), 20)
        self.assertEqual(trading.Exchange(w).close([0, 0]), [])
        self.world.save()
        restored = World(self.path, regional=True)
        try:
            self.assertEqual(restored.state["shop"]["cash"], s["cash"])
        finally:
            restored.close()

    def test_shortage(self):
        self.world.request(dict(op="shop", setting="truck", value=0))
        w = self.close_market()
        self.assertEqual(w["shop"]["summary"]["imports"], 0)
        self.assertTrue(all(h["receipt"]["unavailable"] > 0 for h in w["homes"]))

    def test_income(self):
        for a in self.world.state["farmers"]:
            a["cash"] = 0
        w = self.close_market()
        self.assertEqual(w["shop"]["summary"]["retail"], 0)
        self.assertTrue(all(h["receipt"]["unaffordable"] > 0 for h in w["homes"]))

    def test_local_first(self):
        self.world.state["society"]["groups"][1]["stock"]["beans"] = 3000
        w = self.close_market()
        self.assertGreater(w["shop"]["summary"]["village"], 0)
        self.assertEqual(w["shop"]["flows"]["corn"]["imports"], 0)


if __name__ == "__main__":
    unittest.main()
