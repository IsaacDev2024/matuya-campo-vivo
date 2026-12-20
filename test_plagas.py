"""Plagas que se contagian entre parcelas vecinas (parámetros de WellProdSim)."""

from unittest import TestCase

from campo import plagas


def world():
    plots = [dict(x=x * 5.6, y=0.0, cycle=120, pest=False, protection=0) for x in range(5)]
    return dict(day=3, tick=1, minute=0, town=dict(pitch=5.6), plots=plots,
                lab=dict(seed=9, flags=dict(contagio=True), events=[], outbox=[], counts={}))


class Spread(TestCase):
    def test_neighbors_are_one_grid_step_away(self):
        n = plagas.neighbors(world())
        self.assertEqual(sorted(n[2]), [1, 3])
        self.assertEqual(n[0], [1])

    def test_risk_grows_daily_without_protection(self):
        w = world()
        w["plots"][1]["protection"] = 5
        plagas.day(w)
        self.assertEqual(w["plots"][0].get("risk"), 0.02)
        self.assertEqual(w["plots"][1]["risk"], 0.0)

    def test_infected_neighbors_spread_the_pest(self):
        hits_near = hits_far = 0
        for day in range(300):
            w = world()
            w["day"] = day
            w["plots"][1]["pest"] = True
            plagas.day(w)
            hits_near += w["plots"][2]["pest"]
            hits_far += w["plots"][4]["pest"]
        self.assertGreater(hits_near, 3 * hits_far)

    def test_off_does_nothing(self):
        w = world()
        w["lab"]["flags"]["contagio"] = False
        self.assertEqual(plagas.day(w), 0)
        self.assertNotIn("risk", w["plots"][0])
