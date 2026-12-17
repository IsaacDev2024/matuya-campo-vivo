"""Interacciones entre personas registradas en la misma plataforma BESA."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from campo import bonds, humans
from campo.chronicle import census
from campo.live import World
from campo.history import History
from deploy import application


class Bonds(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "world.json"
        obj = self.obj = World(
            path, population=50, regional=True, expand=True, realism=True
        )
        self.addCleanup(obj.close)
        obj.history = History(path.with_suffix(".sqlite"))
        w = self.w = obj.state
        w["lab"]["flags"].update(socialLife=True, demography=True)
        self.by = humans.registry(w)
        self.where = {a["uid"]: a["home"] for a in w["farmers"]}
        self.where.update(
            {r["uid"]: h["id"] for h in w["homes"] for r in h["relatives"]}
        )
        self.ps = bonds.setup(w)["people"]
        self.a, self.b = [a for a in w["farmers"] if a["role"] == "Hija adulta"][:2]
        self.child = next(
            r for r in self.by.values() if 12 <= r["age"] < 18 and not r.get("id")
        )
        obj.bridge.sync(w)

    def ask(self, a, b, kind, **terms):
        w = self.w
        w["tick"] += 1
        z = bonds.proposal(w, a, b, kind)
        z.update(initiative=0.99, openness=0.99)
        z.update(terms)
        (r,) = self.obj.bridge.exchange(dict(dialogues=[z]))
        if r["status"] != "omitida":
            bonds.apply(w, self.by, self.where, r)
        return r

    def test_counteroffer_archive(self):
        a, b = self.a, self.b
        a["cash"] = 20
        before = a["cash"] + b["cash"]
        r = self.ask(a, b, "asesoría", offer=30, reserve=50, budget=40)
        self.assertEqual(r["status"], "rechazada")
        self.assertEqual(a["cash"], 20)
        r = self.ask(a, b, "asesoría", offer=30, reserve=50, budget=65)
        self.assertTrue(r["counter"])
        bonds.apply(self.w, self.by, self.where, r)
        self.assertEqual(a["cash"], 19.5)
        self.assertAlmostEqual(a["cash"] + b["cash"], before)
        self.obj.history.archive.record(self.w)
        client = application(self.obj, None).test_client()
        self.assertNotIn("socialBook", client.get("/live").get_json()["lab"])
        self.assertIn("socialBook", self.w["lab"])
        for person in (a, b):
            url = "/dialogues?uid=" + person["uid"] + "&tick="
            self.assertEqual(len(client.get(url + str(self.w["tick"])).get_json()), 2)
            self.assertEqual(client.get(url + "0").get_json(), [])
        self.assertEqual(client.get("/dialogues?uid=X&tick=10").status_code, 400)

    def test_union(self):
        a, b, w = self.a, self.b, self.w
        self.assertEqual(self.ask(self.child, a, "noviazgo")["status"], "omitida")
        self.ask(a, b, "noviazgo")
        self.assertNotIn("dating", self.ps[a["uid"]])
        for _ in range(3):
            w["day"] += 1
            self.ask(a, b, "presentación")
        self.ask(a, b, "noviazgo")
        self.assertEqual(self.ps[a["uid"]]["dating"], b["uid"])
        self.ask(a, b, "hogar")
        self.assertFalse(w["lab"]["socialBook"]["pending"])
        w["day"] += 21
        self.ask(a, b, "hogar")
        n = len(w["homes"])
        bonds.midnight(w)
        self.assertEqual(len(w["homes"]), n + 1)
        self.assertEqual(a["home"], b["home"])
        self.assertEqual(set(self.by), set(humans.registry(w)))

    def test_learning(self):
        w, c = self.w, self.child
        c.update(received=1000, attended=True)
        w.update(minute=1140)
        bonds.development(w, self.by, self.where)
        p = self.ps[c["uid"]]
        self.assertGreater(p["security"], 0.5)
        self.assertIn(c["interest"], p["options"])
        self.ask(c, self.a, "clase")
        self.assertEqual(p["lessons"], 1)
        self.assertEqual(self.ps[self.a["uid"]]["services"], 1)
        for day in range(3):
            for a, b in ((self.a, self.b), (self.a, c)):
                for x, y in ((a, b), (b, a)):
                    bonds.touch(self.ps[x["uid"]], y["uid"], day)
        self.assertTrue(census(w)["circles"])
        w["lab"]["flags"]["socialLife"] = False
        self.assertFalse(census(w)["circles"])

    def test_service_requires_presence(self):
        w = self.w
        a, b = self.a, self.b
        w.update(minute=540)
        w["lab"]["socialBook"]["staff"] = {"Promoción de salud": b["uid"]}
        a["action"] = "En consulta"
        b["action"] = "En camino"

        def requests():
            return [
                r
                for r in bonds.opportunities(w, self.by, self.where)
                if r["kind"] == "orientación"
            ]

        self.assertFalse(requests())
        b["action"] = "Orientando en salud"
        self.assertEqual(requests()[0]["source"], a["uid"])
        self.assertFalse(requests())
        r = self.ask(a, b, "orientación")
        self.assertEqual(r["factors"][a["uid"]]["bond"], 0)
        self.assertGreater(bonds.bond(self.ps[a["uid"]], b["uid"]), 0)
