"""Circulación, granja y fábricas rudimentarias (bandera sinMagia, etapa 5)."""

from unittest import TestCase

from campo import circulacion, granja, fabricas, ferreteria, faenas
from campo.trading import harvest


def world(flag=True, homes=4):
    farmers = [
        dict(id=i, uid=f"C{i}", home=i, community=(i - 1) % 2, cash=10.0 * i, energy=80,
             labor=[0, 0], earnings=0.0)
        for i in range(1, homes + 1)
    ]
    for f in farmers:
        f["labor"][f["community"]] = f["id"]
    return dict(
        day=7, minute=1000, tick=1,
        farmers=farmers,
        homes=[dict(id=i, side=(i - 1) % 2, x=10.0 * i, y=0.0, pantry=dict(corn=0.0, yam=0.0, banana=0.0, rice=0.0, beans=0.0),
                    food=dict(need=6.0)) for i in range(1, homes + 1)],
        plots=[dict(crop="corn", owner=1, tenant=0, community=0, x=-50.0, y=-3.0, fertility=40.0, version=1)],
        society=dict(groups=[dict(name="La Loma", cash=1150.0, stock={}), dict(name="La Vega", cash=100.0, stock={})],
                     market=dict(prices=dict(corn=2.0))),
        shop=dict(cash=200.0, stock=dict(corn=0.0, oil=0.0), prices=dict(corn=2.3)),
        lab=dict(flags=dict(sinMagia=flag), seed=3, people={}, outbox=[], events=[], counts={}),
    )


class Harvest(TestCase):
    def test_whole_harvest_goes_to_producer(self):
        w = world()
        communal = harvest(w, w["plots"][0], 100.0)
        self.assertEqual(communal, 0.0)
        self.assertEqual(w["homes"][0]["pantry"]["corn"], 100.0)

    def test_off_keeps_quarter_rule(self):
        w = world(False)
        self.assertEqual(harvest(w, w["plots"][0], 100.0), 75.0)


class Groups(TestCase):
    def test_group_shares_excess_by_labor(self):
        w = world()
        circulacion.distribute(w)
        g = w["society"]["groups"][0]
        pool = (1150.0 - circulacion.GROUP_RESERVE) * circulacion.GROUP_RELEASE
        self.assertAlmostEqual(g["cash"], 1150.0 - pool)
        # Vereda 1: C1 (trabajo 1) y C3 (trabajo 3).
        self.assertAlmostEqual(w["farmers"][0]["cash"], 10.0 + pool / 4)
        self.assertAlmostEqual(w["farmers"][2]["cash"], 30.0 + pool * 3 / 4)
        # La vereda 2 está bajo su reserva: no reparte.
        self.assertEqual(w["society"]["groups"][1]["cash"], 100.0)


class Shop(TestCase):
    def test_capital_once_and_recorded(self):
        w = world()
        circulacion.capital(w)
        self.assertEqual(w["shop"]["cash"], circulacion.SHOP_CAPITAL)
        self.assertAlmostEqual(w["externo"]["entradas"]["capital inicial de tienda"], 1000.0)
        w["shop"]["cash"] = 0.0
        circulacion.capital(w)
        self.assertEqual(w["shop"]["cash"], 0.0)

    def test_reserve_limits_purchases(self):
        w = world()
        self.assertEqual(circulacion.spendable(w, 250.0), 0.0)
        self.assertEqual(circulacion.spendable(w, 500.0), 200.0)
        self.assertEqual(circulacion.spendable(world(False), 250.0), 250.0)


def chores(w, home):
    """Alguien del hogar ordeñó y dio de comer a las gallinas hoy."""
    for kind in ("ordeño", "gallinas"):
        faenas.state(w)["done"][f"{w['day']}:{kind}:{home}"] = faenas.MIN_CHORE


