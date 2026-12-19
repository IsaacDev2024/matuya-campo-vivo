"""Pruebas de la ruta física del despacho clásico en mundos privados de BESA."""

import math
import unittest

from campo.live import Bridge


class Rescue(unittest.TestCase):
    def setUp(self):
        self.engine = Bridge()
        self.addCleanup(self.engine.close)
        self.tick = 0

    def start(self, origin, target, *, modal=False, avoidance=True):
        self.modal, self.avoidance = modal, avoidance
        self.medic = dict(
            uid="C1", id=1, x=origin[0], y=origin[1], energy=80,
            travel=dict(rescue=True, x=target[0], y=target[1]),
        )

    def step(self, walls=None, vehicles=()):
        before = self.medic
        x, y = before["x"], before["y"]
        previous = before["travel"].get("ambulance", {}).get("index", 0)
        self.tick += 1
        data = dict(
            farmers=[before], plots=[dict(crop="empty")], tick=self.tick,
            minute=500 + self.tick, routing=True, avoidance=self.avoidance,
            modal=self.modal, vehicles=vehicles,
        )
        if walls is not None or self.tick == 1:
            data["walls"] = walls or []
        self.medic, = self.engine.exchange(data)
        a = self.medic
        trip = a["travel"]["ambulance"]
        if a["action"] == "Ambulancia en camino":
            i = trip["index"]
            self.assertIn(i - previous, range(4))
            self.assertEqual(trip["route"][i], [a["x"], a["y"]])
            self.assertLessEqual(math.dist((x, y), (a["x"], a["y"])), 1.5)
        else:
            self.assertLessEqual(max(abs(a["x"] - x), abs(a["y"] - y)), .5)
        return trip

    def test_drive_around_square_then_park_and_walk(self):
        self.start((-13, 6.5), (-4, -7.5))
        trip = self.step()
        route = trip["route"]
        self.assertIn([-9.5, 6.5], route)
        self.assertIn([-9.5, -6.5], route)
        for p, q in zip(route, route[1:]):
            self.assertEqual(math.dist(p, q), .5)
        for x, y in route:
            self.assertTrue(abs(y) == 6.5 or x == -9.5)
            self.assertGreaterEqual(math.hypot(x + 4, y + 7.5), 1.5)
        for _ in range(30):
            trip = self.step()
            self.assertEqual(trip["route"], route)
            if self.medic["action"] == "Atendiendo accidente":
                break
        self.assertEqual(trip["phase"], "parked")
        self.assertEqual(trip["index"], len(route) - 1)
        self.assertEqual(self.medic["action"], "Atendiendo accidente")
        self.assertEqual((self.medic["x"], self.medic["y"]), (-4, -7.5))

    def test_access_is_on_foot_with_modal_roads(self):
        self.start((-13, 8), (-4, -7.5), modal=True)
        trip = self.step()
        self.assertEqual(trip["phase"], "access")
        self.assertEqual(trip["index"], 0)
        self.assertEqual(self.medic["action"], "En camino a un herido")
        for _ in range(6):
            trip = self.step()
            if trip["phase"] == "driving":
                break
        self.assertEqual(trip["phase"], "driving")

    def test_no_vehicle_in_fields_even_without_avoidance(self):
        self.start((-40, 38), (-33, 37), avoidance=False)
        for _ in range(5):
            trip = self.step()
            self.assertEqual(trip["phase"], "foot")
            self.assertNotIn("route", trip)

    def test_short_response_does_not_invent_a_vehicle(self):
        self.start((-12, 6.5), (-11.5, 6.5))
        self.assertEqual(self.step()["phase"], "foot")
        self.step()
        self.assertEqual(self.medic["action"], "Atendiendo accidente")

    def test_obstructed_front_waits_then_continues(self):
        self.start((-20, 6.5), (-12, 6.5))
        trip = self.step(vehicles=[[-19, 6.5, 0, 0]])
        self.assertEqual(trip["index"], 0)
        self.assertEqual(self.medic["passage"], "espera")
        self.assertEqual(self.step()["index"], 3)

    def test_roadworks_do_not_change_the_walking_grid(self):
        self.start((-20, 6.5), (-12, 6.5))
        self.assertEqual(self.step()["index"], 3)
        self.medic["travel"]["barriers"] = [[-17, 6.5, .64, .1]]
        trip = self.step()
        self.assertEqual(trip["phase"], "parked")
        self.assertLess(self.medic["x"], -18.24)
        for _ in range(18):
            self.step()
            if self.medic["action"] == "Atendiendo accidente":
                break
        self.assertEqual(self.medic["action"], "Atendiendo accidente")

    def test_new_wall_breaks_route_without_crossing_it(self):
        self.start((-20, 6.5), (-12, 6.5))
        self.assertEqual(self.step()["index"], 3)
        trip = self.step(walls=[[-17, 6.5, .45, .40]])
        self.assertEqual(trip["phase"], "parked")
        self.assertLess(self.medic["x"], -17.45)
        for _ in range(6):
            self.assertEqual(self.step()["index"], trip["index"])
            self.assertNotEqual(self.medic["action"], "Ambulancia en camino")
