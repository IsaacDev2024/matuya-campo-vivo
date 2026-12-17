import tempfile
import unittest
from pathlib import Path
from campo.live import World


class EstateTests(unittest.TestCase):
    def test_stress_and_recovery(self):
        from campo.history import History

        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "world.json"
            world = World(path, population=50, regional=True, expand=True)
            try:
                w = world.state
                a = w["farmers"][0]
                a.update(
                    stress=84,
                    energy=25,
                    hunger=97,
                    cash=100,
                    x=a["homeX"],
                    y=a["homeY"],
                )
                w["land"]["investors"] = [a["id"]]
                w["minute"] = 354
                world.advance()
                f = world.state["farmers"][0]
                stress = f["stress"]
                self.assertEqual(f["emotion"], "Preocupación")
                self.assertEqual(world.state["land"]["construction"], 0)
                self.assertTrue(0 < stress < 100)
            finally:
                world.close()
            world = World(path, regional=True, expand=True)
            try:
                world.history = History(path.with_suffix(".sqlite"))
                self.assertEqual(world.state["farmers"][0]["stress"], stress)
                world.state["minute"] = 1260
                for _ in range(12):
                    world.advance()
                self.assertLess(world.state["farmers"][0]["stress"], stress)
                world.state["minute"] = 1079
                world.advance()
                self.assertEqual(
                    world.history.db.execute(
                        "select count(*) from emociones"
                    ).fetchone()[0],
                    300,
                )
            finally:
                world.close()

    def test_market(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "world.json"
            world = World(path, population=50, regional=True, expand=True)
            try:
                w = world.state
                book = w["land"]
                a, b = w["farmers"][:2]
                i = next(i for i, p in enumerate(w["plots"]) if not p["owner"])
                z = w["plots"][i]
                g = w["society"]["groups"][z["community"]]

                def change(op, person, **extra):
                    world.edit(
                        dict(
                            op=op,
                            id=person["id"],
                            plot=i,
                            revision=book["revision"],
                            **extra,
                        )
                    )

                a["cash"] = 0
                with self.assertRaises(ValueError):
                    change("buy", a)
                with self.assertRaises(ValueError):
                    world.edit(dict(op="title", plot=i, value=a["id"]))
                start = a["titles"]
                income = g["cash"]
                change("fund", a, amount=50)
                change("buy", a)
                self.assertEqual(a["titles"], start + 1)
                with self.assertRaises(ValueError):
                    change("fence", b)
                change("fence", a)
                with self.assertRaises(ValueError):
                    change("fence", a)
                self.assertEqual(g["cash"], income + 40)
                self.assertEqual(a["cash"], 10)
                with self.assertRaises(ValueError):
                    change("buy", b)
                change("list", a)
                change("fund", b, amount=50)
                change("buy", b)
                self.assertEqual(a["cash"], 50)
                self.assertEqual(a["titles"], start)
                self.assertEqual(z["owner"], b["id"])
                self.assertTrue(z["fenced"])
                self.assertFalse(z["listed"])
                with self.assertRaises(ValueError):
                    world.edit(dict(op="fund", id=a["id"], revision=0, amount=10))
                change("invest", b, value=True)
                w["minute"] = 354
                world.advance()
                self.assertEqual(world.state["land"]["construction"], 16)
            finally:
                world.close()
            world = World(path, regional=True, expand=True)
            try:
                self.assertTrue(world.state["plots"][i]["fenced"])
                self.assertEqual(world.state["land"]["issued"], 100)
                f = next(f for f in world.state["farmers"] if not f["titles"])
                f["cash"] = 60
                world.state["land"]["investors"] = [f["id"]]
                world.state["minute"] = 354
                world.advance()
                self.assertTrue(
                    any(z["owner"] == f["id"] for z in world.state["plots"])
                )
            finally:
                world.close()


if __name__ == "__main__":
    unittest.main()
