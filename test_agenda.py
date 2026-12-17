import json
from unittest import TestCase
from campo import agenda, obras, inmuebles
from test_obras import setup, total


def negotiate(price=34):
    w = setup()
    people = {a["id"]: a for a in w["farmers"]}
    obras.prepare(w)
    obras.close(w)
    w["minute"] = 1081
    agenda.invite(w, people)
    a = next(a for a in people.values() if "quote" in a)
    a["quote"]["ask"] = price
    agenda.agree(w)
    w["day"] += 1
    w["minute"] = 540
    return json.loads(json.dumps(w)), a["uid"]


class Calendar(TestCase):
    def test_reprice_and_pay(self):
        w, u = negotiate()
        people = {a["id"]: a for a in w["farmers"]}
        a = next(x for x in people.values() if x["uid"] == u)
        c = agenda.diary(w)["slots"][u]
        self.assertEqual(c["status"], agenda.OPEN)
        self.assertEqual(c["price"], 34)
        a.update(assignment="", careDuty=True)
        agenda.schedule(w, people)
        self.assertEqual(a["assignment"], "")
        a.update(careDuty=False)
        agenda.schedule(w, people)
        self.assertEqual(a["assignment"], agenda.ACTION)
        a["action"] = "En camino"
        agenda.observe(w)
        self.assertEqual(c["minutes"], 0)
        a["action"] = agenda.ACTION
        for _ in range(11):
            w["minute"] += 1
            agenda.observe(w)
        self.assertEqual(c["status"], "Pagado")
        self.assertEqual(agenda.diary(w)["reputation"][u]["onTime"], 1)
        self.assertEqual(a["cash"], 8.34)
        self.assertEqual(obras.book(w)["plans"]["1"]["units"], 2)
        self.assertAlmostEqual(total(w), 32)

    def test_cancel_renegotiate_expire(self):
        w, u = negotiate(50)
        self.assertEqual(agenda.diary(w)["slots"][u]["status"], "Rechazado")
        w, u = negotiate()
        w["homes"][0]["condition"] = 99
        agenda.observe(w)
        self.assertEqual(agenda.diary(w)["slots"][u]["status"], "Cancelado")
        self.assertFalse(agenda.diary(w)["reputation"])
        w, u = negotiate()
        w["minute"] = 600
        agenda.observe(w)
        self.assertEqual(agenda.diary(w)["slots"][u]["end"], 660)
        w["minute"] = 660
        agenda.observe(w)
        self.assertLess(agenda.diary(w)["reputation"][u]["score"], 0.5)
        self.assertAlmostEqual(total(w), 32)


class Property(TestCase):
    def test_legacy_stock_and_occupancy(self):
        v = dict(ready=0, constructionSite=dict(x=1, y=1), tasks={}, built=1)
        w = dict(day=1, village=v, lab=dict(dynamics=dict(weddings=0)), homes=[])
        sites = [(1, 1), (2, 2), (3, 3), (4, 4)]
        for _ in range(2):
            inmuebles.plan(w, sites, 15)
            inmuebles.deliver(w, v["tasks"].pop("Construcción"))
        inmuebles.plan(w, sites, 15)
        self.assertFalse(v["tasks"])
        self.assertEqual(len(v["vacant"]), 3)
        h = dict(id=1)
        inmuebles.occupy(v, 0, h)
        self.assertEqual(h["condition"], 100)
        self.assertEqual(v["ready"], 1)
        self.assertEqual(len(v["vacant"]), 2)

    def test_unfinished_delivery_and_wear(self):
        h = dict(id=1, level=1)
        t = dict(lot=1, work=180)
        v = dict(tasks={"Construcción": t}, built=0)
        inmuebles.occupy(v, 1, h)
        self.assertTrue(h["unfinished"])
        self.assertEqual(t["work"], 180)
        inmuebles.deliver(dict(homes=[h], village=v), t)
        self.assertNotIn("unfinished", h)
        self.assertFalse(v["vacant"])
        value = inmuebles.value(h)
        inmuebles.damage(h, 4)
        inmuebles.damage(h, 7)
        inmuebles.improve(h, 3)
        self.assertLess(inmuebles.value(h), value)
        self.assertEqual((h["wearTotal"], h["condition"]), (11, 92))

    def test_contractor_relief_and_payroll(self):
        from campo import oficios

        w = setup()
        w["lab"]["flags"]["careers"] = True
        w["lab"]["socialBook"]["staff"] = {}
        w["minute"] = 540
        w["society"]["state"] = dict(enabled=True, budget=20)
        job = "Construcción"
        task = dict(x=1, y=1, lot=1, name="Casa", work=0)
        contract = dict(uid="C1", rate=3, minutes=0)
        w["village"] = dict(
            tasks={job: task}, contracts={job: contract}, shifts={}, due={}
        )
        people = {a["id"]: a for a in w["farmers"]}
        for i, a in people.items():
            a.update(
                community=0,
                assignment="",
                outing="",
                careDuty=False,
                houseTask=0,
                absent=False,
                action="",
            )
            w["lab"]["people"][str(i)].update(duty=0.8, ill=0, skill=0.7)
        people[1].update(contract=job, absent=True)
        oficios.assign(w, people)
        self.assertEqual(task["relief"], "C2")
        people[2]["action"] = people[2]["assignment"]
        oficios.account(w)
        self.assertEqual(w["village"]["due"], {"C2": 3})
        self.assertEqual(contract["minutes"], 0)
        self.assertEqual(task["work"], 1)
        self.assertEqual(w["society"]["state"]["budget"], 8)
