import unittest
from unittest.mock import patch

from campo import bienestar as bio
from campo import humans
from campo import pueblo as p
from campo import tejido as soc


class Town(unittest.TestCase):
    def setUp(self):
        a = {
            "uid": "a",
            "id": 1,
            "age": 35,
            "home": 1,
            "cash": 20,
            "earnings": 0,
            "sex": "F",
            "action": "En familia",
            "energy": 50,
            "stress": 15,
            "connection": 50,
        }
        self.w = w = {
            "day": 1,
            "minute": 1080,
            "tick": 1080,
            "town": {},
            "farmers": [a, {**a, "id": 2, "uid": "b", "cash": 1}],
            "homes": [{"id": 1, "level": 2, "relatives": []}],
            "lab": {
                "seed": 381,
                "flags": dict.fromkeys(
                    (*p.SWITCHES, "demography", "socialLife", "commerce", "rhythms"),
                    True,
                ),
                "socialBook": {},
                "dynamics": {"partners": {"1": 2, "2": 1}},
            },
            "shop": {"cash": 80, "stock": {"corn": 120}, "prices": {"corn": 2}},
            "society": {"state": {"enabled": True, "budget": 2, "spent": 0}},
        }
        p.prepare(w)
        self.b = p.book(w)
        self.by = humans.registry(w)

    def balance(self):
        return (
            sum(a["cash"] for a in self.by.values())
            + self.w["society"]["state"]["budget"]
            + self.b["fund"]
            + self.w["shop"]["cash"]
        )

    def test_body(self):
        h = bio.initial()
        h.update(muestras=95, sueno=300)
        self.w["minute"] = 705
        bio.update(self.w, self.by["a"], self.w["homes"][0], h)
        self.assertEqual(h["deuda"], 165)
        self.w["minute"] = 810
        self.assertEqual(bio.offer(self.w, self.by["a"], h), "Siesta")
        h["sed"] = 96
        self.assertEqual(bio.offer(self.w, self.by["a"], h), "Bebiendo agua")
        self.by["a"]["action"] = "Bebiendo agua"
        bio.update(self.w, self.by["a"], self.w["homes"][0], h)
        self.assertLess(h["sed"], 65)

    def test_institutions(self):
        before = self.balance()
        for a in self.by.values():
            a["signals"].update(member=True, vote="Equidad")
        p.after(self.w)
        self.assertEqual(self.b["votes"], {"Equidad": 2})
        self.assertEqual(self.b["nextVote"], 29)
        self.assertEqual(self.b["visits"], 1)
        self.assertAlmostEqual(self.balance() - before, self.b["external"])
        self.assertGreater(self.by["b"]["cash"], 1)
        self.assertEqual(len(p.report(self.w, "a")["family"]), 2)

    def test_families(self):
        self.b["people"]["a"]["strain"] = 6
        self.by["a"]["stress"] = 80
        with patch("campo.tejido.stream") as rng:
            rng.return_value.random.return_value = 0
            soc.households(self.w, self.b, self.by)
        self.assertFalse(self.w["lab"]["dynamics"]["partners"])
        self.assertEqual(self.by["b"]["home"], 1)

    def test_justice(self):
        self.b["cases"] = [
            {"due": 1, "users": ["a", "b"], "status": "Abierto", "amount": 0.45}
        ]
        before = self.balance()
        for _ in range(2):
            soc.justice(self.w, self.b, self.by)
        self.assertAlmostEqual(self.by["b"]["cash"], 1.45)
        self.assertEqual(self.balance(), before)

    def test_profit(self):
        plans = {
            "a": {"site": "plaza", "staff": True, "minutes": 9},
            "b": {"site": "plaza", "purchase": {"amount": 1}, "attendants": ["a"]},
        }
        self.w["lab"]["socialBook"]["rhythm"] = {"plans": plans}
        before = self.balance()
        for _ in range(2):
            p.commerce(self.w, self.b, self.by)
        self.assertEqual(self.b["venues"]["plaza"]["sales"], 1)
        self.assertAlmostEqual(self.by["a"]["earnings"], 0.08)
        self.assertAlmostEqual(self.balance(), before)

    def test_learning(self):
        plans = {
            "a": {"site": "cafe", "action": "Música", "partner": "b", "slept": 480}
        }
        self.w["lab"]["socialBook"]["rhythm"] = {"plans": plans}
        p.learn(self.w, self.b, self.by)
        self.assertEqual(self.b["people"]["a"]["favorite"], "cafe")
        self.w["lab"]["socialBook"]["people"] = {"a": {"links": {}}, "b": {"links": {}}}
        soc.encounter(self.w, self.b, "a", "b")
        self.assertEqual(self.b["people"]["b"]["suggested"], "cafe")

    def test_off(self):
        self.w["lab"]["flags"].update(dict.fromkeys(p.SWITCHES, False))
        for a in self.by.values():
            a.pop("signals", None)
        before = self.balance()
        p.after(self.w)
        self.assertEqual(self.balance(), before)
        self.assertFalse(self.b["samples"])
        self.assertFalse(self.b["events"])

    def test_minors(self):
        row = {}
        p.perceive(self.w, {**self.by["a"], "age": 12}, row)
        self.assertNotIn("ballot", row["signals"])

    def test_renewal(self):
        b = self.b
        b["people"]["a"]["vote"] = "Cuidados"
        soc.assembly(self.w, b, self.by)
        b["people"]["a"]["vote"] = "Equidad"
        self.w["day"] = 28
        soc.assembly(self.w, b, self.by)
        self.assertEqual(b["platform"], "Cuidados")
        self.w["day"] = 29
        soc.assembly(self.w, b, self.by)
        self.assertEqual(b["platform"], "Equidad")
        self.assertEqual(b["counts"]["Elección"], 2)

    def test_bounded(self):
        for i in range(180):
            self.w["day"] = i // 24 + 1
            self.w["minute"] = (60 * i) % 1440
            self.w["tick"] += 60
            self.w["lab"]["flags"]["justicia"] = False
            p.prepare(self.w)
            p.after(self.w)
            soc.record(self.w, self.b, "Visita", "Encuentro", "a")
        self.assertEqual(len(self.b["events"]), 60)
        self.assertEqual(len(self.b["samples"]), 168)
        self.assertEqual(len(self.b["people"]["a"]["diary"]), 6)

    def test_board(self):
        self.w["society"]["groups"] = [{"name": "Centro"}]
        self.w["homes"][0]["side"] = 0
        self.b["people"]["a"]["delegate"] = True
        for a in self.by.values():
            a["community"] = 0
        self.by["b"]["connection"] = 12
        self.w["lab"]["socialBook"]["people"] = {u: {"links": {}} for u in self.by}
        soc.committees(self.w, self.b, self.by)
        self.assertEqual(self.b["boards"][0]["chair"], "a")
        self.assertEqual(p.report(self.w, "a")["groups"][0]["people"], 2)
        self.assertIn("a", self.w["lab"]["socialBook"]["people"]["b"]["links"])

    def test_closed(self):
        self.w["lab"]["flags"]["closure"] = True
        self.b["rooms"] = []
        p.region(self.w, self.b, self.by)
        self.assertEqual(self.b["external"], 0)
        self.assertEqual(self.w["shop"]["stock"]["corn"], 120)

    def test_complete_day(self):
        health = bio.initial()
        a = self.by["a"]
        for j in range(96):
            self.w.update(minute=(720 + 15 * j) % 1440, tick=j * 15)
            a["action"] = "Durmiendo" if j < 24 else "En familia"
            bio.update(self.w, a, self.w["homes"][0], health)
        self.assertEqual(health["ayer"], 360)
        self.assertEqual(health["deuda"], 105)
