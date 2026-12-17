import tempfile
import unittest
from pathlib import Path
from campo.live import World
from campo import lab, perception, livelihoods, commons
from campo.evidence import climate
from campo.history import History


class Realism(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name) / "world.json"
        self.world = World(
            self.path,
            regional=True,
            expand=True,
            realism=True,
            population=50,
            bridge=object(),
        )
        self.w = w = self.world.state
        self.l = w["lab"]
        self.people = {a["id"]: a for a in w["farmers"]}
        self.a = w["farmers"][0]
        self.h = w["homes"][self.a["home"] - 1]
        self.i = next(
            i
            for i, z in enumerate(w["plots"])
            if z["owner"] and z["owner"] != self.a["id"] and z["crop"] != "empty"
        )
        self.z = w["plots"][self.i]

    def test_alerts(self):
        w = self.w
        for a in self.people.values():
            a.update(x=0, y=0, indoors=True)
        self.z.update(alert=True, pest=True)
        perception.register(w, self.i)
        c = self.l["cases"][str(self.i)]
        perception.prepare(w, self.people)
        self.assertFalse(c["known"])
        self.a.update(x=self.z["x"], y=self.z["y"], indoors=False)
        perception.prepare(w, self.people)
        self.assertIn(self.i, self.a["reports"])
        self.assertTrue(self.l["mail"])
        w["tick"] += 26
        perception.prepare(w, self.people)
        b = self.people[self.z["owner"]]
        msg = c["known"][str(b["id"])].copy()
        perception.inform(w, c, b, self.people, self.a["id"], self.a["id"], 1)
        self.assertEqual(msg, c["known"][str(b["id"])])
        self.assertEqual(c["duplicates"], 1)
        lab.configure(w, dict(key="mode", value="B"))
        perception.prepare(w, self.people)
        self.assertNotIn(self.i, b["reports"])
        self.assertFalse(self.l["mail"])
        self.world.edit(dict(op="urgent", plot=self.i))
        perception.prepare(w, self.people)
        self.assertIn(self.i, b["reports"])

    def test_lease(self):
        self.a["cash"] = 10
        owner = self.people[self.z["owner"]]
        total = self.a["cash"] + owner["cash"]
        cmd = dict(key="lease", plot=self.i, owner=owner["id"], value=self.a["id"])
        lab.configure(self.w, cmd)
        self.assertAlmostEqual(total, self.a["cash"] + owner["cash"])
        with self.assertRaises(ValueError):
            lab.configure(self.w, cmd)
        self.w["tick"] += 7 * 1440
        livelihoods.day(self.w, self.people)
        self.assertFalse(self.z["tenant"])

    def test_credit(self):
        w = self.w
        for a in w["farmers"]:
            a["cash"] = 0
        self.h["food"] = dict(missing=5)
        shop = w["shop"]["cash"] = 100
        livelihoods.credit(w, self.h, self.people)
        self.assertEqual(self.h["debt"], 6)
        self.assertAlmostEqual(
            shop, w["shop"]["cash"] + sum(a["cash"] for a in w["farmers"])
        )
        w.update(day=w["day"] + 7, minute=360)
        livelihoods.day(w, self.people)
        self.assertAlmostEqual(self.h["overdue"], 4)
        self.a["cash"] += 8
        livelihoods.day(w, self.people)
        self.assertEqual(w["shop"]["cash"], shop)
        self.assertFalse(self.l["debts"])

    def test_escrow(self):
        w = self.w
        for h in w["homes"]:
            h.update(
                food=dict(need=1, missing=0), receipt=dict(sold=0, earned=0, loss=0)
            )
        self.h["pantry"]["rice"] = 18
        self.a["cash"] = 60
        self.h["x"] = 50

        def total():
            return (
                sum(a["cash"] for a in w["farmers"])
                + sum(b["cash"] for b in self.l["buyers"])
                + self.l["economics"]["escrow"]
                - self.l["economics"]["exports"]
            )

        before = total()
        livelihoods.exchange(w)
        self.assertGreater(self.h["receivable"], 0)
        self.assertAlmostEqual(total(), before)
        w.update(day=w["day"] + 2, minute=360)
        self.l["flags"]["closure"] = True
        livelihoods.day(w, self.people)
        self.assertTrue(self.l["pending"])
        w["day"] += 1
        livelihoods.day(w, self.people)
        self.assertFalse(self.l["pending"])
        self.assertAlmostEqual(total(), before)

    def test_weather_and_vote(self):
        w = self.w
        rain = sum(climate(dict(w, day=i))["rain"] for i in range(1, 40))
        self.l["flags"]["drought"] = True
        self.assertAlmostEqual(
            sum(climate(dict(w, day=i))["rain"] for i in range(1, 40)),
            rain * 0.15,
            delta=0.3,
        )
        commons.propose(w)
        gov = w["society"]["state"]
        gov.update(enabled=True, budget=22)
        self.l["board"].update(attendees=list(range(12)), yes=9, no=3)
        w["minute"] = 839
        commons.day(w, self.people)
        commons.day(w, self.people)
        self.assertEqual(gov["budget"], 4)

    def test_replay(self):
        w = self.w
        self.z.update(alert=True)
        perception.register(w, self.i)
        c = self.l["cases"][str(self.i)]
        perception.inform(w, c, self.a, self.people)
        self.world.save()
        obj = World(self.path, regional=True, expand=True, realism=True)
        try:
            self.assertEqual(self.l["mail"], obj.state["lab"]["mail"])
            self.assertEqual(c, obj.state["lab"]["cases"][str(self.i)])
            obj.history = History(self.path.with_suffix(".sqlite"))
            obj.advance()
            obj.edit(dict(op="remove", id=300))
            obj.edit(dict(op="add", plot=1))
            obj.advance()
            self.assertEqual(len(obj.state["lab"]["people"]), 300)
            self.assertIn("301", obj.state["lab"]["people"])
            self.assertFalse(obj.history.error)
            self.assertGreater(
                obj.history.db.execute("select count(*) from decisiones").fetchone()[0],
                0,
            )
        finally:
            obj.close()

    def test_mobility_and_adulthood(self):
        w = self.w
        w.update(day=1, minute=330)
        self.l["flags"].update(migration=True, households=False)
        for a in self.people.values():
            a["cash"] = 0 if a["home"] == self.h["id"] else 100
            self.l["people"][str(a["id"])]["attachment"] = 1
        self.a.update(age=30, titles=0)
        p = self.l["people"][str(self.a["id"])]
        p["attachment"] = 0
        kid = self.h["relatives"][0]
        kid["age"] = 18
        lab.before(w)
        self.assertTrue(self.a["absent"])
        self.assertIn("path", kid)
        for day in range(2, 9):
            w.update(day=day, minute=0)
            lab.before(w)
        self.assertFalse(self.a["absent"])
        self.assertEqual(self.l["remittances"], 18)
        self.assertEqual(len(w["farmers"]), 300)

    def test_relief_once(self):
        from campo import families, households

        w = self.w
        for a in self.people.values():
            a.update(action="En espera", absent=False)
        for h in w["homes"]:
            h["provided"] = h["target"]
        self.h["provided"] = 0
        b = next(b for b in self.people.values() if b["home"] != self.h["id"])
        for i in self.h["members"]:
            self.people[i]["absent"] = True
            self.l["people"][str(i)]["contacts"] = [b["id"]]
        self.l["people"][str(b["id"])]["solidarity"] = 1
        w["minute"] = 400
        households.negotiate(w, self.people)
        self.assertEqual(b["helpHome"], self.h["id"])
        self.assertEqual(sum(a["careDuty"] for a in self.people.values()), 1)
        b["action"] = "Cuidando"
        households.account(w)
        families.count(w)
        self.assertEqual(self.h["provided"], 1)
        self.assertEqual(sum(self.l["favors"].values()), 1)

    def test_pass_expires(self):
        w = self.w
        self.z.update(fenced=True, alert=True)
        owner = self.people[self.z["owner"]]
        self.l["people"][str(owner["id"])]["solidarity"] = 1
        for a in self.people.values():
            a.update(indoors=False, x=0, y=0)
        perception.register(w, self.i)
        c = self.l["cases"][str(self.i)]
        perception.inform(w, c, self.a, self.people)
        w["tick"] += 10
        perception.prepare(w, self.people)
        self.assertIn(self.i, self.a["passes"])
        w["tick"] += 91
        perception.prepare(w, self.people)
        self.assertNotIn(self.i, self.a["passes"])

    def test_water_limits(self):
        w = self.w
        w.update(minute=0)
        w["rural"].update(stored=1, used=0, limit=3)
        commons.day(w, self.people)
        self.assertEqual(self.l["withoutWater"], 100)
        self.assertEqual(w["rural"]["stored"], 0)
        w["rural"]["stored"] = 2
        for z in w["plots"]:
            z.update(dry=True, water=12)
        self.z["water"] = 1
        self.l["policy"] = "emergency"
        commons.assign(w, self.people)
        self.assertFalse(self.z["blocked"])
        self.assertEqual(
            sum(not z["blocked"] for z in w["plots"] if z["crop"] != "empty"), 2
        )

    def test_snapshot_metrics(self):
        from ops.scenarios import households

        rows = list(households(self.w))
        self.assertEqual(len(rows), 120)
        self.assertEqual(sum(row["rural"] for row in rows), 12)
        self.assertEqual(
            sum(row["titles"] for row in rows),
            sum(bool(z["owner"]) for z in self.w["plots"]),
        )

    def test_weights(self):
        import io
        from ops.calibrate import summarize

        out = io.StringIO()
        summarize(
            [
                dict(
                    fuente="ensayo",
                    periodo="2025",
                    dominio="simulado",
                    unidad="persona",
                    indicador="minutos",
                    peso=p,
                    valor=x,
                )
                for p, x in [(1, 0), (3, 60)]
            ],
            out,
        )
        self.assertIn("0.75,45.0,60.0", out.getvalue())
