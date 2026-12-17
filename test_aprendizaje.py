"""Ensayos causales pequeños de aprendizaje y equivalencia del puente."""

import json
from copy import deepcopy
from unittest import TestCase
from campo import aprendizaje as learn, ebdi, lab, commons
from campo.live import Bridge


def make():
    w = dict(
        day=1,
        tick=1080,
        minute=1080,
        homes=[],
        farmers=[],
        lab=dict(
            learningMode="C",
            flags=dict(
                ebdi=True, infrastructure=True, commerce=True, council=True, water=True
            ),
            socialBook=dict(people={}),
            people={},
            trust={},
            events=[],
            counts={},
            outbox=[],
        ),
    )
    for i in range(1, 5):
        uid = f"C{i}"
        w["farmers"].append(
            dict(
                uid=uid, id=i, home=i, energy=80, stress=10, homeX=0, homeY=0, x=0, y=0
            )
        )
        w["homes"].append(
            dict(
                id=i,
                food=dict(need=1, day=1, missing=0),
                condition=95,
                waterOK=False,
                pantry=dict(corn=4),
            )
        )
        w["lab"]["socialBook"]["people"][uid] = {}
        w["lab"]["people"][str(i)] = dict(trust=0.8)
    return w


def advance(w):
    w["day"] += 1
    w["tick"] += 1440
    for h in w["homes"]:
        h["food"]["day"] = w["day"]


def close_twice(w):
    w["homes"][0]["food"]["missing"] = 0.35
    learn.close(w)
    advance(w)
    learn.close(w)


def adopt(w):
    close_twice(w)
    g = learn.state(w)["persons"]["C1"]["goals"]["coverage"]
    advance(w)
    p = w["lab"]["socialBook"]["people"]["C1"]
    p["intention"] = dict(
        selected=g["id"],
        tick=w["tick"] - 70,
        day=w["day"],
        home=1,
        learningMode="C",
        options=[dict(id=g["id"], metric="coverage", target=g["target"])],
        done=w["tick"] - 66,
        minutes=10,
    )
    learn.close(w)


