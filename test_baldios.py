"""Ocupación de baldíos: el Estado recupera solo si se entera antes del plazo."""

from unittest import TestCase

from campo import baldios, parametros, lab as labmod


def lab(**flags):
    return dict(seed=4, flags=dict(baldios=True, **flags), events=[], outbox=[], counts={}, people={})


def world(since=0, day=10):
    farmers = [dict(id=1, home=1, age=40, x=0.0, y=0.0, cash=5, titles=1),
               dict(id=2, home=2, age=35, x=40.0, y=40.0, cash=5, titles=0)]
    plots = [dict(owner=1, ownerHome=1, tenant=0, crop="corn", biomass=3.0, age=20, cycle=120, growth=10,
                  stage="Creciendo", frontier=True, x=50.0, y=50.0)]
    lots = {"50.00,50.00": dict(x=50.0, y=50.0, home=1, worker=1, since=since, stage="abierto", plot=0)}
    return dict(day=day, tick=1, minute=540, farmers=farmers, plots=plots, homes=[dict(id=1), dict(id=2)],
                society=dict(events=[]), land=dict(), selva=dict(lots=lots, declined=0, decided=0),
                lab=lab())


class Occupation(TestCase):
    def setUp(self):
        self.old = baldios.DENUNCIA
        baldios.DENUNCIA = 1.0

    def tearDown(self):
        baldios.DENUNCIA = self.old

    def test_nobody_reports_what_nobody_saw(self):
        w = world()
        baldios.travel(w, w["farmers"][1])
        self.assertEqual(w["baldios"]["reports"], {})

    def test_neighbour_who_passes_by_learns_of_it(self):
        w = world()
        w["minute"] = 600
        w["farmers"][1].update(x=52.0, y=49.0)
        baldios.observe(w)
        self.assertIn(2, w["selva"]["lots"]["50.00,50.00"]["knownBy"])

    def test_report_before_the_term_leads_to_recovery(self):
        w = world()
        w["selva"]["lots"]["50.00,50.00"]["knownBy"] = [2]
        baldios.travel(w, w["farmers"][1])
        self.assertIn("50.00,50.00", w["baldios"]["orders"])
        self.assertEqual(w["plots"][0]["owner"], 1)  # aún no: la diligencia tarda
        w["day"] += baldios.RECUPERA
        baldios.day(w)
        z = w["plots"][0]
        self.assertEqual((z["owner"], z["crop"], z.get("estado")), (0, "empty", True))
        self.assertIsNone(w["selva"]["lots"]["50.00,50.00"]["home"])
        self.assertEqual(w["baldios"]["recovered"], 1)

    def test_occupant_does_not_report_itself(self):
        w = world()
        w["selva"]["lots"]["50.00,50.00"]["knownBy"] = [1]
        baldios.travel(w, w["farmers"][0])
        self.assertEqual(w["baldios"]["reports"], {})

    def test_after_the_term_the_state_no_longer_recovers(self):
        w = world(since=0, day=baldios.PLAZO + 1)
        w["selva"]["lots"]["50.00,50.00"]["knownBy"] = [2]
        baldios.travel(w, w["farmers"][1])
        self.assertEqual(w["baldios"]["orders"], {})
        self.assertEqual(w["baldios"]["kept"], 1)
        self.assertEqual(w["plots"][0]["owner"], 1)

    def test_occupant_with_the_term_gets_a_title(self):
        w = world(since=0, day=baldios.PLAZO + 1)
        while w["day"] % 7 != baldios.ASK_DAY:
            w["day"] += 1
        baldios.day(w)
        self.assertEqual(len(w["baldios"]["titles"]), 1)
        w["day"] += baldios.TITULO
        baldios.day(w)
        self.assertTrue(w["plots"][0]["titled"])
        self.assertEqual(w["baldios"]["titled"], 1)

    def test_off_does_nothing(self):
        w = world()
        w["lab"]["flags"]["baldios"] = False
        w["selva"]["lots"]["50.00,50.00"]["knownBy"] = [2]
        baldios.travel(w, w["farmers"][1])
        self.assertNotIn("baldios", w)


class Parameters(TestCase):
    def w(self):
        return dict(lab=dict(flags={}, events=[], outbox=[], counts={}, params={}), society=dict(events=[]), day=1, tick=1, minute=0)

    def tearDown(self):
        parametros.apply(self.w())  # devuelve los módulos al valor del código

    def test_every_new_mechanism_value_is_listed_with_its_source(self):
        r = parametros.registry()
        for key in ("credito.COP", "credito.ASK_COP", "via.CUT", "agro.FLOOD_MM", "baldios.PLAZO",
                    "baldios.DENUNCIA", "adjudicacion.WAIT", "livelihoods.INFORMAL_WEEK", "preparacion.COMMONS_CREW"):
            self.assertIn(key, r)
        self.assertEqual(r["baldios.PLAZO"]["origin"], "norma")
        self.assertEqual(r["credito.ASK_COP"]["origin"], "tesis")
        self.assertEqual(r["via.CUT"]["origin"], "delegación")
        self.assertEqual(r["adjudicacion.COMUNES_MIN"]["origin"], "modelador")
        self.assertNotIn("society.EPS", r)

    def test_change_applies_and_reset_restores_the_code_value(self):
        from campo import credito
        w = self.w()
        parametros.configure(w, "credito.COP", 50_000)
        self.assertEqual(credito.COP, 50_000)
        self.assertAlmostEqual(credito.ask_below(), 6.0)
        parametros.configure(w, "credito.COP", None)
        self.assertEqual(credito.COP, 12_500)
        self.assertEqual(w["lab"]["params"], {})

    def test_another_world_without_changes_gets_code_values(self):
        from campo import via
        w = self.w()
        parametros.configure(w, "via.CUT", 120.0)
        parametros.apply(self.w())
        self.assertEqual(via.CUT, 80.0)
        parametros.apply(w)
        self.assertEqual(via.CUT, 120.0)

    def test_bad_values_are_refused(self):
        w = self.w()
        for key, v in (("via.CUT", -1), ("via.DAYS", 2.5), ("via.CUT", "x"), ("adjudicacion.COMUNALES", 1), ("nada.X", 1)):
            with self.assertRaises(ValueError):
                parametros.configure(w, key, v)

    def test_lab_configure_routes_param(self):
        w = self.w()
        w["lab"]["flags"] = dict(labmod.FLAGS)
        labmod.configure(w, dict(key="param", name="baldios.RECUPERA", value=45))
        self.assertEqual(baldios.RECUPERA, 45)
