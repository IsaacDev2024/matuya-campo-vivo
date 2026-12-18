from copy import deepcopy
from unittest import TestCase
from campo import movilidad as m, transito as t


class Transit(TestCase):
    def setUp(self):
        self.by = {
            u: dict(
                uid=u,
                id=i,
                age=37,
                cash=20.0,
                earnings=0.0,
                energy=60.0,
                stress=10,
                x=-22.0,
                y=6.5,
                homeX=-22.0,
                homeY=7,
            )
            for i, u in enumerate(("C1", "C2", "C3"), 1)
        }
        self.w = dict(
            town={},
            lab=dict(
                flags=dict(traffic=True, mobility=True, infrastructure=False),
                people={"2": {"ill": 0}},
                socialBook={},
                seed=1,
            ),
            farmers=list(self.by.values()),
            weather=dict(rain=0),
            society=dict(state=dict(enabled=True, budget=14.0)),
            tick=480,
            minute=480,
            day=1,
            village=dict(contracts={"Enfermería": {"uid": "C3"}}),
        )
        self.b = m.book(self.w)
        self.s = t.state(self.w)
        self.b["fleet"]["C1"] = dict(
            kind="Moto", distance=0, fuel=2, condition=90, owner="C1"
        )

    def cash(self):
        return (
            sum(a["cash"] for a in self.by.values())
            + self.w["society"]["state"]["budget"]
            + self.b["external"]
        )

    def send(self, kind):
        offers = {
            u: dict(
                line=kind, origin=-22, stop=-6, ticket=u != "C1", volunteer=u == "C1"
            )
            for u in self.by
        }
        for _ in range(2):
            t.dispatch(self.w, self.b, self.s, self.by, offers)
        self.assertAlmostEqual(self.cash(), 74.0)

    def test_bus_without_students(self):
        self.send("Bus")
        self.assertEqual(len(self.s["cars"]), 1)
        self.assertEqual(len(self.s["cars"][0]["passengers"]), 2)
        self.assertAlmostEqual(self.by["C1"]["cash"], 20.6)
        self.assertTrue(t.obstacles(self.w))
        for tick in range(481, 506):
            self.w["tick"] = tick
            t.advance(self.w, self.by, self.b, self.s)
        self.assertFalse(self.s["cars"])
        self.assertEqual(self.b["trafficLog"][0]["kind"], "Llegada")

    def test_taxi(self):
        self.w.update(tick=495, minute=495)
        self.send("Mototaxi")
        self.assertEqual(len(self.s["cars"][0]["passengers"]), 1)
        self.assertAlmostEqual(self.by["C1"]["cash"], 20.38)
        for tick in range(496, 521):
            self.w["tick"] = tick
            t.advance(self.w, self.by, self.b, self.s)
        v = self.b["fleet"]["C1"]
        self.assertAlmostEqual(v["fuel"], 1.68)
        self.assertAlmostEqual(v["distance"], 16)
        self.assertEqual(v["px"], -6)

    def test_closure_and_reserve(self):
        self.w["lab"]["flags"]["closure"] = True
        t.offer(self.w, self.by, self.b, self.s)
        self.assertFalse(any("travel" in a for a in self.by.values()))
        self.w["society"]["state"]["enabled"] = False
        self.send("Bus")
        self.assertFalse(self.s["cars"])

    def test_anticipation_is_read_only_and_respects_lights(self):
        self.send("Bus")
        self.s["cars"][0]["x"] = -10
        for tick in [481, 483]:
            self.w["tick"] = tick - 1
            prior = deepcopy(self.w)
            future = t.obstacles(self.w, upcoming=True)
            self.assertEqual(prior, self.w)
            self.w["tick"] = tick
            t.advance(self.w, self.by, self.b, self.s)
            self.assertEqual(future, t.obstacles(self.w))

    def test_school_pickup_space_before_passengers_board(self):
        self.w["minute"] = 720
        self.b["offers"] = ["R9"]
        self.assertFalse(t.obstacles(self.w))
        footprint = t.obstacles(self.w, upcoming=True)
        self.assertEqual(footprint[0], [m.EAST, m.LANE, 1.4, .5])
        self.assertEqual(len(footprint), 3)
        self.assertLess(footprint[-1][0], footprint[0][0])
        self.assertNotIn("bus", self.w)

    def test_red_light(self):
        self.send("Bus")
        self.s["cars"][0]["x"] = -10
        t.advance(self.w, self.by, self.b, self.s)
        self.assertEqual(self.s["wait"], 1)
        self.assertEqual(self.s["cars"][0]["x"], -10)

    def test_emergency(self):
        a = self.by["C2"]
        v = {"condition": 90, "kind": "Moto"}
        t.incident(self.w, a, v, 1, 1)
        self.assertEqual(self.s["alerts"], [])
        t.incident(self.w, a, v, 1, 0)
        t.rescue(self.w, self.by, self.s)
        self.assertEqual(self.s["alerts"][0]["medic"], "C3")
        self.assertEqual(v["condition"], 78)
        self.by["C3"]["action"] = "Atendiendo accidente"
        for i in range(5):
            self.w["tick"] += 1
            t.settle(self.w, self.by, {})
        t.rescue(self.w, self.by, self.s)
        self.assertFalse(self.s["alerts"])
        self.assertEqual(self.b["trafficLog"][0]["kind"], "Atención completada")

    def test_emergency_retains_trip_and_releases_it_on_reassignment(self):
        t.incident(self.w, self.by["C2"], {"kind": "Moto", "condition": 70}, 1, 0)
        t.rescue(self.w, self.by, self.s)
        alert = self.s["alerts"][0]
        trip = dict(phase="driving", index=1, route=[
            [-10.5, 6.5], [-10, 6.5], [-9.5, 6.5], [-9.5, 6], [-9.5, 5.5], [-9.5, 5],
        ])
        t.settle(self.w, self.by, {"C3": {"ambulance": trip}})
        t.rescue(self.w, self.by, self.s)
        self.assertEqual(self.by["C3"]["travel"]["ambulance"], trip)
        self.assertEqual(t.obstacles(self.w, upcoming=True), [
            [-9.5, 6.5, .6, .32], [-9.5, 6, .32, .6], [-9.5, 5.5, .32, .6],
        ])
        trip["phase"] = "parked"
        self.assertFalse(t.obstacles(self.w, upcoming=True))
        self.by["C3"]["absent"] = True
        t.rescue(self.w, self.by, self.s)
        self.assertNotIn("ambulance", alert)
        self.assertIsNone(alert["medic"])

    def test_fence_precedes_the_first_minute_of_building(self):
        task = dict(x=20, y=-3.5, work=0)
        self.w["village"]["tasks"] = {"Construcción": task}
        self.assertFalse(t.rescue_barriers(self.w))
        self.w["lab"]["flags"]["infrastructure"] = True
        self.assertEqual(t.rescue_barriers(self.w), [[20, -3.5, .64, .1], [20, -2, 1, .85]])
        task["work"] = 1
        self.assertEqual(t.rescue_barriers(self.w), [[20, -3.5, .64, .1]])

    def test_unserved(self):
        self.w["village"]["contracts"] = {}
        t.incident(self.w, self.by["C2"], {"kind": "Bicicleta", "condition": 70}, 1, 0)
        t.rescue(self.w, self.by, self.s)
        self.assertIsNone(self.s["alerts"][0]["medic"])
        self.w["tick"] += 90
        t.rescue(self.w, self.by, self.s)
        self.assertEqual(self.w["lab"]["people"]["2"]["ill"], 3)

    def test_distinct_bays_and_retrieval(self):
        for u in ("C1", "C2"):
            self.b["fleet"][u] = dict(owner=u, kind="Bicicleta", condition=100, fuel=0)
            self.by[u].update(x=-22, y=5.53)
        t.settle(self.w, self.by, {})
        stalls = {p["bay"] for p in self.s["parked"]}
        self.assertEqual(len(stalls), 2)
        self.assertNotIn(None, stalls)
        t.prepare(self.w, self.by)
        self.assertTrue(self.by["C1"]["travel"]["parked"])
        self.by["C1"]["x"] = -19
        t.settle(self.w, self.by, {"C1": {"distance": 1}})
        self.assertNotIn("bay", self.b["fleet"]["C1"])
        self.assertEqual([p["uid"] for p in self.s["parked"]], ["C2"])
