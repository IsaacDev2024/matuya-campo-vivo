"""El turno no equivale a una compra. Cantidades en kg equivalentes y pagos en UM."""

import json
import unittest
from copy import deepcopy

from campo import fabricas, faenas, panaderia as pan, pueblo, ritmos


def person(n, x, y, action=""):
    return dict(id=n, uid=f"C{n}", home=n, x=x, y=y, action=action, cash=3.0,
                earnings=0.0, age=30, energy=90, homeX=0, homeY=0)


def world():
    mill = dict(kind="molino", owner=1, side=0, stock=2.0, sold=0.0,
                income=0.0, ready=1.2, x=18, y=15)
    return dict(
        day=2, tick=1000, minute=960, town={},
        society=dict(market=dict(prices=dict(corn=1.0))),
        lab=dict(flags=dict(sinMagia=True, commerce=True, rhythms=True, locales=True),
                 people={}, outbox=[], events=[], counts={},
                 socialBook=dict(rhythm=dict(plans={}, day=2, weekend=False, hours={}))),
        farmers=[person(1, -6, 7.5), person(2, -8, 8.5, "Horneando pan"),
                 person(3, -7.5, 8, "Comprando pan")],
        homes=[dict(id=n, relatives=[], pantry=dict(corn=0)) for n in range(1, 5)],
        shop=dict(cash=0, stock=dict(corn=0.0), prices=dict(corn=1.15)),
        fabricas=dict(plants={"molino-0": mill}),
    )


def shift(w):
    w.update(minute=60, day=3)
    plans = w["lab"]["socialBook"]["rhythm"]["plans"]
    for i, a in enumerate(w["farmers"][1:]):
        plans[a["uid"]] = dict(site="horno", slot=i, staff=i == 0, start=1490, end=1770,
                              wake=0, bed=0, action=a["action"])
    return plans


def observe(w):
    w["tick"] += 1
    w["minute"] += 1
    for a in w["farmers"][1:]:
        a["rhythm"] = dict(activity=a["action"], accepted=True)
    ritmos.observe(w)
    return next(s["service"] for s in w["night"]["places"] if s["key"] == "horno")


def cash(w):
    return w["shop"]["cash"] + sum(a["cash"] for a in w["farmers"])


