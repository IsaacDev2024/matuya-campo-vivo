import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from campo.live import World


class LiveAgents(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "state.json"
        self.w = World(self.path)
        self.addCleanup(lambda: self.w.close())

    def test_bounded_visual_history(self):
        world = World(self.path.with_name("visor.json"), population=50, regional=True,
                      expand=True, realism=True, seed=678)
        self.addCleanup(world.close)
        for speed, count in [(4, 8), (8, 11), (24, 32), (1440, 32), (4, 8)]:
            world.state["speed"] = speed
            for _ in range(count):
                world.advance(checkpoint=False)
            tick = world.state["tick"]
            self.assertEqual([t for t, _ in world.walks],
                             list(range(tick - count + 1, tick + 1)))
            self.assertEqual(len(world.steps), 8)
            self.assertNotIn("steps", world.state)
            self.assertNotIn("walks", world.state)
        world.state["lab"]["flags"]["avoidance"] = False
        world.advance(checkpoint=False)
        self.assertEqual(world.steps, [])
        self.assertEqual(world.walks, [])

    def test_vehicle_changes_share_the_visual_window_and_do_not_touch_the_world(self):
        person = dict(uid="C1", x=1, y=2, indoors=False)
        nested = dict(uid="C2", x=1, y=2, indoors=True, riding="Moto")
        w = dict(lab={"flags": {"avoidance": True, "roads": True}}, speed=24,
                 farmers=[person, nested], homes=[])
        stop = dict(uid="C1", kind="Moto", x=1, y=2, bay=None)
        w["traffic"] = {"parked": [stop]}
        for t in range(1, 41):
            w["tick"] = t
            person["riding"] = "Moto" if t <= 17 else "Bicicleta" if t >= 22 else None
            self.w.record_steps(w)
        self.assertEqual(self.w.mounts, [
            (9, {"C1": "Moto"}, []), (18, {}, [stop]), (22, {"C1": "Bicicleta"}, [])
        ])
        self.assertIsNot(self.w.mounts[1][2][0], stop)
        self.assertNotIn("mounts", w)
        self.assertNotIn("mounts", self.w.state)
        self.assertEqual(self.w.steps[-1], (40, {"C1": (1, 2)}))
        w.update(speed=4, tick=41)
        self.w.record_steps(w)
        self.assertEqual(self.w.mounts, [(34, {"C1": "Bicicleta"}, [])])
        w["lab"]["flags"]["roads"] = False
        self.w.record_steps(w)
        self.assertEqual(self.w.mounts, [])

    def test_no_pedestrian_line_during_ambulance_or_school_trip(self):
        w = dict(lab={"flags": {"avoidance": True, "roads": True}}, speed=24, tick=7,
                 farmers=[dict(uid="C1", x=1, y=2, indoors=False, action="Ambulancia en camino"),
                          dict(uid="C2", x=3, y=4, indoors=False),
                          dict(uid="C3", x=2, y=1, indoors=True)],
                 homes=[{"relatives": [dict(uid="R1", mapX=5, mapY=6, action="En ruta escolar"),
                                        dict(uid="R2", mapX=7, mapY=8)]}])
        self.w.record_steps(w)
        self.assertEqual(self.w.walks[-1], (7, {"C2": (3, 4), "R2": (7, 8)}))
        self.assertEqual(self.w.steps[-1], (7, {"C1": (1, 2), "C2": (3, 4),
                                                "R1": (5, 6), "R2": (7, 8)}))
        w["farmers"][0]["action"] = "Atendiendo accidente"
        w["homes"][0]["relatives"][0]["action"] = "Regresando"
        w["tick"] += 1
        self.w.record_steps(w)
        self.assertIs(self.w.walks[-1][1], self.w.steps[-1][1])
        self.assertNotIn("C1", self.w.walks[-2][1])

    def test_interrupt_and_resume(self):
        w = self.w
        w.advance()
        self.assertEqual(w.state["farmers"][0]["task"], "Inspeccionar")
        w.edit(dict(op="empty", plot=8))
        w.advance()
        self.assertNotIn(8, [a["focus"] for a in w.state["farmers"]])
        w.edit(dict(op="dry", plot=2))
        w.advance()
        self.assertEqual(w.state["farmers"][0]["task"], "Regar")
        w.edit(dict(op="alert", plot=0))
        w.advance()
        self.assertEqual(w.state["farmers"][0]["focus"], 0)
        w.edit(dict(op="clear", plot=0))
        w.advance()
        self.assertEqual(w.state["farmers"][0]["focus"], 2)
        for _ in range(120):
            w.advance()
        self.assertEqual(w.state["plots"][2]["water"], 30)
        self.assertFalse(w.state["plots"][2]["dry"])
        w.close()
        self.w = World(self.path)
        self.assertEqual(self.w.state, w.state)
        self.w.advance()
        for a, b in zip(w.state["farmers"], self.w.state["farmers"]):
            self.assertGreaterEqual(b["visits"], a["visits"])
            self.assertLessEqual(abs(a["x"] - b["x"]), 0.721)

    def test_repopulate(self):
        w = self.w
        w.advance()
        for i in (1, 2):
            w.edit(dict(op="remove", id=i))
        w.advance()
        self.assertFalse(w.state["farmers"])
        for i in range(13):
            w.edit(dict(op="empty", plot=i))
        w.edit(dict(op="add", plot=3))
        w.advance()
        self.assertEqual(w.state["farmers"][0]["action"], "En espera")
        w.edit(dict(op="banana", plot=3))
        w.edit(dict(op="alert", plot=3))
        for _ in range(10):
            w.advance()
        self.assertEqual(w.state["inspections"], 1)
        self.assertFalse(w.state["plots"][3]["alert"])
        self.assertEqual(w.state["farmers"][0]["id"], 3)

    def test_long_running(self):
        w = self.w
        for plot in w.state["plots"]:
            w.agro.plant(plot, 100)
        for _ in range(1440):
            w.advance()
            goals = [a["focus"] for a in w.state["farmers"] if a["focus"] >= 0]
            self.assertEqual(len(goals), len(set(goals)))
        self.assertEqual(w.state["harvests"], 13)
        self.assertAlmostEqual(w.state["yieldKg"], sum(w.state["yieldByCrop"].values()))
        self.assertGreater(w.state["yieldKg"], 0)
        self.assertEqual(w.state["day"], 2)
        self.assertTrue(all(z["age"] == 1 for z in w.state["plots"]))
        self.assertEqual(w.state["inspections"], 1)
        self.assertLessEqual(len(w.state["log"]), 12)

    def test_sleep_and_urgent_call(self):
        w = self.w
        for t, action in [
            (720, "Almorzando"),
            (1080, "Volviendo a casa"),
            (1260, "Durmiendo"),
        ]:
            w.edit(dict(op="until", value=t))
            self.assertTrue(all(a["action"] == action for a in w.state["farmers"]))
        w.edit(dict(op="alert", plot=4))
        w.advance()
        self.assertTrue(all(a["indoors"] for a in w.state["farmers"]))
        w.edit(dict(op="urgent", plot=5))
        w.advance()
        self.assertEqual(w.state["farmers"][0]["focus"], 5)
        self.assertEqual(w.state["farmers"][1]["action"], "Durmiendo")
        w.edit(dict(op="until", value=300))
        self.assertTrue(w.state["plots"][4]["alert"])
        self.assertFalse(w.state["plots"][5]["alert"])
        self.assertEqual(w.state["farmers"][1]["sleepMinutes"], 480)
        self.assertLess(w.state["farmers"][0]["sleepMinutes"], 480)
        w.edit(dict(op="until", value=360))
        self.assertEqual(w.state["farmers"][0]["focus"], 4)

    def test_rate_independence(self):
        w = self.w
        with TemporaryDirectory() as tmp:
            other = World(Path(tmp) / "other.json")
            try:
                for speed in (0.4, 1, 24, 24 / 17, 2, 4, 48, 144, 288, 1440):
                    w.edit(dict(op="speed", value=speed))
                    for i in range(12):
                        w.advance()
                        other.advance()
                self.assertEqual(w.state | dict(speed=1), other.state)
                for bad in (0, -2, 1441):
                    with self.assertRaises(ValueError):
                        w.edit(dict(op="speed", value=bad, plot=0))
            finally:
                other.close()


class DailyModel(unittest.TestCase):
    def test_water_and_biomass(self):
        from campo.agro import Agronomy

        a = Agronomy()
        z = dict(crop="yam", water=15, alert=False, version=1)
        a.plant(z)
        a.day(z, dict(rain=2, et=4))
        self.assertAlmostEqual(z["water"], 14.1)
        self.assertAlmostEqual(z["biomass"], 12000 / 210 * 0.75 * 14.1 / 30)
        self.assertAlmostEqual(z["fertility"], 74.95)
        z.update(age=14, water=95, biomass=0)
        a.day(z, dict(rain=0, et=0))
        self.assertTrue(z["alert"] and z["pest"])
        self.assertAlmostEqual(z["biomass"], 12000 / 210 * 0.7495 * 0.7)
        z.update(crop="rice")
        a.plant(z)
        self.assertEqual(z["cycle"], 135)
        self.assertEqual(z["biomass"], 0)

    def test_clock(self):
        from campo.clock import Clock

        now = [0.0]
        c = Clock(lambda: now[0])
        w = dict(speed=1, paused=False)
        now[0] = 0.5
        c.accrue(w)
        w["speed"] = 4
        self.assertEqual(c.delay(w), 0.125)
        now[0] += 0.125
        c.accrue(w)
        self.assertEqual(c.pending, 1)
        w["paused"] = True
        now[0] += 600
        c.accrue(w)
        self.assertEqual(c.pending, 1)
        self.assertIsNone(c.delay(w))
