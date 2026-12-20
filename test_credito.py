"""Crédito formal de la tesis: umbral, monto, 12 cuotas sin interés."""

from unittest import TestCase

from campo import credito


def world(cash=5.0):
    farmers = [dict(id=1, uid="C1", home=1, age=40, cash=cash), dict(id=2, uid="C2", home=1, age=12, cash=0.0)]
    return dict(day=10, tick=1, minute=540, farmers=farmers, homes=[dict(id=1, members=[1, 2])],
                lab=dict(seed=1, flags=dict(creditoFormal=True, sinMagia=True), events=[], outbox=[], counts={}, people={}))


class Loan(TestCase):
    def test_poor_family_gets_the_thesis_loan(self):
        w = world()
        credito.day(w)
        self.assertAlmostEqual(w["farmers"][0]["cash"], 5 + 160)
        self.assertIn("1", credito.bank(w)["loans"])

    def test_family_with_money_does_not_ask(self):
        w = world(cash=30)
        credito.day(w)
        self.assertFalse(credito.bank(w)["loans"])

    def test_twelve_monthly_instalments_without_interest(self):
        w = world()
        credito.day(w)
        paid = 0.0
        for _ in range(12):
            w["day"] = credito.bank(w)["loans"].get("1", {}).get("next", w["day"])
            before = w["farmers"][0]["cash"]
            credito.collect(w, w["homes"][0], {a["id"]: a for a in w["farmers"]})
            paid += before - w["farmers"][0]["cash"]
        self.assertAlmostEqual(paid, 160, places=6)
        self.assertNotIn("1", credito.bank(w)["loans"])
        self.assertEqual(credito.bank(w)["closed"], 1)

    def test_missed_instalment_is_late_not_forgiven(self):
        w = world()
        credito.day(w)
        w["farmers"][0]["cash"] = 1.0
        w["day"] += 30
        credito.day(w)
        loan = credito.bank(w)["loans"]["1"]
        self.assertEqual((loan["paid"], loan["late"]), (0, 1))
