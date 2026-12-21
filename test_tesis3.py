"""Afecto, salud e índices de la tesis (emociones.py, indices.py, poblacion.py)."""

import unittest

from campo import emociones as emo, indices, poblacion, ebdi
from campo.live import Bridge


def world(**flags):
    on = dict(ebdi=True, apreciacion=True, difuso=True, productividad=True, indicesTesis=True,
              poblacionTesis=False)
    on.update(flags)
    homes = [dict(id=1, members=[1, 2], relatives=[dict(uid="R1", age=80)], pantry={}),
             dict(id=2, members=[3], relatives=[], pantry={})]
    farmers = [dict(id=1, uid="C1", home=1, cash=10.0), dict(id=2, uid="C2", home=1, cash=5.0),
               dict(id=3, uid="C3", home=2, cash=1.0)]
    people = {u: dict(axes=(0.0, 0.0, 0.0)) for u in ("C1", "C2", "C3", "R1")}
    return dict(day=10, minute=600, tick=1, seed=381, homes=homes, farmers=farmers,
                plots=[dict(owner=1, tenant=0), dict(owner=3, tenant=0), dict(owner=3, tenant=0)],
                lab=dict(seed=381, flags=on, socialBook=dict(people=people), outbox=[], events=[], counts={},
                         risk=dict(settings=dict(emotion=70, variability=25))))


class Difuso(unittest.TestCase):
    def test_worked_example_of_the_paper(self):
        # SMCS: E = (felicidad 0,5; esperanza 0,3; seguridad 0,1) → ϕ = 0,84 y c̃ = 0,80 con c = 0,75.
        p = emo.phi((0.5, 0.1, 0.3))
        self.assertAlmostEqual(p, 0.84, places=2)
        self.assertAlmostEqual((1 - 0.5) * 0.75 + 0.5 * p, 0.80, places=2)

    def test_almost_three_levels_by_happiness(self):
        # SMCS: ϕ se comporta casi como una función de tres niveles del signo de la felicidad.
        # Con esperanza y seguridad en 0 se activan a 0,25 los términos «incertidumbre» e
        # «inseguridad» de la fuente (trapecio hasta 0,2), por eso se prueban estados como los del artículo.
        self.assertGreater(emo.phi((0.8, 0.3, 0.3)), 0.8)
        self.assertLess(emo.phi((-0.8, -0.3, -0.3)), 0.2)
        self.assertTrue(0.35 < emo.phi((0.0, 0.0, 0.0)) < 0.55)

    def test_productivity_factor_levels(self):
        self.assertEqual([emo.factor(x) for x in (0.84, 0.6, 0.5, 0.4, 0.16)], [1.12, 1.06, 1.0, 1.0, 0.9])

    def test_social_rule_base(self):
        self.assertGreater(emo.social_contribution(0.9, 0.84), emo.social_contribution(0.1, 0.16))

    def test_susceptibility(self):
        self.assertEqual(emo.susceptibility("DoVitalsGoal"), 0)
        self.assertEqual(emo.susceptibility("CheckCropsGoal"), 0.5)
        zero = [g for g in ebdi.GOALS if emo.susceptibility(g) == 0 and g != emo.SOCIAL_GOAL]
        self.assertEqual(len(zero), 9)


class Apreciacion(unittest.TestCase):
    def test_intensity_signs(self):
        self.assertAlmostEqual(emo.intensity("STARVING", "FAMILY", "FOOD"), -0.88)
        self.assertAlmostEqual(emo.intensity("HARVESTING", "FAMILY", "CROPS"), 0.46)
        self.assertLess(emo.intensity("THIEVING", "STRANGER", "MONEY"), 0)

    def test_linear_forgetting_without_overshoot(self):
        a = emo.forget((0.5, 0.5, 0.5), 1)
        self.assertEqual([round(x, 2) for x in a], [0.26, 0.44, 0.44])
        self.assertEqual(emo.forget((0.1, -0.03, 0.0), 5), (0.0, 0.0, 0.0))

    def test_household_event_reaches_everyone_once_a_day(self):
        w = world()
        self.assertEqual(emo.appraise_home(w, 1, "HARVESTING", "CROPS"), 3)  # C1, C2 y R1
        self.assertEqual(emo.appraise_home(w, 1, "HARVESTING", "CROPS"), 0)
        book = w["lab"]["socialBook"]["people"]
        self.assertAlmostEqual(book["C1"]["axes"][0], 0.23)
        self.assertEqual(book["C3"]["axes"], (0.0, 0.0, 0.0))  # otro hogar: no lo vivió

    def test_off_means_no_change(self):
        w = world(apreciacion=False)
        self.assertFalse(emo.appraise(w, "C1", "THIEVING", "STRANGER", "MONEY"))
        w = world(apreciacion=True)
        w["lab"]["risk"]["settings"]["emotion"] = 0
        self.assertFalse(emo.appraise(w, "C1", "THIEVING", "STRANGER", "MONEY"))

    def test_hunger_at_market_close(self):
        w = world()
        w["minute"] = 1080
        w["homes"][0]["food"] = dict(day=10, missing=2.0)
        w["homes"][1]["food"] = dict(day=10, missing=0.0)
        emo.close(w)
        book = w["lab"]["socialBook"]["people"]
        self.assertLess(book["C1"]["axes"][0], 0)
        self.assertGreater(book["C3"]["axes"][1], 0)


