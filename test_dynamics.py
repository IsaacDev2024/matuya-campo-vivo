from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from campo import dynamics as dy, lab
from campo.live import World
from campo.history import History
from ops.policy import compare


class Dynamics(TestCase):
    def setUp(self):
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.path = Path(root.name) / "w.json"
        self.world = World(
            self.path,
            population=50,
            regional=True,
            expand=True,
            realism=True,
            bridge=object(),
        )
        self.w = self.world.state
        self.w["paused"] = True
        self.d = self.w["lab"]["dynamics"]

    def test_balance(self):
        w = self.w
        owners = [z["owner"] for z in w["plots"]]
        homes = sorted((h["x"], h["y"]) for h in w["homes"])
        lab.configure(w, dict(key="balance", value=True))
        self.assertEqual(len(self.d["swaps"]), 6)
        self.assertEqual(owners, [z["owner"] for z in w["plots"]])
        self.assertEqual(homes, sorted((h["x"], h["y"]) for h in w["homes"]))
        self.assertEqual(
            len(
                {
                    a["home"]
                    for a in w["farmers"]
                    if a["titles"] and w["homes"][a["home"] - 1]["rural"]
                }
            ),
            6,
        )
        with self.assertRaises(ValueError):
            dy.balance(w)
        dy.ages(w)
        self.assertTrue(all(18 <= a["age"] <= 79 for a in w["farmers"]))
        self.assertAlmostEqual(sum(dy.ECV["weights"]), 1)
        for seed in (381, 382, 383):
            w["lab"]["seed"] = seed
            dy.assign_ages(w)
            for h in w["homes"]:
                family = h["relatives"] + [
                    a for a in w["farmers"] if a["home"] == h["id"]
                ]
                for a in family:
                    if a["role"] in ("Papá", "Mamá"):
                        self.assertTrue(
                            all(
                                r["age"] + 16 <= a["age"]
                                for r in family
                                if r["role"].startswith("Hij")
                            )
                        )
                        self.assertTrue(
                            all(
                                r["age"] >= a["age"] + 16
                                for r in family
                                if r["role"].startswith("Abuel")
                            )
                        )

    def test_inheritance(self):
        w = self.w
        a = next(a for a in w["farmers"] if a["titles"])
        money = sum(p["cash"] for p in w["farmers"])
        titles = sum(p["titles"] for p in w["farmers"])
        self.assertTrue(dy.death(w, a))
        self.assertEqual(len(w["farmers"]), 299)
        self.assertEqual(sum(p["titles"] for p in w["farmers"]), titles)
        self.assertAlmostEqual(sum(p["cash"] for p in w["farmers"]), money)
        self.assertNotIn(str(a["id"]), w["lab"]["people"])
        w["homes"][0]["relatives"][0]["age"] = 18
        dy.population(w)
        self.assertEqual(len(w["farmers"]), 300)

    def test_life_restart(self):
        w = self.w
        choices = [a for a in w["farmers"] if a["role"] == "Hija adulta"]
        a, b = choices[:2]
        dy.vivienda.register(w)
        w["lab"]["titlesInitialized"] = True
        self.assertTrue(dy.wedding(w, a, b))
        self.assertFalse(dy.wedding(w, a, b))
        h = w["homes"][-1]
        self.assertIn(h["deed"]["owner"], (a["uid"], b["uid"], dy.vivienda.PUBLIC))
        dy.birth(w, h)
        self.assertEqual(h["target"], 300)
        self.assertEqual(len(h["members"]), 2)
        w["lab"]["flags"].update(relations=True, demography=True)
        w["minute"] = 1079
        self.world.save()
        obj = World(self.path, regional=True, expand=True, realism=True)
        try:
            obj.history = History(self.path.with_suffix(".sqlite"))
            obj.advance()
            self.assertEqual(
                obj.history.db.execute("select count(*) from movilidad").fetchone()[0],
                121,
            )
            obj.state["minute"] = 1439
            obj.advance()
            self.assertEqual(len(obj.state["homes"]), 121)
            self.assertFalse(obj.history.error)
        finally:
            obj.close()

    def test_conflict(self):
        w = self.w
        w["lab"]["flags"]["relations"] = True
        dy.feedback(w, 1, 2, True)
        self.assertIn("1-2", self.d["tensions"])
        dy.feedback(w, 1, 2, False)
        self.assertFalse(self.d["tensions"])
        self.assertEqual(self.d["influence"]["2"], 1)

    def test_mobility(self):
        w = self.w
        dy.ledger(w)
        self.assertAlmostEqual(
            sum(h["capital"] for h in w["homes"]),
            sum(a["titles"] for a in w["farmers"]) * w["land"]["price"],
        )
        self.assertTrue(0.2 <= self.d["share"] <= 1)
        self.assertEqual(self.d["up"], 0)
        poorest = min(w["homes"], key=lambda h: h["net"])
        next(a for a in w["farmers"] if a["home"] == poorest["id"])["cash"] += 5000
        dy.ledger(w)
        self.assertEqual(poorest["quintile"], 5)
        self.assertGreater(self.d["up"], 0)

    def test_policy(self):
        with self.assertRaises(ValueError):
            compare(dict(start=0), dict(start=1))

    def test_encounters(self):
        w = self.w
        a, b = w["farmers"][0], w["farmers"][6]
        b.update(x=a["x"], y=a["y"])
        for day in (1, 1, 2, 3):
            w["day"] = day
            dy.encounter(w, a, b)
        self.assertEqual(w["lab"]["counts"]["amistad"], 1)
        self.assertEqual(w["lab"]["people"][str(a["id"])]["contacts"][0], b["id"])

    def test_five_year_demographic_account(self):
        """Solo cierres demográficos. El resto de la jornada queda congelado."""
        from campo import families

        w = self.w
        dy.balance(w)
        dy.ages(w)
        w["minute"] = 0
        d = self.d

        def count():
            return len(w["farmers"]) + sum(len(h["relatives"]) for h in w["homes"])

        initial = count()
        cash = sum(a["cash"] for a in w["farmers"])
        for _ in range(365 * 5):
            w["day"] += 1
            w["tick"] += 1440
            dy.population(w)
            families.schedule(w)
            self.assertEqual(count(), initial + d["births"] - d["deaths"])
            self.assertEqual(
                len(
                    {a["uid"] for a in w["farmers"]}
                    | {r["uid"] for h in w["homes"] for r in h["relatives"]}
                ),
                count(),
            )
            self.assertEqual(
                sorted(i for h in w["homes"] for i in h["members"]),
                sorted(a["id"] for a in w["farmers"]),
            )
        self.assertGreater(d["births"], 0)
        self.assertGreater(d["deaths"], 0)
        self.assertAlmostEqual(sum(a["cash"] for a in w["farmers"]), cash)
        self.assertEqual(len(w["homes"]), 120 + d["weddings"])
        print(
            "Cinco años demográficos",
            count(),
            len(w["farmers"]),
            d["births"],
            d["deaths"],
            d["weddings"],
        )
