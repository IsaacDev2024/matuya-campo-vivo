import unittest
from campo import vivienda as v


class Mercado(unittest.TestCase):
    def setUp(self):
        self.a, self.b = [
            dict(uid=u, id=i, home=i, cash=100, age=30) for i, u in enumerate("AB", 1)
        ]
        self.people = dict(A=self.a, B=self.b)
        self.h, h2 = [
            dict(id=i, x=i, y=0, level=2, members=[i], condition=100, side=0)
            for i in (1, 2)
        ]
        self.gov = dict(enabled=True, budget=100)
        self.w = dict(
            day=1,
            tick=330,
            minute=330,
            homes=[self.h, h2],
            farmers=[self.a, self.b],
            village=dict(vacant=[], tasks={}),
            society=dict(state=self.gov, groups=[dict(cash=0)]),
            lab=dict(
                flags=dict(infrastructure=True, housingMarket=True, mortgages=True),
                events=[],
                counts={},
                outbox=[],
                socialBook=dict(people={"A": {}, "B": {}}),
            ),
        )
        v.register(self.w)
        self.h["deed"]["owner"] = "B"

    def total(self):
        return round(
            self.gov["budget"]
            + self.a["cash"]
            + self.b["cash"]
            + self.w["society"]["groups"][0]["cash"],
            6,
        )

    def test_mortgage(self):
        self.gov["budget"] = 0
        self.assertFalse(v.sell(self.w, self.h, self.a, self.people, True))
        self.gov["budget"] = 100
        self.assertTrue(v.sell(self.w, self.h, self.a, self.people, True))
        self.assertEqual(self.total(), 300)
        for day in range(2, 92):
            self.w["day"] = day
            v.service(self.w, self.h, self.people)
        self.assertNotIn("loan", self.h["deed"])
        self.assertGreater(self.gov["budget"], 100)
        self.assertEqual(self.total(), 300)

    def test_arrears(self):
        self.a["cash"] = 5
        for _ in range(2):
            v.service(self.w, self.h, self.people)
        d = self.h["deed"]
        self.assertEqual(d["rentDue"], d["rent"])
        self.assertEqual(v.equity(self.w, self.people)[1], -d["rent"])
        self.w["day"] = 2
        self.a["cash"] = 100
        v.service(self.w, self.h, self.people)
        self.assertEqual(d["rentDue"], 0)
        self.assertAlmostEqual(self.b["cash"], 100 + 2 * d["rent"] / 100)
        self.assertEqual(self.total(), 300)

    def test_inherit(self):
        v.sell(self.w, self.h, self.a, self.people, True)
        v.inherit(self.w, "A", "B")
        v.register(self.w)
        self.assertEqual(self.h["deed"]["owner"], "B")
        self.assertIn("loan", self.h["deed"])

    def test_work(self):
        self.h.update(level=1, condition=65, unfinished=True)
        self.h["deed"]["owner"] = "A"
        self.a.update(realtyBid=dict(choice="build", cost=1200))
        v.settle(self.w)
        self.assertEqual(self.total(), 300)
        self.w["minute"] = 900
        self.a.update(assignment=v.ACTION, action="Viaje")
        v.settle(self.w)
        self.assertEqual(self.h["buildPlan"]["minutes"], 0)
        self.a.update(action=v.ACTION)
        for _ in range(120):
            v.settle(self.w)
        self.assertEqual(self.h["condition"], 100)
        self.assertNotIn("buildPlan", self.h)

    def test_auction(self):
        unit = dict(x=4, y=3, lot=3)
        self.w["village"]["vacant"].append(unit)
        v.register(self.w)
        for a in self.people.values():
            a["realtyBid"] = dict(choice="invest", lot=3, score=a["id"])
        v.settle(self.w)
        self.assertEqual(unit["deed"]["owner"], "B")
        self.assertEqual(self.a["cash"], 100)
        self.assertEqual(self.total(), 300)
