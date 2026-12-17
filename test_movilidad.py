import unittest
from campo import movilidad as m


class Movilidad(unittest.TestCase):
    def setUp(self):
        self.by = {
            f"C{i}": dict(
                id=i,
                uid=f"C{i}",
                age=30,
                home=i,
                cash=100.0,
                earnings=0,
                x=m.WEST,
                y=m.LANE,
                homeX=m.WEST,
                homeY=m.LANE,
            )
            for i in (1, 2, 3)
        }
        self.children = [dict(uid=f"R{i}", busYes=True) for i in range(14)]
        self.w = dict(
            town={},
            minute=390,
            day=1,
            tick=390,
            lab=dict(flags=dict(mobility=True), socialBook={}),
            society=dict(state=dict(enabled=True, budget=20.0)),
            farmers=list(self.by.values()),
            homes=[dict(id=1, relatives=self.children)],
        )
        self.b = m.book(self.w)
        self.b["offers"] = [r["uid"] for r in self.children]
        self.bids = {"C2": dict(volunteer=True), "C3": dict(ticket=True)}

    def total(self):
        return (
            sum(a["cash"] for a in self.by.values())
            + self.b["external"]
            + self.w["society"]["state"]["budget"]
        )

    def send(self):
        m.dispatch(self.w, self.b, self.by, self.bids)
        self.assertAlmostEqual(self.total(), 320)

    def test_capacity_and_restart(self):
        self.send()
        bus = self.w["bus"]
        self.assertEqual(len(bus["children"]), 12)
        self.assertEqual(bus["adults"], [])
        self.assertEqual(m.position(bus, 419), (m.EAST, m.LANE))
        self.assertEqual(bus["fares"], 0.48)
        self.assertEqual(bus["subsidy"], 0.36)
        self.send()
        self.assertEqual(len(self.b["journeys"]), 1)
        self.w["minute"] = 420
        m.prepare(self.w, self.by)
        self.assertNotIn("bus", self.w)

    def test_adult_fare(self):
        del self.children[1:]
        self.send()
        self.assertEqual(self.w["bus"]["adults"], ["C3"])
        self.assertAlmostEqual(self.by["C3"]["cash"], 99.88)
        self.assertEqual(self.w["bus"]["fares"], 0.16)
        self.assertEqual(self.by["C2"]["earnings"], 0.6)

    def test_unavailable(self):
        self.bids = {}
        self.send()
        self.assertNotIn("bus", self.w)
        self.assertEqual(self.b["journal"][0]["kind"], "Sin conductor")

    def test_vehicle_accounts(self):
        self.w["minute"] = 350
        self.by["C1"]["travel"] = dict(choice="Moto", need=30)
        m.settle(self.w)
        self.assertEqual(self.by["C1"]["cash"], 28)
        self.w["minute"] = 500
        self.by["C1"]["travel"] = dict(distance=2)
        m.settle(self.w)
        v = self.b["fleet"]["C1"]
        self.assertAlmostEqual(v["fuel"], 3.96)
        v.update(condition=60, fuel=0)
        self.w["village"] = dict(contracts={"Mecánica": dict(uid="C2")})
        m.maintain(self.w, self.b, self.by)
        self.assertEqual(v["condition"], 95)
        self.assertAlmostEqual(self.by["C2"]["earnings"], 1.5)
        self.assertAlmostEqual(self.total(), 320)
        m.inherit(self.w, "C1", "C3")
        self.assertEqual(self.b["fleet"]["C3"]["owner"], "C3")

    def test_unfunded(self):
        self.w["society"]["state"]["enabled"] = False
        self.send()
        self.assertNotIn("bus", self.w)
        self.assertEqual(self.b["journal"][0]["kind"], "Sin presupuesto")
