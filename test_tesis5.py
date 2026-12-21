"""Perturbaciones de orden público, noticias y criminalidad; capacitación (tesis)."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from campo import perturbaciones as pert, capacitacion as cap, metasbdi
from campo.credito import um


def world(**flags):
    on = dict(perturbaciones=True, capacitacion=True, metasTesis=True, ebdi=True, apreciacion=True,
              indicesTesis=True)
    on.update(flags)
    homes = [dict(id=1, members=[1], relatives=[], pantry={}, health=100.0),
             dict(id=2, members=[2], relatives=[], pantry={}, health=100.0)]
    farmers = [dict(id=1, uid="C1", home=1, cash=0.0), dict(id=2, uid="C2", home=2, cash=50.0)]
    return dict(day=10, minute=360, tick=1, homes=homes, farmers=farmers,
                plots=[dict(owner=1, tenant=0, water=32.0), dict(owner=2, tenant=0, water=32.0)],
                lab=dict(seed=381, flags=on, outbox=[], events=[], counts={},
                         people={"1": dict(skill=0.9, contacts=[2]), "2": dict(skill=0.1, contacts=[1])},
                         risk=dict(settings=dict(emotion=70, variability=25)),
                         socialBook=dict(people={u: dict(axes=(0.0, 0.0, 0.0)) for u in ("C1", "C2")})))


class Criminalidad(unittest.TestCase):
    def test_about_three_percent_of_households(self):
        w = world()
        n = sum(pert.criminal(w, h) for h in range(1, 5001))
        self.assertTrue(100 <= n <= 200, n)

    def test_theft_moves_real_money_from_a_known_household(self):
        w = world()
        before = w["farmers"][0]["cash"] + w["farmers"][1]["cash"]
        value = pert.steal(w, w["farmers"][0], 2)
        self.assertIn(round(value, 4), (round(um(65_000), 4), round(um(130_000), 4)))
        self.assertAlmostEqual(w["farmers"][0]["cash"] + w["farmers"][1]["cash"], before)  # sin magia
        book = w["lab"]["socialBook"]["people"]
        self.assertLess(book["C2"]["axes"][1], 0)  # la víctima se siente insegura
        robo = [e for e in w["lab"]["events"] if e.get("kind") == "robo"] or w["lab"]["outbox"]
        self.assertTrue(robo)

    def test_theft_is_capped_by_what_the_victim_has(self):
        w = world()
        w["farmers"][1]["cash"] = 1.0
        self.assertAlmostEqual(pert.steal(w, w["farmers"][0], 2), 1.0)
        self.assertEqual(pert.steal(w, w["farmers"][0], 2), 0.0)

    def test_criminal_household_steals_instead_of_asking(self):
        w = world()
        home = next(h for h in range(1, 500) if pert.criminal(w, h))
        w["homes"].append(dict(id=home, members=[3], relatives=[], pantry={}))
        while len(w["homes"]) < home:
            w["homes"].insert(-1, dict(id=len(w["homes"]), members=[], relatives=[], pantry={}))
        for i, h in enumerate(w["homes"]):
            h["id"] = i + 1
        a = dict(id=3, uid="C3", home=home, cash=0.0)
        w["farmers"].append(a)
        w["lab"]["socialBook"]["people"]["C3"] = dict(axes=(0.0, 0.0, 0.0))
        metasbdi.execute(w, a, dict(minutes=10), dict(id="SearchForHelpAndNecessityGoal", peer=2))
        self.assertGreater(a["cash"], 0)
        self.assertNotIn("asked", w["homes"][1])


class Noticias(unittest.TestCase):
    def test_only_listeners_hear_then_their_contacts(self):
        w = world()
        s = pert.state(w)
        s["active"] = dict(day=10, kind="orden público", heard=[])
        w["lab"]["socialBook"]["people"]["C1"]["intention"] = dict(day=10, selected="FindNewsGoal", done=5)
        w["minute"] = 1080
        pert.day(w)
        self.assertEqual(s["active"]["heard"], ["C1"])
        self.assertLess(w["lab"]["socialBook"]["people"]["C1"]["axes"][1], 0)
        self.assertEqual(w["lab"]["socialBook"]["people"]["C2"]["axes"], (0.0, 0.0, 0.0))
        w["day"] = 11
        pert.day(w)
        self.assertEqual(s["active"]["heard"], ["C1", "C2"])

    def test_daily_probability(self):
        w = world()
        days = 0
        for d in range(1, 3001):
            w.update(day=d, minute=360)
            pert.state(w)["active"] = None
            pert.day(w)
            days += bool(pert.state(w)["active"])
        self.assertTrue(10 <= days <= 55, days)


class Capacitacion(unittest.TestCase):
    def test_level_scales_harvest_around_the_average(self):
        w = world()
        self.assertAlmostEqual(cap.level(w, w["plots"][0]), 0.1 + 0.3 * 0.9)
        self.assertAlmostEqual(cap.harvest(w, w["plots"][0], 1000), 1000 * 0.37 / 0.25)
        self.assertAlmostEqual(cap.harvest(w, w["plots"][1], 1000), 1000 * 0.13 / 0.25)
        w["lab"]["flags"]["capacitacion"] = False
        self.assertEqual(cap.harvest(w, w["plots"][0], 1000), 1000)

    def test_trained_irrigate_earlier_and_protect_longer(self):
        from campo.agro import Agronomy
        w = world()
        cap.morning(w)
        for z in w["plots"]:
            z.update(cycle=120, age=10, crop="corn")
            Agronomy().stage(z)
        self.assertTrue(w["plots"][0]["dry"])  # 32 < 34,5: el capacitado ya riega
        self.assertFalse(w["plots"][1]["dry"])
        self.assertEqual(cap.protection(w, w["plots"][0], 30), 33)
        self.assertEqual(cap.protection(w, w["plots"][1], 30), 30)


class Mundo(unittest.TestCase):
    def test_world_runs_with_everything_on(self):
        from campo.live import World
        from campo.history import History
        from campo import lab
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "world.json"
        obj = World(path, population=50, regional=True, expand=True, realism=True)
        self.addCleanup(obj.close)
        obj.history = History(path.with_suffix(".sqlite"))
        for k in lab.FLAGS:
            if k in ("indicesTesis", "productividad", "apreciacion", "difuso", "poblacionTesis", "recursos",
                     "metasTesis", "perturbaciones", "capacitacion", "preparacion", "sinMagia", "justicia"):
                obj.state["lab"]["flags"][k] = True
        obj.state["minute"] = 1430
        for _ in range(400):
            obj.advance(False)
        self.assertIn("perturbaciones", obj.state)


if __name__ == "__main__":
    unittest.main()