class Learning(TestCase):
    def test_feedback(self):
        w = make()
        adopt(w)
        r = learn.state(w)
        g = r["persons"]["C1"]["goals"]["coverage"]
        self.assertEqual((g["target"], g["wins"], g["prob"]), (2, 1, 0.6))
        self.assertEqual(learn.protect(w, w["homes"][0], 0.3), 2)
        self.assertEqual(learn.protect(w, w["homes"][0], 4), 4)
        learn.close(w)
        self.assertEqual(g["trials"], 1)
        advance(w)
        learn.close(w)
        self.assertEqual(r["closed"], 3)
        self.assertEqual(learn.protect(w, w["homes"][0], 0.3), 0.3)

    def test_contact(self):
        w = make()
        adopt(w)
        advance(w)
        msg = dict(source="C1", target="C2", key="k1", status="rechazada")
        learn.transmit(w, msg)
        p = lambda: learn.state(w)["persons"]["C2"]
        self.assertFalse(p()["goals"])
        msg["status"] = "aceptada"
        w["lab"]["learningMode"] = "B"
        learn.transmit(w, msg)
        self.assertFalse(p()["goals"])
        w["lab"]["learningMode"] = "C"
        learn.transmit(w, msg)
        learn.transmit(w, msg)
        g = p()["goals"]["coverage"]
        self.assertEqual((g["parent"], g["via"], g["wins"]), ("G1", "C1", 0))
        self.assertEqual(len(p()["heard"]), 1)
        learn.transmit(w, dict(msg, source="C2", target="C3"))
        self.assertFalse(learn.state(w)["persons"]["C3"]["goals"])
        self.assertEqual(
            learn.report(w, "C2"), learn.report(json.loads(json.dumps(w)), "C2")
        )
        learn.close(w)
        self.assertEqual(learn.state(w)["days"][0]["adopters"], 0)

    def test_off_preferences(self):
        w = make()
        lab.configure(w, dict(key="learningMode", value="A"))
        close_twice(w)
        self.assertEqual(learn.state(w), {})
        with self.assertRaises(ValueError):
            lab.configure(w, dict(key="learningMode", value="X"))
        lab.configure(w, dict(key="learningMode", value="P"))
        w["lab"]["socialBook"]["people"]["C1"]["intention"] = dict(
            selected="FindNewsGoal",
            home=1,
            day=2,
            done=3,
            stressBefore=40,
            tick=2,
            learningMode="P",
        )
        learn.close(w)
        opts = [dict(id="FindNewsGoal", base=0.4, tier=3)]
        learn.offer(w, w["farmers"][0], opts)
        self.assertGreater(opts[0]["base"], 0.4)
        self.assertFalse(learn.report(w, "C1")["goals"])

    def test_council(self):
        w = make()
        w.update(
            plots=[],
            society=dict(
                state=dict(enabled=True, budget=55, spent=0),
                groups=[dict(cash=0), dict(cash=0)],
            ),
        )
        w["lab"].update(
            segments=[dict(condition=0.5)] * 3, board=None, repairs=0, learningMode="D"
        )
        r = learn.write(w)
        learn.create(w, r, w["farmers"][0], "coverage", 2, [10, 20])
        root = r["persons"]["C1"]["goals"]["coverage"]
        for a in w["farmers"][1:]:
            learn.create(w, r, a, "coverage", 2, ["k"], root)
            r["persons"][a["uid"]]["goals"]["coverage"].update(wins=1, trials=1)
        learn.council(w, r)
        b = w["lab"]["board"]
        self.assertEqual(b["state"], "convocada")
        advance(w)
        w["minute"] = 839
        commons.day(w, {})
        self.assertEqual(b["state"], "sin quórum")
        self.assertEqual(w["society"]["state"]["budget"], 55)
        self.assertEqual(learn.state(w)["votes"][0]["state"], "sin quórum")

    def test_real_choice(self):
        w = make()
        close_twice(w)
        advance(w)
        w["minute"] = 970
        a = w["farmers"][0]
        opts = []
        learn.offer(w, a, opts)
        self.assertEqual(len(opts), 1)
        b = Bridge()
        self.addCleanup(b.close)
        data = dict(
            tick=1,
            minute=970,
            variability=0,
            plots=[dict(crop="corn", x=5)],
            farmers=[dict(a, reason="Inicio", outing="", assignment="")],
            agendas=dict(C1=dict(happiness=0.3, hope=0.5, options=opts)),
        )
        f = b.dispatch(data)[0]
        self.assertEqual(f["decision"]["selected"], "G1")
        self.assertEqual(f["action"], "Organizando la despensa")
        p = w["lab"]["socialBook"]["people"]["C1"]
        p["beliefs"] = {}
        ebdi.confirm(w, dict(f, home=1), p)
        for _ in range(9):
            ebdi.confirm(w, dict(a, action=f["action"], assignment=f["action"]), p)
            w["tick"] += 1
        self.assertTrue(p["intention"]["done"])

    def test_index_and_resync(self):
        fast, slow = Bridge(), Bridge()
        for b in [fast, slow]:
            self.addCleanup(b.close)
        slow.exhaustive = True
        w = dict(
            tick=1,
            minute=600,
            choiceSeed=33,
            variability=0.8,
            farmers=[
                dict(
                    id=1,
                    uid="C1",
                    reason="Inicio",
                    district=1,
                    home=1,
                    employer=9,
                    passes=[8],
                    outing="",
                    assignment="",
                )
            ],
            plots=[
                dict(crop="corn", x=i, district=2, version=1, owner=8)
                for i in range(20)
            ],
        )
        for k in range(15):
            w["tick"] += 1
            w["plots"][k].update(
                owner=9 if k % 2 else 1, dry=True, fenced=True, urgent=k % 3 == 0
            )
            if k == 4:
                fast.sequence += 4
            if k == 9:
                w["plots"][6].update(crop="empty", urgent=False)
            x = fast.dispatch(deepcopy(w))
            y = slow.dispatch(deepcopy(w))
            self.assertEqual(x, y)
            w["farmers"] = x


