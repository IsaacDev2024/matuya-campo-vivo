"""Semillas e insumos (bandera sinMagia, etapa 3)."""

from unittest import TestCase

from campo import semillas
from campo.agro import Agronomy


def world(flag=True):
    plot = dict(crop="corn", owner=1, tenant=0, community=0, water=60, version=0, fertility=60.0,
                alert=False)
    Agronomy().plant(plot)
    return dict(
        day=3, minute=700, tick=1,
        farmers=[dict(id=1, uid="C1", home=1, cash=10.0)],
        homes=[dict(id=1, pantry=dict(corn=0.0))],
        plots=[plot],
        society=dict(groups=[dict(stock=dict(corn=0.0))]),
        shop=dict(cash=100.0, stock=dict(corn=0.0), prices=dict(corn=1.0)),
        lab=dict(flags=dict(sinMagia=flag), outbox=[], events=[], counts={}),
    )


class Seeds(TestCase):
    def setUp(self):
        self.agro = Agronomy()

    def test_off_keeps_whole_harvest(self):
        w = world(False)
        self.assertEqual(semillas.after_harvest(w, w["plots"][0], 1000.0, self.agro), 1000.0)

    def test_seed_comes_out_of_the_harvest(self):
        w = world()
        z = w["plots"][0]
        left = semillas.after_harvest(w, z, 1000.0, self.agro)
        self.assertAlmostEqual(left, 1000.0 - 20.0)
        self.assertGreater(z["cycle"], 0)
        self.assertNotIn("waitingSeed", z)

    def test_short_harvest_draws_on_pantry_group_then_shop(self):
        w = world()
        z = w["plots"][0]
        w["homes"][0]["pantry"]["corn"] = 4.0
        w["society"]["groups"][0]["stock"]["corn"] = 5.0
        w["shop"]["stock"]["corn"] = 50.0
        left = semillas.after_harvest(w, z, 6.0, self.agro)
        self.assertEqual(left, 0.0)
        self.assertEqual(w["homes"][0]["pantry"]["corn"], 0.0)
        self.assertEqual(w["society"]["groups"][0]["stock"]["corn"], 0.0)
        # 20 − 6 − 4 − 5 = 5 kg comprados a 1 UM.
        self.assertAlmostEqual(w["shop"]["stock"]["corn"], 45.0)
        self.assertAlmostEqual(w["farmers"][0]["cash"], 5.0)
        self.assertAlmostEqual(w["shop"]["cash"], 105.0)
        self.assertGreater(z["cycle"], 0)

    def test_no_seed_anywhere_leaves_plot_unplanted_until_found(self):
        w = world()
        z = w["plots"][0]
        w["farmers"][0]["cash"] = 0.0
        semillas.after_harvest(w, z, 2.0, self.agro)
        self.assertEqual(z["cycle"], 0)
        self.assertAlmostEqual(z["waitingSeed"], 18.0)
        self.assertEqual(w["lab"]["outbox"][-1]["kind"], "faltante")
        # Al día siguiente la vereda tiene maíz: se siembra.
        w["society"]["groups"][0]["stock"]["corn"] = 30.0
        semillas.morning(w, self.agro)
        self.assertNotIn("waitingSeed", z)
        self.assertGreater(z["cycle"], 0)
        self.assertAlmostEqual(w["society"]["groups"][0]["stock"]["corn"], 12.0)

    def test_banana_needs_no_separate_seed(self):
        w = world()
        z = w["plots"][0]
        z["crop"] = "banana"
        self.assertEqual(semillas.after_harvest(w, z, 500.0, self.agro), 500.0)


class PestInput(TestCase):
    def test_control_is_paid_and_bought_outside(self):
        w = world()
        a = w["farmers"][0]
        self.assertTrue(semillas.control(w, w["plots"][0], a))
        self.assertAlmostEqual(a["cash"], 9.5)
        self.assertAlmostEqual(w["shop"]["cash"], 100.1)
        self.assertAlmostEqual(w["externo"]["salidas"]["insumos fitosanitarios"], 0.4)

    def test_without_money_the_pest_stays(self):
        w = world()
        a = w["farmers"][0]
        a["cash"] = 0.2
        self.assertFalse(semillas.control(w, w["plots"][0], a))
        self.assertEqual(a["cash"], 0.2)
        self.assertEqual(w["lab"]["outbox"][-1]["kind"], "faltante")
