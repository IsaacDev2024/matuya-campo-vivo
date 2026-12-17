"""Pruebas de integración con agentes BESA reales y estado aislado."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from campo.live import World, Bridge
from campo.history import History
from campo import humans, dynamics
from campo.chronicle import census


class Humans(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "world.json"
        self.obj = World(
            self.path,
            population=50,
            regional=True,
            expand=True,
            realism=True,
            bridge=object(),
        )
        w = self.obj.state
        w["lab"]["flags"].update(demography=True, households=True)
        self.h = w["homes"][0]
        self.b = self.h["relatives"][0]
        self.a = next(a for a in w["farmers"] if a["id"] == self.h["members"][0])
        self.a.update(x=self.h["x"], y=self.h["y"])
        self.h.update(rota=self.a["id"], until=w["tick"] + 120)
        w["care"]["allowance"] = True
        w["society"]["state"]["budget"] = 200
        self.w = w

    def start(self):
        obj = self.obj
        obj.bridge = Bridge()
        self.addCleanup(obj.close)
        obj.history = History(self.path.with_suffix(".sqlite"))
        obj.bridge.sync(self.w)

    def test_birth_exit_restart(self):
        w = self.w
        original = set(humans.registry(w))
        money = sum(a["cash"] for a in w["farmers"])
        self.start()
        self.assertEqual(w["humanRegistry"]["agents"], len(original))
        self.assertEqual(sum(a["cash"] for a in w["farmers"]), money)
        dynamics.birth(w, self.h)
        uid = self.h["relatives"][-1]["uid"]
        self.obj.advance()
        w = self.obj.state
        self.assertEqual(set(humans.registry(w)), original | {uid})
        self.assertEqual(len(w["lab"]["socialBook"]["people"][uid]["axes"]), 3)
        self.assertEqual(w["humanRegistry"]["agents"], len(original) + 1)
        self.assertTrue(dynamics.death(w, w["farmers"][-1]))
        self.obj.advance()
        w = self.obj.state
        self.assertEqual(w["humanRegistry"]["agents"], len(original))
        saved = humans.registry(w)[uid]
        self.obj.save()
        self.obj.bridge.close()
        self.obj.bridge = Bridge()
        self.obj.bridge.sync(w)
        self.obj.advance()
        self.assertEqual(self.obj.state["humanRegistry"]["agents"], len(original))
        self.assertEqual(
            humans.registry(self.obj.state)[uid]["birthday"], saved["birthday"]
        )

    def test_response_and_accounting(self):
        self.w["minute"] = 359
        self.a["careToday"] = 59
        self.start()
        prev = self.w["care"]["minutes"]
        self.obj.advance()
        w = self.obj.state
        b = humans.registry(w)[self.b["uid"]]
        a = humans.registry(w)[self.a["uid"]]
        self.assertEqual(b["message"]["answer"], "atendido")
        self.assertEqual(b["received"], 1)
        self.assertEqual(w["homes"][0]["provided"], 1)
        self.assertEqual(w["care"]["minutes"] - prev, w["humanRegistry"]["confirmed"])
        self.assertEqual(a["careToday"], 60)
        self.assertAlmostEqual(w["care"]["paid"], w["care"]["rate"])
        for uid in (a["uid"], b["uid"]):
            log = self.obj.history.archive.milestones(uid, w["tick"])
            self.assertTrue(any(b["message"]["key"] in entry[4] for entry in log))
            self.assertFalse(self.obj.history.archive.milestones(uid, w["tick"] - 1))
        self.assertNotIn("cash", b)
        self.assertNotIn("titles", b)
        self.assertEqual(len(census(w)["residents"]), w["humanRegistry"]["agents"])

    def test_travel_no_credit(self):
        self.w["minute"] = 359
        self.a.update(x=22, y=0)
        self.start()
        self.obj.advance()
        w = self.obj.state
        b = humans.registry(w)[self.b["uid"]]
        self.assertEqual(b["message"]["answer"], "en camino")
        self.assertEqual(b["received"], 0)
        self.assertEqual(w["homes"][0]["provided"], 0)

    def test_initiative(self):
        self.w["minute"] = 1080
        self.b.update(hunger=66)
        self.start()
        self.obj.advance()
        w = self.obj.state
        b = humans.registry(w)[self.b["uid"]]
        self.assertTrue(b["message"]["initiative"])
        self.assertEqual(b["received"], 1)
        self.assertLess(b["hunger"], 66)

    def test_rejection(self):
        self.w["minute"] = 1080
        self.b.update(hunger=66)
        self.a.update(energy=8)
        self.start()
        self.obj.advance()
        b = humans.registry(self.obj.state)[self.b["uid"]]
        self.assertEqual(b["message"]["answer"], "aplazado")
        self.assertEqual(b["received"], 0)

    def test_full_school_morning(self):
        w = self.w
        w.update(day=1, minute=389)
        w["life"]["attendance"] = None
        self.start()
        self.obj.advance()
        def enrolled():
            return [r for h in self.obj.state["homes"] for r in h["relatives"] if 5 <= r["age"] < 18]
        pupils = enrolled()
        self.assertGreater(len(pupils), 12)
        self.assertTrue(all(390 <= r["departure"] <= 405 for r in pupils))
        self.assertGreater(len({r["departure"] for r in pupils}), 1)
        for minute in (405, 420, 600, 719, 720):
            self.obj.state["minute"] = minute - 1
            self.obj.advance()
            pupils = enrolled()
            if minute == 405:
                trip = self.obj.state.get("bus", {})
                riders = set(trip.get("children", []))
                self.assertEqual(riders, {r["uid"] for r in pupils if r["action"] == "En ruta escolar"})
                for r in pupils:
                    if r["uid"] in riders:
                        self.assertEqual((r["mapX"], r["mapY"]), (trip["x"], trip["y"]))
                    else:
                        self.assertEqual(r["action"], "Camino a la escuela")
            elif minute < 720:
                self.assertEqual(self.obj.state["life"]["attendance"]["present"], len(pupils))
                self.assertTrue(all(r["action"] == "En la escuela" and r.get("mapX") is None for r in pupils))
            else:
                self.assertTrue(all(r["action"] != "En la escuela" for r in pupils))
                self.assertEqual(len({(r["mapX"], r["mapY"]) for r in pupils}), len(pupils))
        self.obj.state.update(day=6, minute=1439)
        self.obj.advance()
        self.obj.state["minute"] = 419
        self.obj.advance()
        self.assertTrue(all(r["action"] != "En la escuela" for r in enrolled()))

    def test_school_sleep_no_duplicates(self):
        kid = next(r for h in self.w["homes"] for r in h["relatives"] if r["age"] == 8)
        self.w["minute"] = 419
        self.w["day"] = 1
        self.w["life"]["seats"] = 200
        self.start()
        self.obj.advance()
        self.assertEqual(
            humans.registry(self.obj.state)[kid["uid"]]["action"], "En la escuela"
        )
        self.obj.state["minute"] = 1259
        self.obj.advance()
        self.assertEqual(
            humans.registry(self.obj.state)[kid["uid"]]["action"], "Durmiendo"
        )
        self.b["uid"] = self.a["uid"]
        with self.assertRaises(ValueError):
            humans.registry(self.w)
