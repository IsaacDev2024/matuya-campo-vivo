"""Selva cerrada: nadie cruza el bosque; se sale caminando por la carretera del oeste."""

from unittest import TestCase

from campo import selva
from campo.evidence import profile


def world(flag=True):
    farmers = [dict(id=i, uid=f"C{i}", home=i, community=0, cash=10.0, energy=80, action="")
               for i in (1, 2)]
    return dict(
        day=8, minute=330, tick=1, seed=7, farmers=farmers,
        town=dict(half=62, pitch=5.6, rings=10, core=5),
        lab=dict(seed=7, flags=dict(selva=flag), people={}, outbox=[], events=[], counts={}),
    )


class Road(TestCase):
    def test_exit_is_the_west_road_on_the_outer_ring(self):
        self.assertEqual(selva.exit_point(world()), (-56.0, 0.0))

    def test_traveller_walks_to_the_road_and_only_then_leaves(self):
        w = world()
        a = w["farmers"][0]
        selva.leave(w, a, 7, "Trabajo temporal durante 7 días")
        p = profile(w, a)
        self.assertEqual(p.get("away", 0), 0)
        people = {x["id"]: x for x in w["farmers"]}
        selva.schedule(w, people)
        self.assertEqual(a["assignment"], selva.ACTION)
        self.assertEqual((a["destX"], a["destY"]), (-56.0, 0.0))
        self.assertNotIn("assignment", people[2])
        a["action"] = "En camino"
        selva.observe(w)
        self.assertEqual(p.get("away", 0), 0)
        self.assertFalse(a.get("absent"))
        w["day"] = 9  # llegó al día siguiente: los 7 días cuentan desde ahí
        a["action"] = selva.ACTION
        selva.observe(w)
        self.assertEqual(p["away"], 16)
        self.assertTrue(a["absent"])
        self.assertNotIn("leaving", p)

    def test_second_trip_does_not_replace_a_pending_one(self):
        w = world()
        a = w["farmers"][0]
        selva.leave(w, a, 7, "Trabajo temporal durante 7 días")
        selva.leave(w, a, 4, "Aprendizaje regional de cuatro días", apprenticeship=True)
        self.assertEqual(profile(w, a)["leaving"]["days"], 7)
        self.assertFalse(profile(w, a).get("apprenticeship"))

    def test_nobody_sets_out_late_at_night(self):
        w = world()
        w["minute"] = selva.LATE
        selva.leave(w, w["farmers"][0], 7, "Trabajo temporal durante 7 días")
        selva.schedule(w, {x["id"]: x for x in w["farmers"]})
        self.assertNotIn("assignment", w["farmers"][0])

    def test_turning_the_flag_off_lets_pending_trips_go_as_before(self):
        w = world()
        a = w["farmers"][0]
        selva.leave(w, a, 4, "Aprendizaje regional de cuatro días")
        w["lab"]["flags"]["selva"] = False
        selva.observe(w)
        self.assertEqual(profile(w, a)["away"], 12)
        self.assertTrue(a["absent"])


def frontier_world():
    w = world()
    w["lab"]["flags"]["peligros"] = True
    w["homes"] = [dict(id=1, x=-47.6, y=-14.0, animals=dict(vacas=0)), dict(id=2, x=-26.0, y=-2.0, animals={})]
    w["farmers"][0].update(age=35, x=-47.6, y=-14.0)
    w["farmers"][1].update(age=40, x=-26.0, y=-2.0)
    w["plots"] = [dict(x=-53.2, y=-14.0, owner=2, tenant=0, district=0, segment=1, community=0, priceIndex=0.5)]
    return w