class Bakery(unittest.TestCase):
    def setUp(self):
        self.w = world()
        self.m = self.w["fabricas"]["plants"]["molino-0"]
        self.owner, self.worker, self.buyer = self.w["farmers"]

    def deliver(self):
        self.owner.update(action="Llevando harina a la tienda", assignment="Llevando harina a la tienda")
        faenas.observe(self.w)

    def test_physical_delivery_only_once(self):
        self.owner["x"] = 20
        self.deliver()
        self.assertNotIn("bakery", self.w["shop"])
        self.owner.update(x=-6, action="En camino")
        faenas.observe(self.w)
        self.assertEqual(self.m["stock"], 2)
        self.deliver()
        self.deliver()
        self.assertAlmostEqual(self.m["stock"], .8)
        self.assertAlmostEqual(self.m["consigned"], 1.2)
        self.assertEqual((self.m["sold"], self.w["shop"]["cash"]), (0, 0))
        self.assertEqual(len(pan.stock(self.w)["flour"]), 15)
        self.assertEqual(pan.requested(self.w, self.m), 0)
        other = {**self.m, "side": 1, "owner": 2, "ready": 1.2}
        self.w["fabricas"]["plants"]["molino-1"] = other
        faenas.schedule(self.w, {a["id"]: a for a in self.w["farmers"]})
        self.assertFalse(self.worker.get("assignment"))

    def test_cap_flags_and_existing_normal_sale(self):
        for name in ("commerce", "rhythms", "sinMagia"):
            self.w["lab"]["flags"][name] = False
            self.assertEqual(pan.requested(self.w, self.m), 0)
            self.w["lab"]["flags"][name] = True
        self.m["stock"] = .0799
        self.assertEqual(pan.requested(self.w, self.m), 0)
        self.m["stock"] = 2.0
        self.w["shop"]["cash"] = 400
        total = cash(self.w)
        self.assertEqual(pan.requested(self.w, self.m), 0)
        self.assertEqual(fabricas.deliver(self.w, self.m, self.owner), 2.0)
        self.assertEqual(self.w["shop"]["stock"]["corn"], 2)
        self.assertNotIn("bakery", self.w["shop"])
        self.assertAlmostEqual(cash(self.w), total)

    def test_order_requires_milling_work_cooling_and_money(self):
        self.deliver()
        initial = cash(self.w)
        plan = shift(self.w)["C3"]
        for n in range(pan.DURATION):
            info = observe(self.w)
            self.assertNotIn("purchase", plan)
            state = "preparing" if n < pan.KNEAD else "baking" if n < pan.KNEAD + pan.BAKE else "cooling"
            self.assertEqual(info["oven"]["phase"], state)
            self.assertEqual(info["oven"]["ready"], 0)
        info = observe(self.w)
        self.assertEqual(info["orders"]["C3"], "served")
        self.assertEqual(info["oven"]["ready"], 0)
        self.assertEqual((plan["purchase"]["item"], plan["purchase"]["qty"]), ("pan", pan.KG))
        self.assertEqual(plan["attendants"], ["C2"])
        self.assertTrue(plan["snack"])
        self.assertEqual(self.m["sold"], .08)
        self.assertAlmostEqual(self.m["income"], .08 * fabricas.MILL_MARGIN)
        self.assertAlmostEqual(self.owner["cash"], 3 + self.m["income"])
        self.assertAlmostEqual(self.buyer["cash"], 3 - plan["purchase"]["amount"])
        self.assertAlmostEqual(cash(self.w), initial)
        books = {"venues": {}}
        people = {a["uid"]: a for a in self.w["farmers"]}
        for _ in range(4):
            pueblo.commerce(self.w, books, people)
            observe(self.w)
        self.assertEqual(books["venues"]["horno"]["sales"], 1)
        self.assertAlmostEqual(cash(self.w), initial)
        self.assertEqual(pan.stock(self.w)["sold"], 1)
        self.assertAlmostEqual(self.m["stock"] + self.m["sold"] + self.m["consigned"], 2)

    def test_absence_and_shortage_do_not_create_food(self):
        plans = shift(self.w)
        self.w["shop"]["stock"]["beans"] = 10
        for _ in range(25):
            info = observe(self.w)
        self.assertEqual(info["orders"]["C3"], "empty")
        self.assertNotIn("purchase", plans["C3"])
        self.w["shop"]["stock"]["corn"] = .08
        self.worker["absent"] = True
        for _ in range(25):
            info = observe(self.w)
        self.assertEqual(info["orders"]["C3"], "staff")
        self.assertEqual(self.w["shop"]["stock"]["corn"], .08)
        self.assertNotIn("purchase", plans["C3"])

    def test_partial_batch_survives_restart_and_is_not_double_booked(self):
        self.deliver()
        shift(self.w)
        for _ in range(7):
            observe(self.w)
        copy = json.loads(json.dumps(self.w))
        pan.work(copy, True, 100, 4)
        self.assertEqual(pan.stock(copy)["elapsed"], 6)
        for _ in range(20):
            self.assertEqual(observe(self.w), observe(copy))
        self.assertEqual(copy["shop"], self.w["shop"])
        self.assertEqual(copy["farmers"], self.w["farmers"])

    def test_close_books_once_and_keep_dry_flour(self):
        self.deliver()
        shift(self.w)
        self.buyer["cash"] = 0
        for _ in range(24):
            info = observe(self.w)
        self.assertEqual(info["orders"]["C3"], "funds")
        b = pan.stock(self.w)
        self.assertEqual(len(b["bread"]), 1)
        for _ in range(3):
            pan.finish(self.w, b)
        self.assertEqual((b["waste"], b["sold"], len(b["flour"])), (1, 0, 14))
        self.assertEqual(self.m["income"], 0)
        self.assertAlmostEqual(self.m["stock"] + self.m["waste"] + self.m["consigned"], 2)

    def test_arrival_order_front_and_withdrawal(self):
        self.buyer["x"] = -8
        self.w["farmers"].append(person(4, -7.5, 8, "Comprando pan"))
        plans = shift(self.w)
        plans["C4"]["joined"] = 995
        plans["C3"]["joined"] = 999
        people = {a["uid"]: a for a in self.w["farmers"]}
        before = deepcopy(plans)
        dest = ritmos.destinations(self.w, plans, people, 1510)
        self.assertEqual(len(set(dest.values())), 3)
        self.assertEqual(dest["C4"], (-7.5, 8))
        self.assertEqual(plans, before)
        self.w["shop"]["stock"]["corn"] = .08
        for _ in range(22):
            orders = observe(self.w)["orders"]
        self.assertEqual(orders["C4"], "served")
        self.assertEqual(orders["C3"], "waiting")
        self.assertNotIn("purchase", plans["C3"])
        self.w["tick"] += 5
        dest = ritmos.destinations(self.w, plans, people, 1540)
        self.assertNotIn("C4", dest)
        self.assertEqual(dest["C3"], (-7.5, 8))
        self.assertAlmostEqual(self.w["shop"]["stock"]["corn"], 0)

    def test_no_remote_payment_or_visit(self):
        plans = shift(self.w)
        self.worker["x"] = 27
        ritmos.prepare(self.w, {a["id"]: a for a in self.w["farmers"]})
        ritmos.observe(self.w)
        self.assertNotIn("paid", plans["C2"])
        self.assertNotIn("arrival", plans["C2"])
        self.assertNotIn("purchase", plans["C3"])