class Farm(TestCase):
    def test_endowment_is_declared_once(self):
        w = world(homes=40)
        granja.endow(w)
        hens = sum(h["animals"]["gallinas"] for h in w["homes"])
        self.assertGreater(hens, 0)
        granja.endow(w)
        self.assertEqual(sum(h["animals"]["gallinas"] for h in w["homes"]), hens)

    def test_animals_eat_produce_and_make_compost(self):
        w = world()
        w["granja"] = dict(endowed=1, bought={"gallinas": 0, "vacas": 0}, produced={}, fed=1.0)
        h = w["homes"][0]
        h["animals"] = dict(gallinas=10, vacas=1)
        h["pantry"]["corn"] = 3.0
        w["day"] = 8
        chores(w, 1)
        granja.day(w)
        # La vaca necesita potrero: la parcela de C1 se volvió potrero.
        self.assertEqual(w["plots"][0]["use"], "potrero")
        self.assertEqual(h["pasture"], 0)
        self.assertAlmostEqual(h["pantry"]["corn"], 0.0)
        self.assertAlmostEqual(h["pantry"]["eggs"], 10 * 0.7 * 0.055)
        self.assertAlmostEqual(h["pantry"]["milk"], 4.0)
        self.assertAlmostEqual(h["compost"], (10 * 0.1 + 10.0) * 0.5)

    def test_hungry_animals_produce_less(self):
        w = world()
        w["granja"] = dict(endowed=1, bought={"gallinas": 0, "vacas": 0}, produced={}, fed=1.0)
        h = w["homes"][0]
        h["animals"] = dict(gallinas=0, vacas=1)
        h["pantry"]["corn"] = 1.0
        w["day"] = 8
        chores(w, 1)
        granja.day(w)
        self.assertAlmostEqual(h["pantry"]["milk"], 2.0)

    def test_no_milk_without_milking_and_hens_forage(self):
        w = world()
        w["granja"] = dict(endowed=1, bought={"gallinas": 0, "vacas": 0}, produced={}, fed=1.0)
        h = w["homes"][0]
        h["animals"] = dict(gallinas=10, vacas=1)
        h["pantry"]["corn"] = 3.0
        w["day"] = 8
        granja.day(w)
        self.assertNotIn("milk", h["pantry"])
        # Las gallinas no recibieron maíz: buscan solas y ponen menos.
        self.assertAlmostEqual(h["pantry"]["corn"], 1.0)
        self.assertAlmostEqual(h["pantry"]["eggs"], 10 * 0.7 * 0.055 * granja.FORAGE)

    def test_cows_without_land_are_sold(self):
        w = world()
        w["granja"] = dict(endowed=1, bought={"gallinas": 0, "vacas": 0}, produced={}, fed=1.0)
        h = w["homes"][1]  # C2 no tiene parcela
        h["animals"] = dict(gallinas=0, vacas=1)
        granja.day(w)
        self.assertEqual(h["animals"]["vacas"], 0)
        self.assertAlmostEqual(w["farmers"][1]["cash"], 20.0 + granja.COW_SALE)
        self.assertAlmostEqual(w["externo"]["entradas"]["venta de ganado"], granja.COW_SALE)

    def test_fair_buys_outside_with_household_cash(self):
        w = world()
        w["granja"] = dict(endowed=1, bought={"gallinas": 0, "vacas": 0}, produced={}, fed=1.0)
        for h in w["homes"]:
            h["animals"] = dict(gallinas=0, vacas=0)
            h["pantry"]["corn"] = 100.0
        granja.fair(w)
        # C4 tiene 40 UM: compra 4 gallinas por 12 UM. C3 (30 UM) también.
        self.assertEqual(w["homes"][3]["animals"]["gallinas"], 4)
        self.assertAlmostEqual(w["farmers"][3]["cash"], 28.0)
        self.assertEqual(w["homes"][0]["animals"]["gallinas"], 0)
        self.assertAlmostEqual(w["externo"]["salidas"]["feria ganadera"], 24.0)

    def test_no_animals_without_feed(self):
        w = world()
        w["granja"] = dict(endowed=1, bought={"gallinas": 0, "vacas": 0}, produced={}, fed=1.0)
        for h in w["homes"]:
            h["animals"] = dict(gallinas=0, vacas=0)
        w["farmers"][3]["cash"] = 500.0
        granja.fair(w)
        self.assertEqual(w["homes"][3]["animals"], dict(gallinas=0, vacas=0))
        self.assertEqual(w["farmers"][3]["cash"], 500.0)

    def test_own_eggs_first(self):
        w = world()
        h = w["homes"][0]
        h["pantry"]["eggs"] = 0.1
        self.assertAlmostEqual(granja.own_extras(w, h, "eggs", 0.3), 0.1)
        self.assertEqual(h["pantry"]["eggs"], 0.0)


