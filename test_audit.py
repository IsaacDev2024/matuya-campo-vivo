from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from campo.live import World
from campo.history import History
from campo import initiatives
from deploy import application


class Audit(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "world.json"
        self.obj = World(path, population=50, regional=True, expand=True, realism=True)
        self.db = path.with_suffix(".sqlite")
        self.obj.history = History(self.db)
        self.addCleanup(self.obj.close)
        self.client = application(self.obj, None).test_client()

    def test_cutoff_scoring_and_restart(self):
        obj = self.obj
        obj.state["minute"] = 598
        obj.advance()
        r = self.client.get("/biography?id=1").json
        self.assertEqual(r["minute"], 599)
        self.assertTrue(r["rows"])
        obj.advance()
        q = self.client.get("/biography?id=1&minute=599").json
        self.assertEqual(q["rows"], r["rows"])
        for a in obj.state["farmers"]:
            for key in ("winner", "alternate"):
                if a.get(key):
                    self.assertAlmostEqual(a[key][0], sum(a[key][1:]))
        reloaded = History(self.db)
        try:
            self.assertEqual(
                reloaded.journal.report(obj.state, r["day"], 599, 1)["rows"], r["rows"]
            )
        finally:
            reloaded.db.close()
        self.assertEqual(self.client.get("/biography?minute=1440").status_code, 400)
        self.assertEqual(self.client.get("/biography?day=0").status_code, 400)
        self.assertFalse(self.client.get("/biography?id=1&minute=598").json["rows"])

    def test_both_sides_and_retention(self):
        w = self.obj.state
        w["minute"] = 599
        self.obj.advance()
        w = self.obj.state
        a, b = w["farmers"][0], w["farmers"][-1]
        w["lab"]["meetings"] = [(a["id"], b["id"], "A", "B")]
        journal = self.obj.history.journal
        journal.record(w, {f["id"]: f for f in w["farmers"]})
        journal.flush(w["day"])
        for i in (a["id"], b["id"]):
            rows = self.client.get("/biography?id=" + str(i)).json["rows"]
            self.assertTrue(
                any(
                    e["text"].endswith("· B")
                    for r in rows
                    if r["id"] == i
                    for e in r["events"]
                )
            )
        journal.record(w, {f["id"]: f for f in w["farmers"]})
        journal.flush(w["day"] + journal.days)
        self.assertFalse(self.client.get("/biography").json["rows"])

    def test_legacy_macro_and_past(self):
        self.obj.state["minute"] = 1079
        self.obj.advance()
        self.obj.history.db.execute("DELETE FROM traza_besa")
        self.assertFalse(self.client.get("/biography?minute=1079").json["daily"])
        d = self.client.get("/biography?id=1").json
        self.assertIn("saldo_um", d["macro"])
        self.assertTrue(d["daily"])
        self.assertFalse(d["rows"])

    def test_one_contract_per_hire(self):
        w = self.obj.state
        w["minute"] = 359
        w["land"]["day"] = 0
        for a in w["farmers"]:
            a["cash"] = 100
        for _ in range(3):
            self.obj.advance()
        w = self.obj.state
        employees = [a for a in w["farmers"] if a["employer"]]
        self.assertTrue(employees)
        a = employees[0]
        for u in (a["id"], a["employer"]):
            rows = self.client.get("/biography?id=" + str(u)).json["rows"]
            items = [
                e
                for r in rows
                if r["id"] == u
                for e in r["events"]
                if e["kind"] == "contrato" and e["actor"] == a["id"]
            ]
            self.assertEqual(len(items), 1)

    def test_trajectory_has_only_prior_days(self):
        self.obj.state["minute"] = 1437
        for _ in range(2):
            self.obj.advance()
        self.assertFalse(self.client.get("/biography?id=1").json["trajectory"])
        self.obj.advance()
        d = self.client.get("/biography?id=1").json
        self.assertEqual(d["trajectory"][0]["day"], d["day"] - 1)
        self.assertEqual(sum(d["trajectory"][0]["actions"].values()), 2)

    def test_town_and_workshop(self):
        obj = self.obj
        obj.state["lab"]["flags"].update(initiatives=True, council=True, workshops=True)
        obj.state["minute"] = 329
        obj.advance()
        w = obj.state
        l = w["lab"]
        people = {a["id"]: a for a in w["farmers"]}
        self.assertIn(l["leader"], people)
        self.assertTrue(l["people"]["1"]["goal"])
        a, b = w["farmers"][0], w["farmers"][-1]
        b["action"] = initiatives.SHIFT
        l["shops"] = {str(a["id"]): dict(sales=0, wages=0)}
        l["shifts"] = [
            dict(worker=b["id"], owner=a["id"], wage=3, minutes=89, day=w["day"])
        ]
        prev = a["cash"] + b["cash"]
        initiatives.account(w, people)
        initiatives.account(w, people)
        self.assertAlmostEqual(a["cash"] + b["cash"], prev + 5)
        self.assertEqual(l["shops"][str(a["id"])]["wages"], 3)
