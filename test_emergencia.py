import unittest

from campo import emergencia as e


class Community(unittest.TestCase):
    def setUp(self):
        self.b = {
            "people": {u: {"reputation": 0.7} for u in "abc"},
            "events": [],
            "counts": {},
        }
        profiles = {
            u: {"links": {v: {"strength": 0.6} for v in "abc" if v != u}} for u in "abc"
        }
        self.w = {
            "lab": {
                "flags": dict.fromkeys((*e.FLAGS, "commerce"), True),
                "socialBook": {"people": profiles},
            },
            "day": 2,
            "minute": 930,
            "homes": [],
            "shop": {"prices": {"x": 2, "y": 3}},
            "farmers": [
                {"uid": u, "age": 30, "cash": c, "home": i, "x": 0, "y": 0}
                for i, (u, c) in enumerate(zip("abc", [1, 30, 5]), 1)
            ],
        }
        self.by = {a["uid"]: a for a in self.w["farmers"]}

    def test_memory(self):
        for _ in range(20):
            e.favor(self.w, self.b, "a", "b", 1)
        m = e.memory(self.b["people"]["b"])
        self.assertEqual((m["gratitude"]["a"], len(m["episodes"])), (5, 12))

    def test_vote(self):
        for p in self.b["people"].values():
            e.memory(p).update(day=2, chosen="Agua")
        e.convene(self.w, self.b, self.by)
        for a in self.by.values():
            a["action"] = "Minga de Agua"
        for t in (960, 975, 1050):
            self.w["minute"] = t
            e.settle(self.w, self.b, self.by)
        self.assertEqual(self.b["gathering"]["participants"], 3)

    def test_credit(self):
        e.market(self.w, self.b, self.by)
        self.assertEqual(self.by["a"]["cash"], 3)
        self.by["a"]["cash"] += 3
        self.w["day"] += 3
        e.market(self.w, self.b, self.by)
        self.assertEqual(self.b["creditCircle"]["paid"], 2)
        self.assertEqual(sum(a["cash"] for a in self.by.values()), 39)

    def test_barter(self):
        self.w["homes"] = [
            {"id": i, "pantry": {k: 6}, "side": 1, "food": {"need": 1}}
            for i, k in enumerate("xy")
        ]
        e.barter(self.w, self.b)
        self.assertEqual(len(self.b["barter"]["swaps"]), 1)
        for k in "xy":
            self.assertAlmostEqual(sum(h["pantry"][k] for h in self.w["homes"]), 6)

    def test_paths(self):
        self.w["minute"] = 600
        for i in range(3):
            for a in self.by.values():
                a["x"] = 2 * (i % 2)
            e.terrain(self.w, self.b)
        self.assertEqual(self.w["footpaths"], [[0, 0, 2, 0, 6]])

    def test_measures(self):
        self.w.update(
            tick=1,
            minute=1065,
            homes=[
                {"id": 1, "x": 0, "y": 0, "worth": 0, "quintile": 1},
                {"id": 2, "x": 1, "y": 0, "worth": 100, "quintile": 5},
            ],
        )
        for a in self.by.values():
            a.update(community=1, action="En casa")
        for i in range(92):
            self.w["day"] = i
            e.measure(self.w, self.b, self.by)
        rows = self.b["networkDays"]
        self.assertEqual(len(rows), 90)
        r = rows[-1]
        self.assertEqual(
            [
                r[k]
                for k in (
                    "moran",
                    "gini",
                    "entropy",
                    "density",
                    "modularity",
                    "matched",
                )
            ],
            [-1, 0.5, 0, 1, 0, 2],
        )

    def test_no_quorum(self):
        e.convene(self.w, self.b, self.by)
        self.assertFalse(self.b["gathering"]["invited"])
        self.w["lab"]["flags"]["mindSocial"] = False
        e.favor(self.w, self.b, "a", "b", 1)
        self.assertNotIn("socialMind", self.b["people"]["b"])

    def test_fallow(self):
        self.w.update(minute=0, plots=[{"crop": "empty", "fertility": 80}])
        for _ in range(3):
            self.w["day"] += 1
            e.terrain(self.w, self.b)
        self.assertAlmostEqual(self.w["plots"][0]["fertility"], 80.3)