class Productividad(unittest.TestCase):
    def test_factor_travels_with_each_worker(self):
        w = world()
        w["lab"]["socialBook"]["people"]["C1"]["axes"] = (0.8, 0.5, 0.5)
        w["lab"]["socialBook"]["people"]["C2"]["axes"] = (-0.8, -0.5, -0.5)
        emo.prepare(w)
        self.assertEqual([a["productivity"] for a in w["farmers"]], [1.12, 0.9, 1.0])
        w["lab"]["flags"]["productividad"] = False
        emo.prepare(w)
        self.assertEqual({a["productivity"] for a in w["farmers"]}, {1.0})

    def test_land_preparation_progress_is_scaled(self):
        from campo import preparacion
        w = world(preparacion=True)
        w["lab"]["socialBook"]["people"]["C1"]["axes"] = (0.8, 0.5, 0.5)
        w["plots"] = [dict(x=0, y=0, prep=100, owner=1)]
        w["farmers"][0].update(action=preparacion.ACTION, x=0, y=0)
        preparacion.observe(w)
        self.assertAlmostEqual(w["plots"][0]["prep"], 100 - 1.12)


class Besa(unittest.TestCase):
    def choose(self, phi, fuzzy, emotion=1):
        b = Bridge()
        self.addCleanup(b.close)

        def option(key, base, lam):
            return dict(id=key, tier=2, base=base, action=ebdi.TASKS[key], family=ebdi.GOALS[key][2],
                        x=0, y=0, **{"lambda": lam})

        opts = [option("GetTrainingGoal", 0.40, 0.5), option("GetPriceListGoal", 0.50, 0.0)]
        w = dict(tick=1, minute=960, choiceSeed=381, variability=0, emotionWeight=emotion,
                 agendas=dict(C1=dict(happiness=0, security=0, hope=0, fuzzy=fuzzy, phi=phi, options=opts)),
                 farmers=[dict(id=1, uid="C1", reason="Inicio", outing="", assignment="")],
                 plots=[dict(x=6, crop="corn", version=1)])
        return b.exchange(w)[0]["decision"]

    def test_fuzzy_blend_decides_in_besa(self):
        # c̃ = 0,5·0,40 + 0,5·0,84 = 0,62 > 0,50: gana la meta susceptible.
        self.assertEqual(self.choose(0.84, True)["selected"], "GetTrainingGoal")
        # Ánimo bajo: 0,5·0,40 + 0,5·0,16 = 0,28 < 0,45, la meta ni se activa.
        self.assertEqual(self.choose(0.16, True)["selected"], "GetPriceListGoal")
        # Ablación limpia: sin peso emocional λ = 0 y decide la base.
        self.assertEqual(self.choose(0.84, True, emotion=0)["selected"], "GetPriceListGoal")


class Salud(unittest.TestCase):
    def test_health_and_indices(self):
        w = world()
        w["minute"] = 1080
        w["homes"][0]["food"] = dict(day=10, missing=1.0)
        w["homes"][1]["food"] = dict(day=10, missing=0.0)
        indices.setup(w)
        w["homes"][1]["health"] = 80.0
        w["homes"][1]["harvestKg"] = 300.0
        rows = {r["home"]: r for r in indices.day(w)}
        self.assertEqual(rows[1]["health"], 95.0)
        self.assertTrue(80 <= rows[2]["health"] <= 80 + 20 * 1.0 + 1e-9)
        self.assertEqual(rows[2]["plots"], 2)
        # H1 tiene más dinero, H2 más cosecha por parcela: cada uno gana una mitad de P.
        self.assertEqual((rows[1]["P"], rows[2]["P"]), (0.5, 0.5))
        self.assertEqual(w["tesis"]["unmet"], 1)

    def test_heterogeneity_only_when_enabled(self):
        w = world()
        self.assertEqual(poblacion.variation(w, "salud", 1), 1.0)
        w["lab"]["flags"]["poblacionTesis"] = True
        v = [poblacion.variation(w, "salud", h) for h in range(1, 60)]
        self.assertTrue(all(0.6 <= x <= 1.4 for x in v))
        self.assertGreater(max(v) - min(v), 0.4)
        self.assertEqual(v[0], poblacion.variation(w, "salud", 1))


if __name__ == "__main__":
    unittest.main()


class Mundo(unittest.TestCase):
    def test_world_runs_with_all_thesis_options(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from campo.live import World
        from campo.history import History
        from campo import lab
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "world.json"
        obj = World(path, population=50, regional=True, expand=True, realism=True)
        self.addCleanup(obj.close)
        obj.history = History(path.with_suffix(".sqlite"))
        flags = obj.state["lab"]["flags"]
        for k in ("indicesTesis", "productividad", "apreciacion", "difuso", "poblacionTesis", "preparacion"):
            flags[k] = True
        obj.state["minute"] = 959
        for _ in range(25):
            obj.advance(False)
        agendas = [a for a in obj.state["farmers"] if a.get("productivity")]
        self.assertTrue(agendas)
        obj.state["minute"] = 1075
        for _ in range(10):
            obj.advance(False)
        t = obj.state["tesis"]
        self.assertEqual(t["homes"], len([h for h in obj.state["homes"] if h["members"] or h["relatives"]]))
        n = obj.history.db.execute("select count(*) from tesis").fetchone()[0]
        self.assertEqual(n, t["homes"])
        self.assertGreater(obj.history.db.execute("select count(*) from ejes").fetchone()[0], 0)
