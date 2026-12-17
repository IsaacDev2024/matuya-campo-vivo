"""Controles reproducibles y guardia BESA real en un proceso aislado."""

from unittest import TestCase
from copy import deepcopy
from campo.live import Bridge
from campo import incertidumbre as risk, lab, trading


class Risks(TestCase):
    def setUp(self):
        self.w = dict(
            lab=dict(seed=381, events=[], outbox=[], counts={}),
            tick=1,
            day=1,
            minute=300,
            farmers=[dict(uid="C1", id=1, home=1), dict(uid="C2", id=2, home=2)],
        )
        self.r = risk.setup(self.w)

    def test_inputs(self):
        for v in (-1, 101, True, 34.1, "7"):
            with self.assertRaises(ValueError):
                lab.configure(self.w, dict(key="wear", value=v))
        lab.configure(self.w, dict(key="incidence", value=0))
        risk.advance(self.w)
        self.assertFalse(self.r["active"])
        lab.configure(self.w, dict(key="incidence", value=100))
        other = deepcopy(self.w)
        risk.advance(self.w)
        risk.advance(other)
        self.assertEqual(self.w, other)
        self.assertEqual(len(self.r["active"]), 1)

    def test_recovery(self):
        w = self.w
        risk.configure(w, "incidence", 0)
        for kind in risk.KINDS:
            risk.start(w, kind, True)
            with self.assertRaises(ValueError):
                risk.start(w, kind)
        self.assertEqual(len(self.r["active"]), 6)
        e = self.r["active"][1]
        self.assertGreater(risk.pressure(w, dict(uid="R1"), e["home"]), 0)
        self.assertEqual(risk.pressure(w, dict(uid="R1"), 99), 0)
        w["tick"] = max(i["until"] for i in self.r["active"])
        slow = deepcopy(w)
        risk.configure(slow, "recovery", 0)
        for _ in range(420):
            for x in [w, slow]:
                risk.advance(x)
                x["tick"] += 1
        self.assertFalse(self.r["active"])
        self.assertEqual(len(self.r["history"]), 6)
        self.assertTrue(slow["lab"]["risk"]["active"])

    def test_manual(self):
        w = self.w
        lab.configure(w, dict(key="incident", value="personal", peak=72, hours=1))
        e = self.r["active"][0]
        self.assertEqual(e["level"], 0.72)
        self.assertEqual(e["until"], 61)
        w.update(tick=61, minute=361)
        for _ in range(420):
            risk.advance(w)
            w["tick"] += 1
        self.assertIn("final", e)
        self.assertNotIn("follow", e)
        w["tick"] += 1440
        risk.advance(w)
        self.assertIn("follow", e)
        with self.assertRaises(ValueError):
            lab.configure(w, dict(key="incident", value="ambiental", hours=0))

    def test_market(self):
        w = self.w
        w.update(
            shop=dict(cash=100, stock={}, truck=100, markup=0.1),
            homes=[dict(id=1), dict(id=2)],
            society=dict(market=dict(prices=dict.fromkeys(trading.BASE, 1))),
        )
        base = trading.Exchange(w)
        risk.start(w, "ambiental")
        risk.start(w, "económico")
        other = trading.Exchange(w)
        self.assertLess(other.left, base.left)
        self.assertGreater(other.cost["milk"], base.cost["milk"])
        self.assertEqual(w["shop"]["cash"], 100)

    def test_project(self):
        a = self.w["farmers"][0]
        scores = {"A": 1, "B": 1.05}
        result = risk.project(self.w, a, scores)
        self.assertEqual(result, risk.project(self.w, a, scores))
        self.assertAlmostEqual(sum(result[1]["probabilities"].values()), 1)
        risk.configure(self.w, "variability", 0)
        self.assertEqual(
            risk.project(self.w, a, scores)[1]["probabilities"], {"A": 0, "B": 1}
        )

    def test_besa(self):
        b = Bridge()
        self.addCleanup(b.close)
        w = dict(
            tick=1,
            minute=600,
            choiceSeed=381,
            variability=1,
            emotionWeight=0.7,
            farmers=[dict(id=1, uid="C1", reason="Inicio", outing="", assignment="")],
            plots=[
                dict(x=10, crop="corn", version=1),
                dict(x=-10, crop="corn", version=1),
            ],
        )
        first = b.exchange(w)[0]
        choice = first["choice"]
        self.assertAlmostEqual(choice["pSecond"], 0.5)
        self.assertEqual(first["focus"], int(choice["draw"] < 0.5))
        w.update(tick=2, farmers=[first])
        second = b.exchange(w)[0]
        self.assertNotIn("choice", second)
        self.assertEqual(first["focus"], second["focus"])
        w["plots"][1 - first["focus"]]["urgent"] = True
        third = b.exchange(w)[0]
        self.assertTrue(third["emergency"])
        self.assertNotIn("choice", third)
        self.assertNotEqual(third["focus"], first["focus"])
