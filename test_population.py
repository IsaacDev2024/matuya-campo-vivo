"""Jornada aislada del piloto con BESA real."""

import tempfile
import unittest
from pathlib import Path
from time import perf_counter
from campo.live import World, initial


class PopulationTest(unittest.TestCase):
    def test_bounds(self):
        for n in (0, 51):
            with self.assertRaises(ValueError):
                initial(n)

    def test_water_and_sales(self):
        from campo import rural

        with tempfile.TemporaryDirectory() as tmp:
            world = World(Path(tmp) / "test.json", population=50, regional=True)
            try:
                for i in range(4):
                    world.request(dict(op="dry", plot=i))
                world.request(dict(op="canal", value=0))
                rural.prepare(world.state)
                self.assertTrue(all(z["blocked"] for z in world.state["plots"][:4]))
                world.request(dict(op="canal", value=6))
                world.state["rural"]["stored"] = 1
                for _ in range(200):
                    world.advance()
                w = world.state
                self.assertEqual(w["rural"]["used"], 1)
                self.assertEqual(w["rural"]["stored"], 0)
                world.request(dict(op="channel", group=0, value="association"))
                world.request(dict(op="channel", group=1, value="farm"))
                w["weather"]["rain"] = 0
                for g in w["society"]["groups"]:
                    g["stock"]["rice"] = 5000
                before = [g["cash"] for g in w["society"]["groups"]]
                needs = rural.pantry(w)
                world.society.close_market(w, needs)
                rural.settle(w, needs, before)
                for g, c, rate in zip(
                    w["society"]["groups"], w["rural"]["channels"], [0.12, 0.23]
                ):
                    self.assertAlmostEqual(c["fees"], rate * g["privateNet"])
                    self.assertGreater(c["fees"], 0)
                    self.assertAlmostEqual(c["net"], g["cash"])
                    self.assertGreater(c["loss"], 0)
            finally:
                world.close()

    def test_day(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "world.json"
            world = World(path, population=50, regional=True)
            try:
                with self.assertRaises(ValueError):
                    world.request({"op": "add", "plot": 0})
                self.assertEqual(len(world.state["society"]["links"]), 1225)
                self.assertEqual(len(world.state["plots"]), 45)
                self.assertEqual(
                    sum(bool(f["titles"]) for f in world.state["farmers"]), 18
                )
                self.assertEqual(sum(not z["owner"] for z in world.state["plots"]), 18)
                homes = world.state["homes"]
                self.assertEqual(len(homes), 20)
                self.assertEqual(sum(len(h["relatives"]) for h in homes), 25)
                self.assertEqual(len({i for h in homes for i in h["members"]}), 50)
                world.request(dict(op="care", value=True))
                start = perf_counter()
                for step in range(1440):
                    world.advance()
                    farmers = world.state["farmers"]
                    if step in (119, 239, 599, 1439):
                        visits = [f["visits"] for f in farmers]
                        print(
                            step + 1,
                            "min",
                            sum(v > 0 for v in visits),
                            "con visitas",
                            min(visits),
                            max(visits),
                            round(perf_counter() - start, 2),
                            "s",
                            flush=True,
                        )
                    if step == 479:
                        self.assertEqual(world.state["land"]["wages"], 72)
                        self.assertEqual(
                            sum(f["cash"] for f in farmers),
                            18 * 80 + 32 * 8 + world.state["care"]["paid"],
                        )
                        self.assertEqual(
                            len({f["employer"] for f in farmers if f["employer"]}), 18
                        )
                    if step == 599:
                        self.assertGreater(world.state["rural"]["domestic"], 0)
                        for h in world.state["homes"]:
                            food = h["food"]
                            self.assertAlmostEqual(
                                food["need"],
                                food["garden"] + food["received"] + food["missing"],
                            )
                        self.assertTrue(all(visits))
                    if step == 780:
                        care = world.state["care"]
                        self.assertGreater(care["paid"], 0)
                        self.assertEqual(
                            care["minutes"], sum(f["careTotal"] for f in farmers)
                        )
                        self.assertTrue(
                            all(
                                f["x"] == f["homeX"] and f["y"] == f["homeY"]
                                for f in farmers
                            )
                        )
                        print("care", care, flush=True)
                        self.assertTrue(
                            all(f["action"] == "Durmiendo" for f in farmers)
                        )
                self.assertTrue(
                    all(
                        h["yesterday"]["served"] <= h["target"]
                        for h in world.state["homes"]
                    )
                )
                self.assertEqual(
                    sum(
                        sum(c["votes"].values())
                        for c in world.state["rural"]["channels"]
                    ),
                    20,
                )
                self.assertEqual(len(farmers), 50)
                self.assertTrue(all(f["sleepMinutes"] == 480 for f in farmers))
            finally:
                world.close()
            restored = World(path, population=2)
            try:
                self.assertEqual(len(restored.state["farmers"]), 50)
                self.assertEqual(restored.state["tick"], 1440)
                restored.request(dict(op="title", plot=0, value=50))
                restored.advance()
                self.assertEqual(restored.state["farmers"][-1]["titles"], 1)
                restored.request(dict(op="remove", id=50))
                self.assertEqual(restored.state["plots"][0]["owner"], 0)
                restored.advance()
            finally:
                restored.close()


if __name__ == "__main__":
    unittest.main()
