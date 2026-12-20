"""Ferretería, materiales, herramientas, abono y compost (bandera sinMagia, etapa 4)."""

from unittest import TestCase

from campo import ferreteria as f, faenas


def world(flag=True):
    return dict(
        day=4, minute=360, tick=1,
        farmers=[dict(id=1, uid="C1", home=1, cash=20.0), dict(id=2, uid="C2", home=1, cash=20.0)],
        homes=[dict(id=1, condition=50.0)],
        plots=[dict(crop="corn", owner=1, fertility=20.0)],
        shop=dict(cash=1000.0, stock={}),
        lab=dict(flags=dict(sinMagia=flag), outbox=[], events=[], counts={}),
    )


class Store(TestCase):
    def test_restock_is_bought_outside_with_shop_cash(self):
        w = world()
        f.restock(w)
        stock = w["shop"]["hardware"]
        spent = sum(stock[k] * f.ITEMS[k]["cost"] for k in stock)
        self.assertAlmostEqual(w["shop"]["cash"], 1000.0 - spent)
        self.assertLessEqual(spent, 1000.0 * f.DAILY_SHARE + 1e-9)
        self.assertAlmostEqual(sum(w["externo"]["salidas"].values()), spent)

    def test_restock_follows_what_people_asked_for(self):
        w = world()
        f.restock(w)
        # Sin pedidos: solo la existencia mínima.
        self.assertEqual(f.state(w)["abono"], f.ITEMS["abono"]["floor"])
        # Piden 4 bultos (hay 2): al día siguiente guarda 1,5 × 4 = 6.
        w["farmers"][0]["cash"] = 100.0
        f.buy(w, "abono", 4, [w["farmers"][0]], "Abono")
        w["day"] += 1
        f.restock(w)
        self.assertEqual(f.state(w)["abono"], 6)
        # Pasada la semana sin pedidos, vuelve al mínimo y no compra más.
        w["day"] += 8
        before = w["shop"]["cash"]
        f.restock(w)
        self.assertEqual(w["shop"]["cash"], before)

    def test_restock_off_does_nothing(self):
        w = world(False)
        f.restock(w)
        self.assertNotIn("hardware", w["shop"])

    def test_purchase_moves_goods_and_money(self):
        w = world()
        f.state(w)["materiales"] = 10.0
        got = f.buy(w, "materiales", 5, w["farmers"], "Prueba", 1)
        self.assertEqual(got, 5)
        self.assertAlmostEqual(f.state(w)["materiales"], 5.0)
        self.assertAlmostEqual(sum(a["cash"] for a in w["farmers"]), 40.0 - 2.0)
        self.assertAlmostEqual(w["shop"]["cash"], 1002.0)


class Repairs(TestCase):
    def test_repair_needs_materials(self):
        w = world()
        h = w["homes"][0]
        self.assertEqual(f.repair(w, h, 0.15, "Mantenimiento"), 0.0)
        self.assertEqual(w["lab"]["outbox"][-1]["kind"], "faltante")
        # El mismo día no se repite el faltante.
        f.repair(w, h, 0.15, "Mantenimiento")
        self.assertEqual(len(w["lab"]["outbox"]), 1)

    def test_repair_with_stock_uses_one_unit_per_step(self):
        w = world()
        f.state(w)["materiales"] = 3.0
        points = f.repair(w, w["homes"][0], 0.30, "Mantenimiento")
        self.assertAlmostEqual(points, 0.30)
        self.assertAlmostEqual(f.state(w)["materiales"], 1.0)

    def test_off_repairs_freely(self):
        w = world(False)
        self.assertEqual(f.repair(w, w["homes"][0], 0.15, "Mantenimiento"), 0.15)


class Fertilizer(TestCase):
    def test_compost_first_then_bought_bags(self):
        w = world()
        f.state(w)["abono"] = 10
        h, z, a = w["homes"][0], w["plots"][0], w["farmers"][0]
        h["compost"] = 100.0  # +5 puntos
        f.fertilize(w, z, a)
        self.assertEqual(h["compost"], 0.0)
        # El compost sale de la casa pero no llega solo: la parcela sigue en 20 y quedan 5 por llevar.
        # Con 20 UM y 30 % de presupuesto alcanza 0 bultos de 8 UM.
        self.assertAlmostEqual(z["fertility"], 20.0)
        jobs = faenas.state(w)["compost"]
        self.assertEqual([j["points"] for j in jobs], [5.0])
        a["cash"] = 100.0
        f.fertilize(w, z, a)
        # 30 UM de presupuesto → 3 bultos; se suman a la misma carga pendiente.
        self.assertEqual(f.state(w)["abono"], 7)
        self.assertAlmostEqual(a["cash"], 76.0)
        self.assertEqual(len(jobs), 1)
        self.assertAlmostEqual(jobs[0]["points"], 35.0)
        self.assertAlmostEqual(z["fertility"], 20.0)
        # Alguien del hogar llega a la parcela con la carga: ahora sí sube a 55.
        a.update(assignment=jobs[0]["action"], action=jobs[0]["action"])
        faenas.observe(w)
        self.assertAlmostEqual(z["fertility"], 55.0)
        self.assertEqual(faenas.state(w)["compost"], [])

    def test_no_fertilizer_above_goal(self):
        w = world()
        z = w["plots"][0]
        z["fertility"] = 70.0
        f.fertilize(w, z, w["farmers"][0])
        self.assertEqual(z["fertility"], 70.0)

    def test_spoiled_food_becomes_compost(self):
        w = world()
        f.compost(w, w["homes"][0], 4.0)
        self.assertAlmostEqual(w["homes"][0]["compost"], 2.0)
