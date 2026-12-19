"""Banco de alimentos y registro de faltantes (bandera sinMagia)."""

from unittest import TestCase

from campo import banco


def world(flag=True, gobierno=False):
    farmers = [
        dict(id=1, uid="C1", home=1, energy=80),
        dict(id=2, uid="C2", home=2, energy=80, absent=True),
        dict(id=3, uid="C3", home=3, energy=80),
        dict(id=4, uid="C4", home=4, energy=80),
    ]
    homes = [
        dict(id=i, food=dict(day=10, need=6.0, garden=1.0, received=4.0, missing=m), relatives=[])
        for i, m in ((1, 1.0), (2, 2.0), (3, 0.0), (4, 0.5))
    ]
    return dict(
        day=10,
        minute=1020,
        tick=1,
        farmers=farmers,
        homes=homes,
        lab=dict(
            flags=dict(sinMagia=flag, gobierno=gobierno),
            seed=1,
            people={"1": {"ill": 0}, "2": {"ill": 0}, "3": {"ill": 0}, "4": {"ill": 99}},
            outbox=[],
            events=[],
            counts={},
        ),
        society=dict(state=dict(enabled=True)),
    )


class Bank(TestCase):
    def test_off_changes_nothing(self):
        w = world(flag=False)
        self.assertIsNone(banco.attend(w))
        self.assertNotIn("banco", w)
        self.assertEqual(w["homes"][0]["food"]["missing"], 1.0)

    def test_only_households_that_go_are_served(self):
        w = world()
        row = banco.attend(w)
        food = [h["food"] for h in w["homes"]]
        # H1 tiene quien vaya: recibe su faltante y la necesidad queda cubierta.
        self.assertEqual(food[0]["missing"], 0.0)
        self.assertAlmostEqual(food[0]["received"], 5.0)
        self.assertAlmostEqual(food[0]["bank"], 1.0)
        # H2 está fuera y H4 enfermo: el banco no se entera y el faltante sigue en casa.
        self.assertEqual(food[1]["missing"], 2.0)
        self.assertEqual(food[3]["missing"], 0.5)
        self.assertEqual(row["homes"], 1)
        self.assertEqual(row["unreached"], 2)
        self.assertAlmostEqual(row["unreachedKg"], 2.5)
        kinds = [e["kind"] for e in w["lab"]["outbox"]]
        self.assertEqual(kinds.count("faltante"), 3)

    def test_every_kilo_has_a_source(self):
        w = world()
        banco.attend(w)
        b = w["banco"]
        # Nada sale de la nada: lo entregado salió de la existencia, y lo que faltaba vino de fuera.
        self.assertAlmostEqual(b["external"] - b["delivered"], b["stock"])
        self.assertGreaterEqual(b["stock"], 0)
        self.assertAlmostEqual(b["days"][-1]["external"], 1.0)

    def test_government_learns_only_from_weekly_report(self):
        w = world(gobierno=True)
        banco.attend(w)
        g = w.get("gobierno", {})
        self.assertFalse(g.get("faltantes"))
        for day in range(11, 18):
            w["day"] = day
            for h in w["homes"]:
                h["food"].update(day=day, missing=1.0, received=4.0)
            banco.attend(w)
        reports = w["gobierno"]["faltantes"]
        self.assertEqual(len(reports), 1)
        r = reports[0]
        self.assertEqual(r["item"], "alimentación")
        self.assertEqual(r["since"], 10)
        # Solo H1 y H3 fueron al banco; H2 (fuera) y H4 (enfermo) no aparecen.
        self.assertEqual(r["homes"], 2)
        self.assertAlmostEqual(r["kg"], 1.0 + 7 * 2.0)

    def test_self_sufficiency_counts_bank_and_unreached(self):
        w = world()
        banco.attend(w)
        s = banco.summary(w)
        self.assertAlmostEqual(s["needKg"], 24.0)
        self.assertAlmostEqual(s["selfSufficiency"], 1 - (1.0 + 2.5) / 24.0)
