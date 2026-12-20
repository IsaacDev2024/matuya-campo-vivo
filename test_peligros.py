"""Peligros del trabajo: el accidente depende de lo que se hace y deja memoria y miedo."""

from unittest import TestCase

from campo import peligros
from campo.evidence import profile


def world(flag=True):
    farmers = [dict(id=i, uid=f"C{i}", home=h, x=x, y=0.0, energy=80, stress=10, action="", age=30)
               for i, h, x in ((1, 1, -58.0), (2, 1, 0.0), (3, 2, -57.6), (4, 3, 10.0))]
    return dict(day=5, minute=400, tick=7, farmers=farmers, weather=dict(rain=0),
                lab=dict(seed=3, flags=dict(peligros=flag), people={}, outbox=[], events=[], counts={}))


class Exposure(TestCase):
    def test_no_hazard_when_resting(self):
        w = world()
        self.assertEqual(peligros.chance(w, w["farmers"][3])[0], 0)

    def test_clearing_forest_is_far_more_dangerous_than_harvesting(self):
        w = world()
        a, b = w["farmers"][0], w["farmers"][3]
        a["action"], b["action"] = "Tumbando monte", "Cosechando"
        self.assertGreater(peligros.chance(w, a)[0], 10 * peligros.chance(w, b)[0])

    def test_snakes_are_likelier_near_the_forest(self):
        w = world()
        a, b = w["farmers"][0], w["farmers"][3]
        a["action"] = b["action"] = "Revisando"
        self.assertGreater(peligros.chance(w, a)[0], peligros.chance(w, b)[0])

    def test_off_means_no_accidents(self):
        w = world(False)
        for a in w["farmers"]:
            a["action"] = "Tumbando monte"
        for t in range(2000):
            w["tick"] = t
            peligros.observe(w)
        self.assertEqual(peligros.book(w)["stats"], {})


class Memory(TestCase):
    def test_who_learns_about_an_accident(self):
        w = world()
        a = w["farmers"][0]
        a["action"] = "Tumbando monte"
        level = peligros.injure(w, a, "caída de árbol", 0.001, 0.0)
        mem = peligros.book(w)["memory"]
        self.assertEqual(mem["C1"][0]["how"], "vivido")
        self.assertEqual(mem["C2"][0]["how"], "contado")  # mismo hogar
        self.assertEqual(mem["C3"][0]["how"], "visto")  # estaba cerca
        self.assertNotIn("C4", mem)  # ni lo vio ni se lo contaron
        self.assertEqual(mem["C1"][0]["place"], "selva")
        self.assertIn(level, ("leve", "moderado", "grave"))

    def test_fear_fades_with_time(self):
        w = world()
        peligros.remember(w, "C1", "machetazo", "selva", "grave", "vivido")
        fresh = peligros.fear(w, "C1")
        w["day"] += 360
        self.assertAlmostEqual(peligros.fear(w, "C1"), fresh / 4, places=6)

    def test_serious_injury_without_rescue_chain_means_rest(self):
        w = world()
        a = w["farmers"][0]
        a["action"] = "Tumbando monte"
        hits = 0
        for t in range(200):
            w["tick"] = t
            if peligros.injure(w, a, "caída de árbol", 0.001, 0.0) == "grave":
                hits += 1
        self.assertGreater(hits, 0)
        self.assertGreater(profile(w, a)["ill"], w["day"])
