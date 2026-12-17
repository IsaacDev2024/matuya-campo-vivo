"""Tránsito en el motor BESA. Las pruebas usan mundos privados sin tocar la partida."""

import math
import unittest
from campo.live import Bridge


class Steps(unittest.TestCase):
    def setUp(self):
        self.engine = Bridge()
        self.addCleanup(self.engine.close)

    def meet(self, routes, walls=(), count=25, enabled=True):
        farmers = [
            dict(
                uid="C" + str(i), id=i, x=x, y=y, assignment="Reunión", destX=u, destY=v
            )
            for i, (x, y, u, v) in enumerate(routes, 1)
        ]
        events = set()
        for tick in range(1, count + 1):
            old = [(p["x"], p["y"]) for p in farmers]
            farmers = self.engine.exchange(
                dict(
                    farmers=farmers,
                    plots=[dict(crop="empty")],
                    tick=tick,
                    minute=500 + tick,
                    routing=True,
                    avoidance=enabled,
                    **(dict(walls=walls) if tick == 1 else {}),
                )
            )
            if not enabled:
                return farmers
            for i, a in enumerate(farmers):
                if a.get("passage"):
                    events.add(a["passage"])
                self.assertLessEqual(math.dist(old[i], (a["x"], a["y"])), 0.71)
                if a.get("passage") == "espera":
                    self.assertEqual(a["action"], "En camino")
                for j, b in enumerate(farmers[:i]):
                    for step in range(11):
                        t = step / 10
                        delta = [
                            (old[i][k] - old[j][k]) * (1 - t) + (a[key] - b[key]) * t
                            for k, key in enumerate(("x", "y"))
                        ]
                        self.assertGreaterEqual(math.hypot(*delta), 0.49)
        self.assertTrue(all(p["action"] == "Reunión" for p in farmers), farmers)
        return events

    def test_head_on(self):
        self.assertIn("desvío", self.meet([(-2, 0, 2, 0), (2, 0, -2, 0)]))

    def test_crossing(self):
        self.meet([(0, -2, 0, 2), (-2, 0, 2, 0), (2, 0, -2, 0), (0, 2, 0, -2)])

    def test_shared_entrance(self):
        self.assertIn("puesto", self.meet([(-2, 0, 0, 0), (2, 0, 0, 0), (0, 2, 0, 0)]))

    def test_off(self):
        group = self.meet([(-0.5, 0, 1, 0), (0.5, 0, -1, 0)], enabled=False)
        self.assertEqual(group[0]["x"], group[1]["x"])

    def test_family_activities(self):
        persons = [
            dict(
                uid="R" + str(i),
                age=age,
                homeX=i * 4 + 20,
                homeY=0,
                energy=90,
                connection=55,
            )
            for i, age in enumerate([0, 6, 8, 76])
        ]
        movement = set()
        for tick in range(1, 18):
            batch = self.engine.exchange(
                dict(
                    farmers=[],
                    residents=persons,
                    plots=[dict(crop="empty")],
                    tick=tick,
                    minute=560 + tick,
                    routing=True,
                    avoidance=True,
                    **(dict(walls=[]) if tick == 1 else {}),
                )
            )
            persons = batch["residents"]
            self.assertEqual(persons[0]["gait"], "En pausa")
            self.assertEqual(len(set((p["mapX"], p["mapY"]) for p in persons)), 4)
            movement.update(p["gait"] for p in persons)
        self.assertTrue({"Corriendo", "Paseando"} <= movement)
