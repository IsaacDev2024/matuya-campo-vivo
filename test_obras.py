from unittest import TestCase
import json
from campo import aprendizaje as learn, obras, ebdi
from test_aprendizaje import make, advance


def setup():
    w = make()
    w.update(minute=959, society=dict(groups=[dict(cash=0)]))
    for a, h in zip(w["farmers"], w["homes"]):
        a.update(age=28, cash=8.0, earnings=0)
        h.update(members=[a["id"]], side=0, x=0, y=0, condition=80)
    learn.create(w, learn.write(w), w["farmers"][0], "condition", 82, [1, 2])
    return w


def total(w):
    return (
        sum(a["cash"] for a in w["farmers"])
        + w["society"]["groups"][0]["cash"]
        + sum(p["fund"] / 100 for p in obras.book(w).get("plans", {}).values())
    )


class Housing(TestCase):
    def test_budget_and_delivery(self):
        w = setup()
        obras.prepare(w)
        obras.prepare(w)
        p = obras.current(w, 1)
        self.assertEqual((p["units"], p["fund"], p["materials"]), (3, 30, 120))
        a = w["farmers"][1]
        opts = []
        obras.propose(w, a, opts, ebdi.TASKS[obras.JOB])
        o = opts[-1]
        self.assertEqual(o["workHome"], 1)
        a.update(
            action="En camino",
            assignment=o["action"],
            decision=dict(selected=o["id"], options=opts),
        )
        record = dict(beliefs={})
        w["minute"] = 966
        ebdi.confirm(w, a, record)
        self.assertTrue(p["accepted"])
        self.assertEqual(a["cash"], 8)
        a["action"] = o["action"]
        for _ in range(9):
            ebdi.confirm(w, a, record)
        self.assertEqual(p["blocks"], 0)
        ebdi.confirm(w, a, record)
        self.assertEqual(
            (p["blocks"], p["units"], a["cash"], a["earnings"]), (1, 2, 8.3, 0.3)
        )
        self.assertEqual(w["homes"][1]["condition"], 80)
        d = dict(learningMode="C", minutes=10)
        obras.execute(w, a, d, o)
        self.assertIn("blocked", d)
        self.assertEqual(p["wages"], 30)
        self.assertAlmostEqual(total(w), 32)

    def test_defer_save_and_resume(self):
        w = setup()
        w["farmers"][0]["cash"] = 5.5
        obras.prepare(w)
        self.assertEqual(obras.current(w, 1)["fund"], 50)
        self.assertEqual(w["farmers"][0]["cash"], 5)
        options = [dict(metric="condition", id="G1")]
        obras.propose(w, w["farmers"][0], options, "Oferta")
        self.assertFalse(options)
        w = json.loads(json.dumps(w))
        advance(w)
        w["farmers"][0]["cash"] += 1
        w["lab"]["flags"]["commerce"] = False
        obras.prepare(w)
        self.assertEqual(obras.current(w, 1)["stage"], "Compra pendiente")
        advance(w)
        w["lab"]["flags"]["commerce"] = True
        obras.prepare(w)
        self.assertEqual(obras.current(w, 1)["units"], 3)
        self.assertAlmostEqual(total(w), 30.5)

    def test_finite_materials_and_refund(self):
        w = setup()
        w["farmers"][2]["home"] = 1
        w["homes"][0]["members"].append(3)
        w["homes"][2]["members"] = []
        obras.prepare(w)
        p = obras.current(w, 1)
        o = dict(id="MaintainHouseGoal", workHome=1)
        for i in (0, 2, 0, 2):
            d = dict(learningMode="C", minutes=10)
            obras.execute(w, w["farmers"][i], d, o)
        self.assertIn("blocked", d)
        self.assertEqual(p["units"], 0)
        self.assertEqual(p["contributors"], {"C1": 2, "C3": 1})
        self.assertAlmostEqual(w["homes"][0]["condition"], 80.45)
        w["homes"][0]["condition"] = 100
        obras.close(w)
        obras.close(w)
        self.assertFalse(p["active"])
        self.assertEqual(p["fund"], 0)
        self.assertAlmostEqual(total(w), 32)

    def test_no_goal_or_disabled(self):
        w = setup()
        w["lab"]["learningMode"] = "A"
        obras.prepare(w)
        self.assertFalse(obras.book(w))
        self.assertAlmostEqual(total(w), 32)

    def test_reserved_unit_and_replanning(self):
        w = setup()
        obras.prepare(w)
        p = obras.current(w, 1)
        guest = w["farmers"][1]
        hire = dict(id=obras.JOB, workHome=1)
        obras.accept(w, guest, {}, hire)
        own = dict(id="MaintainHouseGoal", workHome=1)
        for i in range(3):
            d = dict(learningMode="C", minutes=10)
            obras.execute(w, w["farmers"][0], d, own)
        self.assertIn("blocked", d)
        self.assertEqual(p["units"], 1)
        obras.close(w)
        self.assertEqual(p["wages"], 0)
        advance(w)
        obras.prepare(w)
        self.assertEqual(p["materials"], 120)
        self.assertFalse(p["accepted"])
        self.assertTrue(obras.available(p, w["homes"][0]["condition"]))
        self.assertAlmostEqual(total(w), 32)

    def test_two_homes_do_not_share_contract(self):
        w = setup()
        learn.create(w, learn.write(w), w["farmers"][1], "condition", 83, [1, 2])
        obras.prepare(w)
        offers = obras.book(w)["offers"]
        self.assertEqual(set(offers.values()), {"1", "2"})
        for a in w["farmers"]:
            opts = []
            obras.propose(w, a, opts, ebdi.TASKS[obras.JOB])
            for o in opts:
                if o["id"] == obras.JOB:
                    self.assertNotEqual(o["workHome"], a["home"])
                    self.assertEqual(
                        obras.current(w, o["workHome"])["invite"], a["uid"]
                    )
