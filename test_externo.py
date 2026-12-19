"""Cuenta externa y pagos con pagador (bandera sinMagia, etapa 2)."""

from unittest import TestCase

from campo import externo


def world(flag=True):
    return dict(
        day=5, minute=600, tick=1,
        lab=dict(flags=dict(sinMagia=flag), outbox=[], events=[], counts={}),
    )


class External(TestCase):
    def test_off_records_nothing(self):
        w = world(False)
        externo.entrada(w, "remesa", 3)
        self.assertNotIn("externo", w)

    def test_entries_by_concept_and_day(self):
        w = world()
        externo.entrada(w, "remesa", 3)
        externo.entrada(w, "remesa", 3)
        externo.salida(w, "comercialización", 1.5)
        w["day"] = 6
        externo.entrada(w, "hospedaje", 1.2)
        x = w["externo"]
        self.assertEqual(x["entradas"], {"remesa": 6, "hospedaje": 1.2})
        self.assertEqual([r["day"] for r in x["dias"]], [5, 6])
        s = externo.summary(w)
        self.assertAlmostEqual(s["saldo"], 6 + 1.2 - 1.5)

    def test_payment_comes_from_payer(self):
        w = world()
        shop = dict(cash=10.0)
        a = dict(id=7, cash=1.0, earnings=0.0)
        paid = externo.pagar(w, shop, "cash", 3.5, a, "Comercio", 2)
        self.assertEqual(paid, 3.5)
        self.assertAlmostEqual(shop["cash"] + a["cash"], 11.0)
        self.assertFalse(w["lab"]["outbox"])

    def test_payer_without_cash_leaves_wage_unpaid(self):
        w = world()
        shop = dict(cash=1.0)
        a = dict(id=7, cash=0.0)
        paid = externo.pagar(w, shop, "cash", 3.5, a, "Taller", 2)
        self.assertEqual(paid, 1.0)
        self.assertEqual(shop["cash"], 0.0)
        e = w["lab"]["outbox"][-1]
        self.assertEqual(e["kind"], "faltante")
        self.assertAlmostEqual(e["amount"], 2.5)
