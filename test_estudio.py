"""Regresiones de la extensión social sobre mundos aislados con núcleo BESA."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from campo.live import World
from campo.history import History
from campo import memoria, oficios, territorio, dynamics
from deploy import application


class Study(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "world.json"
        obj = self.obj = World(
            path, population=50, regional=True, expand=True, realism=True
        )
        self.addCleanup(obj.close)
        obj.history = History(path.with_suffix(".sqlite"))
        self.client = application(obj, None).test_client()
        obj.state["minute"] = 329
        obj.advance()
        self.w = obj.state
        self.v = self.w["village"]
        self.by = {a["uid"]: a for a in self.w["farmers"]}

    def test_unique_and_term(self):
        v = self.v
        self.assertEqual(len(v["contracts"]), len(oficios.JOBS))
        contracts = [c["uid"] for c in v["contracts"].values()]
        self.assertEqual(len(contracts), len(set(contracts)))
        self.assertFalse(
            set(contracts) & set(self.w["lab"]["socialBook"]["staff"].values())
        )
        for job, c in v["contracts"].items():
            self.assertEqual(c["until"] - c["start"], 28)
            self.assertEqual(self.by[c["uid"]]["contract"], job)
            self.assertTrue(self.by[c["uid"]]["age"] < 68)
        self.w["day"] += 29
        oficios.recruit(self.w, {a["id"]: a for a in self.by.values()})
        self.assertTrue(
            all(c["start"] == self.w["day"] for c in v["contracts"].values())
        )

    def test_arrears(self):
        c = self.v["contracts"]["Medicina"]
        a = self.by[c["uid"]]
        gov = self.w["society"]["state"]
        gov.update(enabled=True, budget=0)
        a["action"] = "En camino"
        oficios.account(self.w)
        self.assertNotIn(c["uid"], self.v["due"])
        a["action"] = oficios.JOBS["Medicina"][-1]
        oficios.account(self.w)
        a["action"] = "Descansando"
        self.w["minute"] = 1020
        oficios.account(self.w)
        self.assertEqual(self.v["due"][c["uid"]], 4)
        gov["budget"] = 1
        before = a["cash"]
        oficios.account(self.w)
        self.assertAlmostEqual(a["cash"] + gov["budget"], before + 1)
        self.assertAlmostEqual(a["cash"], before + 0.04)
        self.assertNotIn(c["uid"], self.v["due"])

    def test_construction_and_repairs(self):
        a = next(iter(self.by.values()))
        gov = self.w["society"]["state"]
        gov.update(budget=0, enabled=True)
        v = self.v
        task = v["tasks"]["Carpintería"] = dict(name="H1", home=1, work=0)
        territorio.repair(self.w, "Carpintería", task, a)
        self.assertEqual(task["work"], 0)
        gov["budget"] = 20
        for _ in range(90):
            territorio.repair(self.w, "Carpintería", task, a)
        self.assertEqual(gov["budget"], 17)
        self.assertEqual(self.w["homes"][0]["condition"], 100)
        task = v["tasks"]["Construcción"] = dict(
            name="Casa", lot=0, x=-25, y=13.5, work=0
        )
        for _ in range(360):
            territorio.repair(self.w, "Construcción", task, a)
        self.assertEqual(v["ready"], 0)
        self.assertEqual(gov["budget"], 5)
        self.assertEqual(len(set(dynamics.SITES)), len(dynamics.SITES))

    def test_history_and_sample(self):
        k = self.w["tick"]
        a = next(iter(self.by))
        self.obj.state["minute"] = 419
        self.obj.advance()
        self.obj.advance()
        data = self.client.get(f"/study?uid={a}&tick={k}").json
        self.assertEqual(data["minute"], 330)
        self.assertTrue(all(r["tick"] <= k for r in data["timeline"]))
        self.assertTrue(all(row[0] <= k for row in data["milestones"]))
        self.assertLessEqual(len(set(data["sample"])), 16)
        self.assertEqual(
            data["sample"], self.client.get(f"/study?tick={k}").json["sample"]
        )
        kid = next(r for r in data["roster"] if r["age"] == 8)
        self.assertEqual(
            self.client.get("/study?uid=" + kid["uid"]).json["person"]["action"],
            "En la escuela",
        )
        self.assertEqual(self.client.get("/study?tick=-1").status_code, 400)
        self.assertEqual(self.client.get("/study?uid=R000000").status_code, 404)
        self.assertEqual(self.client.get("/study?tick=999999999").status_code, 404)

    def test_loss_and_choice(self):
        h = self.w["homes"][0]
        a = next(a for a in self.by.values() if a["home"] == h["id"])
        score = {"Descanso voluntario": 0}
        before = memoria.weigh(self.w, a, score.copy())
        memoria.grief(self.w, h, "R999")
        after = memoria.weigh(self.w, a, score.copy())
        self.assertGreater(
            after["Descanso voluntario"]["adjust"],
            before["Descanso voluntario"]["adjust"],
        )
        self.assertEqual(
            after["Descanso voluntario"]["noise"],
            before["Descanso voluntario"]["noise"],
        )
        self.assertEqual(memoria.entropy([1, 1]), 1)
        self.assertEqual(memoria.entropy([0, 0]), 0)
        self.assertEqual(memoria.entropy([4]), 0)

    def test_budget_and_inheritance(self):
        w = self.w
        people = {a["id"]: a for a in self.by.values()}
        h = next(h for h in w["homes"] if len(h["members"]) > 1)
        a = people[h["members"][0]]
        a.update(age=70, cash=100)
        gov = w["society"]["state"]
        gov.update(enabled=True, budget=200)
        w.update(minute=0)
        before = sum(b["cash"] for b in self.by.values()) + gov["budget"]
        oficios.prepare(w, people)
        self.assertIn(a["uid"], self.v["pensioners"])
        self.assertAlmostEqual(
            before, sum(b["cash"] for b in self.by.values()) + gov["budget"]
        )
        self.v["due"][a["uid"]] = 78
        self.assertTrue(dynamics.death(w, a))
        self.assertNotIn(a["uid"], self.v["due"])
        self.assertEqual(sum(self.v["due"].values()), 78)

    def test_services_and_breakdown(self):
        v = self.v
        v["assets"]["Red eléctrica"]["condition"] = 0
        self.w["day"] += 1
        territorio.start(self.w)
        self.assertEqual(v["power"], 0)
        self.assertEqual(v["outages"], len(self.w["homes"]))
        self.assertIn("Electricidad", v["tasks"])
        self.assertEqual(
            sum(z["homes"] for z in v["zones"].values()), len(self.w["homes"])
        )

    def test_disable(self):
        self.w["lab"]["flags"].update(
            careers=False, infrastructure=False, psychology=False
        )
        self.obj.advance()
        w = self.obj.state
        self.assertFalse(any(a.get("contract") for a in w["farmers"]))
        self.assertFalse(w["village"]["working"])
        self.assertEqual(territorio.service(w, "Mercado"), 100)
        self.assertEqual(memoria.weigh(w, w["farmers"][0], {}), {})
