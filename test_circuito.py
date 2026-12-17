from unittest import TestCase
from campo import circuito as c, initiatives, households


class Circuito(TestCase):
    def setUp(self):
        self.people = {
            i: dict(
                id=i,
                uid=f"C{i}",
                age=45,
                absent=False,
                cash=20,
                earnings=0,
                home=i,
                titles=0,
                employer=0,
            )
            for i in range(1, 5)
        }
        self.homes = [
            dict(
                id=i,
                condition=78 if i == 1 else 100,
                deed=dict(owner=f"C{i}"),
                members=[i],
                side=0,
                relatives=[],
            )
            for i in self.people
        ]
        self.lab = dict(
            flags=dict(
                infrastructure=True,
                maintenance=True,
                council=True,
                workshops=True,
                socialLife=True,
                culture=True,
            ),
            people={},
            socialBook={},
            events=[],
            outbox=[],
            counts={},
            seed=381,
            shops={"2": dict(sales=0, wages=0)},
            shifts=[dict(worker=3, owner=2, day=2, wage=3, minutes=0)],
        )
        self.w = dict(
            day=2,
            tick=359,
            minute=359,
            homes=self.homes,
            farmers=list(self.people.values()),
            lab=self.lab,
            society=dict(state=dict(enabled=True, budget=10), groups=[dict(cash=0)]),
        )
        for a in self.people.values():
            c.profile(self.w, a).update(solidarity=0.9, contacts=[4])

    def order(self):
        c.prepare(self.w, self.people)
        self.people[1]["repairBid"].update(choice="Contratar", score=23)
        c.decide(self.w)
        c.match(self.w, self.people)
        return self.lab["shifts"][0]

    def total(self):
        return (
            sum(a["cash"] for a in self.people.values())
            + self.w["society"]["state"]["budget"]
            + self.w["society"]["groups"][0]["cash"]
        )

    def test_completed(self):
        s = self.order()
        s["minutes"] = 89
        self.people[3].update(action=c.ACTION, assignment=c.ACTION)
        initiatives.account(self.w, self.people)
        initiatives.account(self.w, self.people)
        self.assertAlmostEqual(self.total(), 90)
        self.assertEqual(self.people[3]["cash"], 23)
        self.assertEqual(self.homes[0]["condition"], 86)
        self.assertEqual(self.lab["people"]["4"]["repairSource"], "C1")
        self.assertEqual(c.book(self.w)["days"][0]["aid"], 2)

    def test_partial(self):
        self.lab["shops"]["2"]["tool"] = 10
        s = self.order()
        s["minutes"] = 45
        self.w["minute"] = 720
        self.people[3]["action"] = "En camino"
        initiatives.account(self.w, self.people)
        self.assertEqual(self.homes[0]["condition"], 82)
        self.assertEqual(self.lab["shops"]["2"]["tool"], 96)
        self.assertEqual(self.people[3]["cash"], 21.5)
        self.assertAlmostEqual(self.total(), 90)

    def test_funding(self):
        s = self.order()
        self.w["society"]["state"]["budget"] = 0
        self.people[1]["cash"] = 9
        s["minutes"] = 90
        c.finish(self.w, s, self.people)
        self.assertEqual(self.people[1]["cash"], 9)
        self.assertEqual(self.homes[0]["condition"], 78)
        self.assertEqual(c.book(self.w)["days"][0]["unmet"], 1)

    def test_off(self):
        self.lab["flags"]["maintenance"] = False
        c.prepare(self.w, self.people)
        self.assertNotIn("repairBid", self.people[1])

    def test_weighting(self):
        roster = list(self.people.values())
        self.assertIsNone(c.report(self.w, "C1", roster)["weighted"])
        for a, age in zip(roster, [18, 30, 45, 60]):
            a["age"] = age
        self.assertEqual(
            c.report(self.w, "C1", roster)["weighted"], c.ECV["weights"][0]
        )

    def test_regional(self):
        self.lab.update(calendar={"day": 2})
        self.lab["flags"].update(
            regionalSkills=True, closure=False, migration=False, households=False
        )
        self.w["minute"] = 330
        self.homes[0]["members"].append(4)
        self.people[4]["home"] = 1
        self.lab["people"]["1"]["curiosity"] = 1
        households.day(self.w, self.people)
        self.assertEqual(self.lab["people"]["1"]["away"], 6)
        self.assertTrue(self.people[1]["absent"])

    def test_capacity_and_retirement(self):
        l = self.lab
        l["flags"]["initiatives"] = True
        c.book(self.w)["days"] = [dict(unmet=0), dict(unmet=20)]
        for i in range(5, 26):
            self.people[i] = dict(self.people[1], id=i, uid=f"C{i}")
        l["shops"]["2"]["lastSale"] = 1
        self.w["day"] = 15
        self.people[2]["cash"] = 6
        initiatives.contract(self.w, self.people)
        self.assertNotIn("2", l["shops"])
        self.assertEqual(c.book(self.w)["limit"], 9)

    def test_vote_expires(self):
        b = c.book(self.w)
        c.ballot(self.w, self.people, b)
        self.assertTrue(b["vote"]["passed"])
        for p in self.lab["people"].values():
            p["solidarity"] = 0
        self.w["day"] = 15
        c.ballot(self.w, self.people, b)
        self.assertTrue(b["vote"]["passed"])
        self.w["day"] = 16
        c.ballot(self.w, self.people, b)
        self.assertFalse(b["vote"]["passed"])