class Criteria(TestCase):
    def test_receipts_and_tolerance(self):
        w = make()
        for i, h in enumerate(w["homes"]):
            w["lab"]["people"][str(i + 1)].update(risk=0.1 if i == 0 else 0.9)
            h["food"]["missing"] = 0.04
            h["receipt"] = dict(day=1, items=dict(eggs=0.04, milk=0.05, oil=0.01))
        w["homes"][2]["receipt"]["items"]["eggs"] = 0
        w["homes"][3]["pantry"]["corn"] = 0.25
        learn.close(w)
        advance(w)
        for h in w["homes"]:
            h["receipt"]["day"] = 2
        learn.close(w)
        p = learn.state(w)["persons"]
        self.assertEqual(
            [u for u, row in p.items() if "coverage" in row["goals"]], ["C1", "C4"]
        )
        self.assertAlmostEqual(p["C3"]["samples"][0]["stapleGap"], 0)

    def test_project_and_priority(self):
        w = make()
        close_twice(w)
        a = w["farmers"][0]
        q = w["lab"]["people"]["1"]
        q.update(
            goal="Aprender un oficio",
            project=dict(
                mode="Formación práctica", day=1, until=8, done=60, target=120
            ),
        )

        def scores():
            opts = [
                dict(id="GetTrainingGoal", base=0.4, tier=t, action="Estudio")
                for t in (1, 2)
            ]
            learn.offer(w, a, opts)
            return [o["base"] for o in opts]

        self.assertEqual(scores(), [0.4, 0.52])
        q["project"]["done"] = 120
        self.assertEqual(scores(), [0.4, 0.44])
        w["lab"]["learningMode"] = "P"
        self.assertEqual(scores(), [0.4, 0.4])

    def test_non_binding_reserve(self):
        w = make()
        close_twice(w)
        w["minute"] = 980
        h = w["homes"][0]
        h["reserveDays"] = 3
        opts = []
        learn.offer(w, w["farmers"][0], opts)
        self.assertFalse(opts)
        h["reserveDays"] = 1
        h["pantry"]["corn"] = 0.1
        learn.offer(w, w["farmers"][0], opts)
        self.assertFalse(opts)

    def test_thresholds_and_uncertainty(self):
        w = make()
        for i, risk in enumerate((0.1, 0.9)):
            w["lab"]["people"][str(i + 1)].update(
                risk=risk, duty=1 - risk, resilience=risk
            )
            w["farmers"][i]["energy"] = 40
            w["homes"][i]["condition"] = 90
        learn.close(w)
        advance(w)
        learn.close(w)
        people = learn.state(w)["persons"]
        self.assertEqual(set(people["C1"]["goals"]), {"energy", "condition"})
        self.assertFalse(people["C2"]["goals"])
        opts = []
        learn.offer(w, w["farmers"][0], opts)
        self.assertAlmostEqual(opts[0]["risk"], 0.112)

    def test_repair_blocks_and_interruption(self):
        w = make()
        w["minute"] = 975
        h = w["homes"][0]
        h["condition"] = 85
        action = learn.ACTIONS["condition"]
        a = dict(
            w["farmers"][0],
            action=action,
            assignment=action,
            decision=dict(
                selected="G9", options=[dict(id="G9", metric="condition", target=86)]
            ),
        )
        p = {"beliefs": {}}

        def work(n):
            for _ in range(n):
                ebdi.confirm(w, a, p)
                w["tick"] += 1
                w["minute"] += 1

        work(10)
        d = p["intention"]
        self.assertEqual((d["plannedMinutes"], d["repairs"]), (30, 1))
        self.assertNotIn("done", d)
        a["assignment"] = "Cuidado"
        work(5)
        self.assertEqual(p["intention"]["minutes"], 10)
        a["assignment"] = action
        work(20)
        self.assertAlmostEqual(h["condition"], 85.45)
        self.assertTrue(p["intention"]["done"])
        self.assertEqual(p["intention"]["improvement"], 0.45)
        self.assertEqual(d["repairs"], 1)

    def test_shared_repair_stops_at_target(self):
        w = make()
        w["minute"] = 965
        action = learn.ACTIONS["condition"]
        a = dict(
            w["farmers"][0],
            action=action,
            assignment=action,
            decision=dict(
                selected="G2", options=[dict(id="G2", metric="condition", target=96)]
            ),
        )
        p = {"beliefs": {}}
        ebdi.confirm(w, a, p)
        w["homes"][0]["condition"] = 96
        for _ in range(9):
            ebdi.confirm(w, a, p)
        self.assertTrue(p["intention"]["done"])
        self.assertEqual(w["homes"][0]["condition"], 96)
        self.assertEqual(p["intention"]["repairs"], 0)
