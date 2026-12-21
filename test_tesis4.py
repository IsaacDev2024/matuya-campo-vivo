"""Herramientas, agua comprada y metas de la tesis en la deliberación (recursos.py, metasbdi.py)."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from campo import recursos, metasbdi, ebdi


def world(**flags):
    on = dict(recursos=True, metasTesis=True, sinMagia=False, ebdi=True, poblacionTesis=False)
    on.update(flags)
    homes = [dict(id=1, x=0, y=0, members=[1, 2], relatives=[], pantry={}),
             dict(id=2, x=5, y=5, members=[3], relatives=[], pantry={})]
    farmers = [dict(id=1, uid="C1", home=1, cash=10.0), dict(id=2, uid="C2", home=1, cash=5.0),
               dict(id=3, uid="C3", home=2, cash=1.0)]
    plots = [dict(x=1, y=1, owner=1, tenant=0, crop="corn", dry=True, water=10.0),
             dict(x=6, y=6, owner=3, tenant=0, crop="empty", dry=False, water=60.0)]
    return dict(day=10, minute=1000, tick=1, homes=homes, farmers=farmers, plots=plots, rural=dict(),
                lab=dict(seed=381, flags=on, outbox=[], events=[], counts={},
                         people={str(i): dict(contacts=[j for j in (1, 2, 3) if j != i]) for i in (1, 2, 3)},
                         socialBook=dict(people={u: dict(axes=(0.0, 0.0, 0.0)) for u in ("C1", "C2", "C3")})))


class Banderas(unittest.TestCase):
    def test_options_exist_and_start_off(self):
        from campo import lab
        for k in ("recursos", "metasTesis"):
            self.assertIs(lab.FLAGS[k], False)


class Herramientas(unittest.TestCase):
    def test_tools_limit_the_crew_and_wear_out(self):
        w = world()
        recursos.setup(w)
        self.assertEqual(w["homes"][0]["tools"], recursos.TOOLS_START)
        w["homes"][0]["tools"] = 1
        crew = recursos.crew(w, w["plots"][0], w["farmers"][:2])
        self.assertEqual(len(crew), 1)
        recursos.wear(w, w["plots"][0], recursos.TOOL_LIFE_MIN)
        self.assertEqual(w["homes"][0]["tools"], 0)
        self.assertEqual(recursos.crew(w, w["plots"][0], w["farmers"][:2]), [])

    def test_off_changes_nothing(self):
        w = world(recursos=False)
        self.assertEqual(len(recursos.crew(w, w["plots"][0], w["farmers"][:2])), 2)
        self.assertTrue(recursos.can_irrigate(w, w["plots"][0]))

    def test_need_is_detected_from_own_plots(self):
        w = world()
        recursos.setup(w)
        w["homes"][0]["tools"] = 1
        self.assertFalse(recursos.needs_tools(w, w["homes"][0]))  # nada por preparar
        w["plots"][0]["prep"] = 300
        self.assertTrue(recursos.needs_tools(w, w["homes"][0]))  # 2 adultos, 1 herramienta


class Agua(unittest.TestCase):
    def test_water_is_bought_and_spent(self):
        w = world()
        recursos.setup(w)
        z = w["plots"][0]
        self.assertFalse(recursos.can_irrigate(w, z))
        self.assertTrue(recursos.needs_water(w, w["homes"][0]))
        cash = sum(a["cash"] for a in w["farmers"][:2])
        got = recursos.buy_water(w, w["farmers"][0])
        self.assertEqual(got, recursos.WATER_BUY)
        cost = recursos.water_cost_um(recursos.WATER_BUY)
        self.assertAlmostEqual(cash - sum(a["cash"] for a in w["farmers"][:2]), cost)
        self.assertAlmostEqual(w["rural"]["fund"], cost)  # sin magia: el pago llega al fondo
        self.assertTrue(recursos.can_irrigate(w, z))
        recursos.irrigated(w, z)
        self.assertEqual(w["homes"][0]["water"], recursos.WATER_BUY - recursos.WATER_PER_HA)

    def test_price_of_the_thesis(self):
        # 30 unidades a 3 COP = 90 COP por riego de una hectárea.
        from campo.credito import um
        self.assertAlmostEqual(recursos.water_cost_um(30), um(90))


class Metas(unittest.TestCase):
    def offers(self, w, uid="C1"):
        a = next(x for x in w["farmers"] if x["uid"] == uid)
        p = w["lab"]["socialBook"]["people"][uid]
        out = []

        def offer(key, base, place=None, **extra):
            out.append(dict(id=key, base=base, **extra))

        metasbdi.offers(w, a, p, offer)
        return {o["id"]: o for o in out}

    def test_detection_follows_own_state(self):
        w = world()
        o = self.offers(w)
        self.assertIn("ObtainWaterGoal", o)  # P1 seca y sin agua comprada
        self.assertNotIn("PlantCropGoal", o)  # su parcela tiene maíz
        self.assertIn("WasteTimeAndResourcesGoal", o)
        self.assertEqual(o["WasteTimeAndResourcesGoal"]["base"], 0.1)
        o = self.offers(w, "C3")
        self.assertEqual(o["PlantCropGoal"]["plot"], 1)
        self.assertEqual(o["PlantCropGoal"]["base"], 0.98)

    def test_off_offers_nothing(self):
        self.assertEqual(self.offers(world(metasTesis=False)), {})

    def test_every_goal_has_an_action_known_to_besa(self):
        for k, action in metasbdi.TASKS.items():
            self.assertEqual(ebdi.TASKS[k], action)
            self.assertIn(k, ebdi.GOALS)

    def test_plant_picks_the_best_known_crop(self):
        w = world()
        w["lab"]["socialBook"]["people"]["C3"]["quote"] = dict(corn=0.1, rice=0.1, beans=1.0, yam=0.01)
        d = dict(minutes=10)
        metasbdi.plant(w, w["farmers"][2], 1, d)
        z = w["plots"][1]
        self.assertEqual(z["crop"], "beans")  # 1500 kg × 1,0 / 90 días es lo más alto
        self.assertGreater(z["cycle"], 0)

    def test_asking_for_help_reaches_the_donor(self):
        w = world()
        a = w["farmers"][2]
        option = dict(id="SearchForHelpAndNecessityGoal", peer=1)
        metasbdi.execute(w, a, dict(minutes=10), option)
        self.assertEqual(w["homes"][0]["asked"], {"2": 10})


class Mundo(unittest.TestCase):
    def test_world_runs_with_goals_and_resources(self):
        from campo.live import World
        from campo.history import History
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "world.json"
        obj = World(path, population=50, regional=True, expand=True, realism=True)
        self.addCleanup(obj.close)
        obj.history = History(path.with_suffix(".sqlite"))
        flags = obj.state["lab"]["flags"]
        for k in ("indicesTesis", "productividad", "apreciacion", "difuso", "poblacionTesis", "preparacion",
                  "recursos", "metasTesis", "sinMagia"):
            flags[k] = True
        obj.state["minute"] = 959
        seen = set()
        for _ in range(130):
            obj.advance(False)
            for p in obj.state["lab"]["socialBook"]["people"].values():
                d = p.get("intention") or {}
                seen.update(o["id"] for o in d.get("options", []))
        self.assertTrue(seen & set(metasbdi.TASKS), seen)
        self.assertTrue(all("tools" in h for h in obj.state["homes"]))


if __name__ == "__main__":
    unittest.main()
