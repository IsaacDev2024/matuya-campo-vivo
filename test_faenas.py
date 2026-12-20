"""Faenas rurales como compromisos que el agente BESA cumple o no (bandera sinMagia)."""

from unittest import TestCase

from campo import faenas, fabricas


def world(flag=True):
    farmers = [dict(id=i, uid=f"C{i}", home=i, community=0, cash=50.0, energy=80, action="")
               for i in (1, 2)]
    return dict(
        day=9, minute=340, tick=1, farmers=farmers,
        homes=[dict(id=1, x=-20.0, y=4.0, pasture=0, animals=dict(gallinas=6, vacas=1), pantry={}),
               dict(id=2, x=-10.0, y=4.0, pantry={})],
        plots=[dict(crop="empty", use="potrero", owner=1, tenant=0, x=-40.0, y=-3.0, fertility=30.0)],
        shop=dict(cash=500.0, stock={}),
        lab=dict(flags=dict(sinMagia=flag), people={}, outbox=[], events=[], counts={}),
    )


class Offer(TestCase):
    def test_milking_is_offered_at_dawn_at_the_pasture(self):
        w = world()
        people = {a["id"]: a for a in w["farmers"]}
        faenas.schedule(w, people)
        a = people[1]
        self.assertEqual(a["assignment"], "Ordeñando")
        self.assertEqual((a["destX"], a["destY"]), (-40.0, -3.0))
        self.assertNotIn("assignment", people[2])

    def test_busy_or_ill_people_are_not_asked(self):
        w = world()
        w["farmers"][0]["careDuty"] = True
        faenas.schedule(w, {a["id"]: a for a in w["farmers"]})
        self.assertFalse(w["farmers"][0].get("assignment"))

    def test_off_offers_nothing(self):
        w = world(False)
        faenas.schedule(w, {a["id"]: a for a in w["farmers"]})
        self.assertNotIn("assignment", w["farmers"][0])


class Observe(TestCase):
    def test_chore_counts_only_when_the_agent_does_it(self):
        w = world()
        a = w["farmers"][0]
        a.update(assignment="Ordeñando", action="En camino")
        faenas.observe(w)
        self.assertFalse(faenas.done(w, "ordeño", 1))
        a["action"] = "Ordeñando"
        for _ in range(faenas.MIN_CHORE):
            faenas.observe(w)
        self.assertTrue(faenas.done(w, "ordeño", 1))

    def test_factory_minutes_are_counted(self):
        w = world()
        w["minute"] = 900
        w["fabricas"] = dict(plants={"molino-0": dict(kind="molino", side=0, owner=2, stock=0.0, x=1.0, y=1.0)})
        a = w["farmers"][1]
        a.update(assignment=faenas.LABEL["molino"], action=faenas.LABEL["molino"])
        faenas.observe(w)
        faenas.observe(w)
        self.assertEqual(fabricas.worked(w, w["fabricas"]["plants"]["molino-0"]), 2)

    def test_delivery_is_offered_only_with_goods_ready(self):
        w = world()
        w["minute"] = 970
        p = dict(kind="trapiche", side=0, owner=2, stock=3.0, x=1.0, y=1.0, ready=0.0)
        w["fabricas"] = dict(plants={"trapiche-0": p})
        people = {a["id"]: a for a in w["farmers"]}
        faenas.schedule(w, people)
        self.assertFalse(people[2].get("assignment"))
        p["ready"] = 2.0
        faenas.schedule(w, people)
        self.assertEqual(people[2]["assignment"], "Llevando aceite a la tienda")
