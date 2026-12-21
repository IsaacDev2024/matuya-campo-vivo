from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from campo.live import World, Bridge
from campo import ebdi
from campo.history import History
from deploy import application


class Cognitive(TestCase):
    def test_catalog(self):
        c = ebdi.catalog()
        self.assertEqual(len(c), 41)
        self.assertEqual(
            [sum(v["tier"] == i for v in c.values()) for i in [1, 2, 3]], [7, 26, 8]
        )
        self.assertTrue(
            set(ebdi.ACTIONS.values()).union(ebdi.EVENTS.values()) <= set(c)
        )
        self.assertEqual(c["ObtainLivestockGoal"]["status"], "Elección")
        self.assertFalse([k for k, v in c.items() if v["status"] == "Pendiente"])

    def decide(self, hope, urgent=False, duty=False):
        b = Bridge()
        self.addCleanup(b.close)

        def option(key, tier, base):
            return dict(
                id=key,
                tier=tier,
                base=base,
                action=ebdi.TASKS[key],
                family=ebdi.GOALS[key][2],
                x=0,
                y=0,
            )

        opts = [
            option("GetTrainingGoal", 2, 0.4),
            option("LeisureActivitiesGoal", 3, 0.99),
        ]
        if duty:
            opts.append(option("DoVoidGoal", 1, 0.1))
        w = dict(
            tick=1,
            minute=960,
            choiceSeed=381,
            variability=0,
            emotionWeight=1,
            agendas=dict(C1=dict(happiness=0.4, security=0.3, hope=hope, options=opts)),
            farmers=[dict(id=1, uid="C1", reason="Inicio", outing="", assignment="")],
            plots=[dict(x=6, crop="corn", version=1, urgent=urgent)],
        )
        return b.exchange(w)[0]

    def test_besa(self):
        self.assertEqual(self.decide(0.3)["decision"]["selected"], "GetTrainingGoal")
        self.assertEqual(
            self.decide(-0.6)["decision"]["selected"], "LeisureActivitiesGoal"
        )
        self.assertEqual(
            self.decide(0.3, duty=True)["decision"]["selected"], "DoVoidGoal"
        )
        self.assertNotIn("decision", self.decide(0.3, urgent=True))

    def test_world(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "world.json"
        obj = World(path, population=50, regional=True, expand=True, realism=True)
        self.addCleanup(obj.close)
        obj.history = History(path.with_suffix(".sqlite"))
        client = application(obj, None).test_client()
        obj.state["minute"] = 959
        obj.advance()
        old = obj.state
        for _ in range(32):
            obj.advance(False)
        data = client.get("/study").json
        self.assertEqual(len(data["cognition"]["catalog"]), 41)
        self.assertTrue(data["cognition"]["cases"])
        uid = data["cognition"]["cases"][0]["uid"]
        p = client.get("/study?uid=" + uid).json["person"]["social"]
        self.assertAlmostEqual(
            sum(o["probability"] for o in p["intention"]["options"]), 1
        )
        before = client.get("/study?tick=" + str(old["tick"])).json
        self.assertEqual(before["cognition"], ebdi.report(old, before["family"]["id"]))
        obj.state["lab"]["flags"]["ebdi"] = False
        obj.advance(False)
        self.assertIsNone(client.get("/study").json["cognition"])

    def test_arrival(self):
        w = dict(
            day=1,
            minute=980,
            tick=20,
            homes=[dict(condition=71)],
            lab=dict(people={"1": {}}, outbox=[], events=[], counts={}),
        )
        p = dict(beliefs={})
        a = dict(
            uid="C1",
            id=1,
            home=1,
            assignment=ebdi.TASKS["MaintainHouseGoal"],
            action="En camino",
            decision=dict(selected="MaintainHouseGoal"),
        )
        ebdi.confirm(w, a, p)
        self.assertEqual(p["intention"]["minutes"], 0)
        a["action"] = a["assignment"]
        for i in range(16):
            ebdi.confirm(w, a, p)
        self.assertEqual(w["homes"][0]["condition"], 71.15)
        self.assertEqual(len(w["lab"]["events"]), 1)
