from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from campo.live import World
from campo import lifecourse as lc, families, dynamics
from campo.history import History
from deploy import application


class Course(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "w.json"
        self.obj = World(path, population=50, regional=True, expand=True, realism=True)
        self.addCleanup(self.obj.close)
        self.obj.history = History(path.with_suffix(".sqlite"))
        self.client = application(self.obj, None).test_client()
        self.w = self.obj.state
        self.w["lab"]["flags"].update(demography=True, relations=True, initiatives=True)
        self.h = self.w["homes"][0]

    def test_mix(self):
        children = [r for h in self.w["homes"] for r in h["relatives"] if r["age"] < 18]
        for lo, hi in [(0, 2), (2, 6), (6, 12), (12, 18)]:
            self.assertEqual(
                {r["sex"] for r in children if lo <= r["age"] < hi}, {"F", "M"}
            )
        previous = [(r["uid"], r["sex"], r["birthday"]) for r in children]
        lc.setup(self.w)
        self.assertEqual(
            previous, [(r["uid"], r["sex"], r["birthday"]) for r in children]
        )

    def test_gestation(self):
        w = self.w
        self.h.update(dueDay=w["day"] + 1, expectedParents=["C1", "C3"])
        start = len(self.h["relatives"])
        dynamics.population(w)
        self.assertEqual(len(self.h["relatives"]), start)
        w["day"] += 1
        dynamics.population(w)
        self.assertEqual(len(self.h["relatives"]), start + 1)
        self.assertEqual(self.h["relatives"][-1]["parents"], ["C1", "C3"])
        self.assertNotIn("dueDay", self.h)

    def test_newborn(self):
        w, h = self.w, self.h
        dynamics.birth(w, h)
        a = h["relatives"][-1]
        self.assertEqual(a["birthday"], w["day"] + 365)
        self.assertEqual(families.needs(a), 300)
        w["day"] += 1
        lc.birthdays(w)
        self.assertEqual(a["age"], 0)
        a["birthday"] = w["day"]
        lc.birthdays(w)
        self.assertEqual(a["age"], 1)
        self.assertEqual(lc.stage(17), "Adolescencia")

    def test_continuity(self):
        w, h = self.w, self.h
        r = h["relatives"][0]
        r.update(age=17, birthday=w["day"] + 1, school=321, skill=0.42)
        old = r["uid"]
        w["minute"] = 1439
        self.obj.advance()
        self.assertEqual(len(self.obj.state["farmers"]), 301)
        self.assertFalse(
            any(r["uid"] == old for r in self.obj.state["homes"][0]["relatives"])
        )
        self.obj.state["minute"] = 1439
        self.obj.advance()
        a = next(a for a in self.obj.state["farmers"] if a["uid"] == old)
        self.assertEqual(a["school"], 321)
        self.assertEqual(self.obj.state["lab"]["people"][str(a["id"])]["skill"], 0.42)
        k = self.obj.state["tick"]
        events = self.client.get(f"/milestones?uid={old}&tick={k}").json
        self.assertTrue({"cumpleaños", "incorporación"} <= {e[3] for e in events})

    def test_adulthood_keeps_district_through_hiring(self):
        w = self.w
        # La identidad ya está registrada como familiar en el motor BESA.
        expected = {}
        for district in sorted({h["district"] for h in w["homes"]}):
            child = next(
                r
                for h in w["homes"] if h["district"] == district
                for r in h["relatives"] if r["role"].startswith("Hij")
            )
            child.update(age=17, birthday=w["day"] + 1)
            expected[child["uid"]] = district
        w["minute"] = 1439
        self.obj.advance()
        midnight = self.obj.state
        self.assertEqual(
            {a["uid"]: a["district"] for a in midnight["farmers"] if a["uid"] in expected},
            expected,
        )
        midnight["minute"] = 359
        self.obj.advance()
        morning = self.obj.state
        self.assertEqual(morning["land"]["day"], morning["day"])
        workers = {a["id"]: a for a in morning["farmers"]}
        links = {(e["a"], e["b"]) for e in morning["society"]["links"]}
        for a in workers.values():
            if a["uid"] in expected:
                self.assertEqual(a["district"], expected[a["uid"]])
                for b in workers.values():
                    if a is not b and b["district"] == a["district"]:
                        self.assertIn(tuple(sorted((a["id"], b["id"]))), links)
            if a["employer"]:
                self.assertEqual(workers[a["employer"]]["district"], a["district"])

    def test_archive(self):
        self.w["minute"] = 329
        self.obj.advance()
        snap = self.client.get("/census").json
        k = snap["tick"]
        self.assertEqual(snap["frames"][0][0], k)
        self.assertEqual(
            len(snap["residents"]), len({x["uid"] for x in snap["residents"]})
        )
        self.assertTrue(any(r.get("project") for r in snap["residents"]))
        self.obj.advance()
        self.assertEqual(
            self.client.get(f"/census?tick={k}").json["residents"], snap["residents"]
        )
        self.assertTrue(self.client.get(f"/frozen?tick={k}").json["paused"])
        self.assertEqual(self.client.get("/frozen?tick=99999999").status_code, 404)
        self.assertEqual(self.client.post("/frozen").status_code, 405)
        self.assertEqual(self.obj.state["tick"], k + 1)

    def test_planning(self):
        w = self.w
        a = w["farmers"][0]
        p = w["lab"]["people"][str(a["id"])]
        p.update(experience={"setbacks": 4}, skill=0, curiosity=0.9)
        a.update(cash=30, stress=0, connection=100)
        w["minute"] = 330
        lc.plan(w, {b["id"]: b for b in w["farmers"]})
        self.assertEqual(p["project"]["mode"], "Formación práctica")
        a.update(absent=False, careDuty=True, houseTask=0, assignment="", outing="")
        w["minute"] = 840
        lc.assign(w, {a["id"]: a})
        self.assertEqual(a["assignment"], "")
        a["careDuty"] = False
        lc.assign(w, {a["id"]: a})
        self.assertEqual(a["assignment"], "Formación práctica")