class Frontier(TestCase):
    def test_frontier_is_the_ring_just_outside_the_farm_roads(self):
        sites = selva.frontier(world())
        self.assertEqual(len(sites), 84)
        self.assertTrue(all(abs(max(abs(x), abs(y)) - 58.8) < 1e-6 for x, y in sites))

    def test_landless_risk_taker_claims_the_nearest_lot(self):
        w = frontier_world()
        profile(w, w["farmers"][0])["temperament"] = 0.9
        people = {a["id"]: a for a in w["farmers"]}
        selva.decide(w, people)
        lots = [l for l in selva.land(w)["lots"].values() if l.get("home")]
        self.assertEqual(len(lots), 1)
        self.assertEqual((lots[0]["home"], lots[0]["worker"]), (1, 1))
        self.assertLess(abs(lots[0]["y"] + 14.0), 3)
        self.assertEqual(selva.opening(w)[0][4:], [0, 0])

    def test_cautious_person_does_not_go_into_the_forest(self):
        w = frontier_world()
        profile(w, w["farmers"][0])["temperament"] = 0.3
        selva.decide(w, {a["id"]: a for a in w["farmers"]})
        self.assertFalse(selva.land(w)["lots"])
        self.assertEqual(selva.land(w)["declined"], 1)

    def test_remembered_accidents_make_people_give_up(self):
        from campo import peligros
        w = frontier_world()
        a = w["farmers"][0]
        profile(w, a)["temperament"] = 0.9
        people = {x["id"]: x for x in w["farmers"]}
        selva.decide(w, people)
        for _ in range(2):
            peligros.remember(w, a["uid"], "mordedura de serpiente", "selva", "grave", "vivido")
        selva.decide(w, people)
        lot = next(iter(selva.land(w)["lots"].values()))
        self.assertIsNone(lot["home"])
        self.assertEqual(selva.opening(w), [])

    def test_clearing_is_slow_then_dries_then_becomes_a_plot(self):
        w = frontier_world()
        profile(w, w["farmers"][0])["temperament"] = 0.9
        people = {a["id"]: a for a in w["farmers"]}
        selva.decide(w, people)
        a = people[1]
        w["minute"] = 400
        selva.frontier_schedule(w, people)
        self.assertEqual(a["assignment"], selva.CLEARING)
        a["action"] = selva.CLEARING
        for _ in range(selva.LOT_WORK - 1):
            selva.frontier_observe(w)
        lot = next(iter(selva.land(w)["lots"].values()))
        self.assertEqual(lot["stage"], "tala")
        selva.frontier_observe(w)
        self.assertEqual(lot["stage"], "secado")
        w.update(day=w["day"] + selva.DRY_DAYS, minute=0)
        selva.frontier_observe(w)
        self.assertEqual(lot["stage"], "abierto")
        z = w["plots"][lot["plot"]]
        self.assertEqual((z["owner"], z["ownerHome"], z["crop"], z["frontier"]), (1, 1, "empty", True))


class Temperament(TestCase):
    def test_learned_risk_does_not_change_fear_of_the_forest(self):
        w = frontier_world()
        a = w["farmers"][0]
        first = selva.temperament(w, a)
        profile(w, a)["risk"] = 0.95
        self.assertEqual(selva.temperament(w, a), first)


class Review(TestCase):
    def test_one_time_review_releases_lots_the_family_would_not_take(self):
        w = frontier_world()
        people = {a["id"]: a for a in w["farmers"]}
        lots = selva.land(w)["lots"]
        lots["a"] = dict(x=-58.8, y=-14.0, work=500, stage="tala", home=1, worker=1)
        lots["b"] = dict(x=-58.8, y=-8.4, work=900, stage="tala", home=2, worker=2)
        profile(w, people[1])["temperament"] = 0.95
        profile(w, people[2])["temperament"] = 0.2
        w["plots"][0]["owner"] = 0  # el hogar 2 tampoco tiene tierra
        selva.review(w, people)
        self.assertEqual(lots["a"]["home"], 1)
        self.assertIsNone(lots["b"]["home"])
        self.assertEqual(lots["b"]["work"], 900)
        lots["a"]["home"] = None
        selva.review(w, people)  # solo una vez
        self.assertEqual(selva.land(w)["released"], 1)