class Factories(TestCase):
    def setUp(self):
        self.w = world(homes=12)
        fabricas.setup(self.w)
        self.plants = self.w["fabricas"]["plants"]
        for p in self.plants.values():
            p.update(worked=fabricas.WORK_FULL, workDay=self.w["day"])

    def deliver(self, kind):
        for side in (0, 1):
            p = self.plants[f"{kind}-{side}"]
            fabricas.deliver(self.w, p, self.owner(kind, side))

    def test_each_plant_has_a_place(self):
        p = self.plants["bloquera-0"]
        self.assertIn("x", p)
        # C1 es dueño de la parcela: si su fábrica está ahí, queda en una esquina de ella.
        for p in self.plants.values():
            if p["owner"] == 1:
                self.assertEqual(p["plot"], 0)

    def test_no_work_no_production(self):
        for p in self.plants.values():
            p["worked"] = 0
        fabricas.day(self.w)
        self.assertTrue(all(p["made"] == 0 for p in self.plants.values()))

    def test_half_shift_half_blocks(self):
        for p in self.plants.values():
            p["worked"] = fabricas.WORK_FULL / 2
        fabricas.day(self.w)
        self.assertAlmostEqual(self.plants["bloquera-0"]["stock"], fabricas.BLOCKS_PER_DAY / 2)

    def test_goods_reach_shop_only_when_delivered(self):
        w = self.w
        w["shop"]["cash"] = 1000.0
        fabricas.day(w)
        self.assertEqual(w["shop"]["stock"]["oil"], 0.0)
        self.assertGreater(self.plants["trapiche-0"]["ready"], 0)
        self.deliver("trapiche")
        self.assertGreater(w["shop"]["stock"]["oil"], 0.0)
        self.assertEqual(self.plants["trapiche-0"]["ready"], 0.0)

    def owner(self, kind, side=0):
        p = self.plants[f"{kind}-{side}"]
        return next(a for a in self.w["farmers"] if a["id"] == p["owner"])

    def test_one_of_each_per_side_with_distinct_owners(self):
        self.assertEqual(len(self.plants), 10)
        self.assertEqual(len({p["owner"] for p in self.plants.values()}), 10)

    def test_blocks_supply_hardware_before_imports(self):
        w = self.w
        w["shop"]["cash"] = 1000.0
        fabricas.day(w)
        made = sum(p["stock"] for p in self.plants.values() if p["kind"] == "bloquera")
        self.assertEqual(made, 2 * fabricas.BLOCKS_PER_DAY)
        self.deliver("bloquera")
        ferreteria.restock(w)
        self.assertEqual(ferreteria.state(w)["materiales"], ferreteria.ITEMS["materiales"]["floor"])
        # Las 30 unidades salieron de las bloqueras; no hubo compra externa de materiales.
        self.assertNotIn("compra de materiales", w.get("externo", {}).get("salidas", {}))

    def test_compost_comes_from_residues(self):
        w = self.w
        fabricas.residues(w, w["plots"][0], 1000.0)
        fabricas.day(w)
        p = self.plants["compostera-0"]
        self.assertAlmostEqual(p["stock"], 100.0 * fabricas.COMPOST_FROM_RESIDUE / fabricas.COMPOST_BAG)

    def test_cheese_from_bought_milk(self):
        w = self.w
        seller = next(h for h in w["homes"] if h["side"] == 0 and h["id"] != self.owner("quesera")["home"])
        seller["pantry"]["milk"] = 10.0
        owner = self.owner("quesera")
        cash = owner["cash"]
        fabricas.day(w)
        bought = 10.0 - fabricas.HOUSEHOLD_RESERVE_DAYS * 6.0 * 0.05
        self.assertAlmostEqual(seller["pantry"]["milk"], 10.0 - bought)
        self.assertAlmostEqual(owner["cash"], cash - bought + bought * 0.1 * fabricas.CHEESE_PRICE)

    def test_mill_sells_flour_to_shop(self):
        w = self.w
        w["shop"]["cash"] = 1000.0
        seller = next(h for h in w["homes"] if h["side"] == 1 and h["id"] != self.owner("molino", 1)["home"])
        seller["pantry"]["corn"] = 100.0
        fabricas.day(w)
        self.deliver("molino")
        self.assertGreater(w["shop"]["stock"]["corn"], 0)
        self.assertLess(w["shop"]["cash"], 1000.0 - 0)

    def test_oil_goes_to_shop_within_a_week_of_need(self):
        w = self.w
        w["shop"]["cash"] = 1000.0
        fabricas.day(w)
        self.deliver("trapiche")
        need = 12 * 6.0 * 0.01 * fabricas.OIL_DAYS
        self.assertAlmostEqual(w["shop"]["stock"]["oil"], need)

