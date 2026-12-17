import unittest
from campo import empresas as e, trading


class Firms(unittest.TestCase):
    def setUp(self):
        self.a, self.worker, self.customer = [
            dict(
                uid=f"C{i}", id=i, age=31, home=i, cash=50.0, earnings=0.0, absent=False
            )
            for i in (1, 2, 3)
        ]
        self.by = {a["uid"]: a for a in (self.a, self.worker, self.customer)}
        self.homes = [
            dict(
                id=i,
                x=i,
                y=0,
                side=0,
                members=[i],
                receipt=dict(purchased=0.0, spent=0.0, items={}),
            )
            for i in (1, 2, 3)
        ]
        self.w = dict(
            lab=dict(
                flags=dict(enterprises=True, commerce=True),
                socialBook=dict(people={u: {} for u in self.by}),
                counts={},
                events=[],
                outbox=[],
            ),
            day=1,
            minute=362,
            tick=362,
            shop=dict(
                stock=dict.fromkeys(trading.DECAY, 0.0), cash=50, truck=10, markup=0.15
            ),
            weather=dict(rain=0),
            society=dict(
                state=dict(budget=10.0, enabled=True),
                market=dict(demand=1, prices=dict.fromkeys(trading.BASE, 1.0)),
                groups=[dict(cash=0.0)],
            ),
            farmers=list(self.by.values()),
            homes=self.homes,
        )
        self.a["storeBid"] = dict(choice="open", score=0.9, risk=0.7)
        self.worker["storeBid"] = dict(choice="work", ask=0.8)
        self.b = e.state(self.w)
        self.b["round"] = 1
        e.observe(self.w)
        self.f = self.b["firms"]["1"]
        self.k = self.f["good"]

    def cash(self):
        return (
            sum(a["cash"] for a in self.by.values())
            + self.w["society"]["state"]["budget"]
            + self.w["society"]["groups"][0]["cash"]
            + sum(f["cash"] for f in self.b["firms"].values())
            + self.w["shop"]["cash"]
        )

    def test_pay(self):
        self.assertEqual(self.a["cash"], 26)
        self.assertEqual(self.f["worker"], "C2")
        self.worker.update(action=e.ACTION, assignment=e.ACTION)
        for t in range(780, 810):
            self.w["minute"] = t
            e.observe(self.w)
        self.worker["action"] = "En camino"
        self.w["minute"] = 810
        e.observe(self.w)
        self.w["minute"] = 900
        for _ in range(2):
            e.observe(self.w)
        self.assertEqual(self.f["minutes"], 30)
        self.assertEqual(self.f["paid"], 0.4)
        self.assertAlmostEqual(self.cash(), 210)

    def test_closed_road(self):
        self.f["minutes"] = 60
        self.w["shop"]["truck"] = 0
        m = trading.Exchange(self.w)
        m.open()
        m.gap = 0
        m.ship(200)
        self.assertEqual(self.f["bought"], 0)
        self.assertEqual(sum(m.stock.values()), 0)

    def test_shared_delivery(self):
        self.f["minutes"] = 60
        m = trading.Exchange(self.w)
        m.open()
        m.gap = 0
        m.ship(200)
        self.assertAlmostEqual(self.f["stock"] + sum(m.stock.values()), 10)
        self.assertAlmostEqual(
            self.cash() + self.f["expenses"] + sum(row[-1] for row in m.ledger), 210
        )
        h = self.homes[-1]
        h["food"] = dict(missing=0, need=200, own=0, received=0, garden=0)
        m.sell(h, 1, dict.fromkeys(e.GOODS, 0.5))
        self.assertAlmostEqual(sum(h["receipt"]["items"].values()), 10)
        self.assertAlmostEqual(h["receipt"]["spent"], 50 - self.customer["cash"])
        self.assertAlmostEqual(self.f["stock"] + self.f["sold"], self.f["bought"])
        m.stores.close(m)
        self.assertAlmostEqual(
            self.cash()
            + self.f["expenses"]
            + sum(row[-1] for row in m.ledger if row[0] == "imports"),
            210,
        )

    def test_competition(self):
        f2 = e.launch(self.w, self.b, self.worker, self.k)
        for f in (self.f, f2):
            f["minutes"] = 60
        f2["markup"] = 0.05
        shops = e.Shops(self.w, trading.DECAY)
        shops.supply(self.k, 10, 1.0)
        buyer = [self.customer]
        shops.retail(
            self.k,
            self.homes[-1],
            1,
            1.25,
            lambda k, q: 0,
            lambda v: trading.pay(buyer, v),
            lambda: trading.wallet(buyer),
        )
        self.assertEqual(f2["sold"], 1)
        self.assertEqual(self.f["sold"], 0)

    def test_exit(self):
        self.f.update(stock=1, basis=1, cash=0.4, lossDays=3)
        m = trading.Exchange(self.w)
        m.open()
        before = self.cash()
        shops = e.Shops(self.w, trading.DECAY)
        shops.close(m)
        self.assertEqual(len(self.b["firms"]), 0)
        self.assertAlmostEqual(self.cash(), before)
        self.assertAlmostEqual(m.stock[self.k], 1 - trading.DECAY[self.k])
        self.assertNotIn("store", self.homes[0])

    def test_succession(self):
        e.inherit(self.w, "C1", "C3")
        self.assertEqual(e.equity(self.w)["C3"], 24)
        self.assertEqual(e.equity(self.w)["C1"], 0)

    def test_hiring_proximity(self):
        self.worker["cash"] = 2
        self.homes[1]["x"] = 30
        self.a["storeBid"] = dict(choice="manage", risk=0.6)
        for a in (self.worker, self.customer):
            a["storeBid"] = dict(choice="work", ask=0.7)
        e.hire(self.w, self.b, self.by)
        self.assertEqual(self.f["worker"], "C3")
        self.customer["employer"] = 1
        self.a["storeBid"] = dict(choice="manage", risk=0.6)
        for a in (self.worker, self.customer):
            a["storeBid"] = dict(choice="work", ask=0.7)
        e.hire(self.w, self.b, self.by)
        self.assertEqual(self.f["worker"], "C2")

    def test_fourteen_days_without_sales(self):
        m = trading.Exchange(self.w)
        m.open()
        self.f.update(stock=1, basis=1, capitalStart=25)
        for day in range(1, 15):
            self.w.update(day=day, minute=362, tick=362 + (day - 1) * 1440)
            if day > 1:
                self.b["round"] = day
                self.a["storeBid"] = dict(choice="manage")
                e.observe(self.w)
            self.w.update(minute=1020, tick=self.w["tick"] + 658)
            for _ in range(2):
                e.Shops(self.w, trading.DECAY).close(m)
            self.assertAlmostEqual(self.cash(), 210)
            self.assertEqual(len(self.b["days"]), day)
            self.assertEqual(len(self.b["firms"]), int(day < 14))
        self.assertEqual(self.b["cooldown"]["C1"], 28)
        self.assertAlmostEqual(self.a["cash"], 50 - 14 * 0.12)
        self.assertAlmostEqual(m.stock[self.k], (1 - trading.DECAY[self.k]) ** 14)
