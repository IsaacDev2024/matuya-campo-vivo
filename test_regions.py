import tempfile
import unittest
from pathlib import Path
from threading import Thread
from time import monotonic, sleep

from campo.live import World


class RegionsTest(unittest.TestCase):
    def test_square(self):
        from campo.town import blocks, fields, ring

        self.assertEqual(len(set(blocks())), 108)
        for radius in range(6, 14):
            self.assertEqual(len(set(ring(radius))), 8 * radius - 4)
        for n in (282, 300, 304, 400):
            cells, r = fields(n)
            self.assertEqual(len(set(cells)), n)
            self.assertEqual(
                max(abs(x) for x, y in cells), max(abs(y) for x, y in cells)
            )
            self.assertTrue(all(max(abs(x), abs(y)) > 28 for x, y in cells))

    def test_upgrade_and_restart(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "world.json"
            old = World(path, population=50, regional=True)
            try:
                old.advance()
                before = old.request()
            finally:
                old.close()
            world = World(path, regional=True, expand=True)
            try:
                w = world.state
                self.assertEqual(
                    [len(w[k]) for k in ("farmers", "homes", "plots")], [300, 120, 270]
                )
                self.assertEqual(w["tick"], before["tick"])
                self.assertEqual(sum(h["rural"] for h in w["homes"]), 12)
                self.assertTrue(
                    all(
                        (max(abs(h["x"]), abs(h["y"])) > 28) == h["rural"]
                        for h in w["homes"]
                    )
                )
                addresses = [(z["x"], z["y"]) for z in w["plots"] + w["homes"]]
                self.assertEqual(len(set(addresses)), 390)
                self.assertEqual(len(w["regions"]), 1)
                for new, prev in zip(w["farmers"], before["farmers"]):
                    for key in ("cash", "home", "id", "visits", "titles"):
                        self.assertEqual(new[key], prev[key])
                    self.assertEqual(new["seen"][:45], prev["seen"])
                for new, prev in zip(w["plots"], before["plots"]):
                    self.assertEqual(new["owner"], prev["owner"])
                with self.assertRaises(ValueError):
                    world.edit(dict(op="add", plot=0))
                world.advance()
                self.assertTrue(
                    all(len(f["last"]) == 270 for f in world.state["farmers"])
                )
                world.edit(dict(op="remove", id=300))
            finally:
                world.close()
            world = World(path, regional=True, expand=True)
            try:
                self.assertEqual(len(world.state["farmers"]), 299)
                self.assertEqual(
                    addresses,
                    [
                        (z["x"], z["y"])
                        for z in world.state["plots"] + world.state["homes"]
                    ],
                )
                world.edit(dict(op="add", plot=269))
                world.state.update(paused=True, minute=1017)
                world.edit(dict(op="until", value=1020))
                t = Thread(target=world.run, daemon=True)
                t.start()
                deadline = monotonic() + 10
                while "jumpTo" in world.state and monotonic() < deadline:
                    sleep(0.1)
                world.stop.set()
                world.clock.changed.set()
                t.join(5)
                w = world.state
                self.assertNotIn("jumpTo", w)
                self.assertEqual(w["minute"], 1020)
                self.assertEqual(w["farmers"][-1]["district"], 5)
                self.assertTrue(all(h["receipt"] for h in w["homes"]))
            finally:
                world.close()


if __name__ == "__main__":
    unittest.main()
