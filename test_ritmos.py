import unittest

from campo import ritmos as r


class Nights(unittest.TestCase):
    def setUp(self):
        self.a = {
            "uid": "a",
            "age": 22,
            "id": 1,
            "homeX": 0,
            "homeY": 0,
            "cash": 1,
            "earnings": 0,
            "home": 1,
            "action": "Mercando temprano",
        }
        self.w = {
            "town": {},
            "day": 1,
            "tick": 45,
            "minute": 1439,
            "lab": {
                "flags": {"rhythms": True, "commerce": True},
                "seed": 11,
                "people": {},
                "socialBook": {},
            },
            "farmers": [self.a],
            "homes": [{"relatives": [], "pantry": {"corn": 0}}],
            "shop": {"cash": 3, "prices": {"corn": 2}, "stock": {"corn": 2}},
        }

    def test_midnight(self):
        w = self.w
        r.prepare(w, {1: self.a})
        b = w["lab"]["socialBook"]["rhythm"]
        w.update(day=2, minute=0)
        r.prepare(w, {1: self.a})
        self.assertIs(b, w["lab"]["socialBook"]["rhythm"])
        self.assertEqual(r.hour(w), 1440)
        self.assertEqual(b["day"], 1)

    def test_child(self):
        self.a["age"] = 10
        p = r.build(self.w, {"a": self.a}, 1, {})["plans"]["a"]
        self.assertNotIn("site", p)
        self.assertLessEqual(p["wake"], 1815)
        self.assertEqual(r.clock(self.w, self.a, 1), p)

    def test_presence(self):
        w = self.w
        w.update(minute=220, day=2)
        p = {"site": "mercado", "staff": False, "minutes": 2}
        plans = {"a": p}
        w["lab"]["socialBook"]["rhythm"] = {
            "day": 1,
            "plans": plans,
            "weekend": False,
            "hours": {},
        }

        def step():
            for a in w["farmers"]:
                a.update(rhythm={"activity": a["action"]})
            r.observe(w)

        step()
        self.assertNotIn("purchase", p)
        plans["b"] = {"site": "mercado", "staff": True}
        w["farmers"].append(dict(self.a, uid="b", action="Vendiendo en la madrugada"))
        step()
        step()
        self.assertAlmostEqual(w["homes"][0]["pantry"]["corn"], 0.45)
        self.assertAlmostEqual(
            w["shop"]["cash"] + sum(a["cash"] for a in w["farmers"]), 5
        )
        self.assertAlmostEqual(plans["b"]["paid"], 0.024)

    def test_insufficient(self):
        self.a["cash"] = 0
        p = {"site": "cafe"}
        r.food(self.w, self.a, p)
        self.assertNotIn("purchase", p)
        self.assertEqual(self.w["shop"]["stock"]["corn"], 2)

    def test_contacts(self):
        w = self.w
        w["lab"]["flags"]["socialLife"] = True
        profiles = w["lab"]["socialBook"]["people"] = {u: {"links": {}} for u in "ab"}
        g = [({"uid": u}, {"minutes": 3}) for u in "ab"]
        r.pair(w, g)
        self.assertEqual(g[0][1]["partner"], "b")
        self.assertEqual(profiles["b"]["links"]["a"]["days"], 1)

    def test_spread(self):
        beds = {r.clock(self.w, {**self.a, "uid": str(i)}, 4)["bed"] for i in range(50)}
        self.assertGreater(len(beds), 20)
        self.assertGreater(max(beds) - min(beds), 70)

    def test_resident_and_switch(self):
        w = self.w
        child = {"uid": "b", "age": 8, "action": "Durmiendo"}
        w["homes"][0]["relatives"].append(child)
        r.prepare(w, {1: self.a})
        row = {}
        r.resident(w, child, row)
        self.assertTrue(row["asleep"])
        r.observe(w)
        self.assertEqual(r.report(w, "b")["person"]["slept"], 1)
        w["lab"]["flags"]["rhythms"] = False
        r.prepare(w, {1: self.a})
        self.assertIsNone(r.report(w, "b"))
        self.assertNotIn("night", w)

    def test_public_payment_capped(self):
        state = {"enabled": True, "budget": 0.006, "spent": 0}
        self.w["society"] = {"state": state}
        p = {"site": "ronda"}
        for _ in range(2):
            r.pay(self.w, self.a, p)
        self.assertEqual(state["budget"], 0)
        self.assertEqual(state["spent"], 0.006)
        self.assertEqual(p["paid"], 0.006)
