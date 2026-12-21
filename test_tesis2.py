"""Radiación, preparación del terreno, choques de precios y adjudicación (WellProdSim)."""

from unittest import TestCase

from campo import choques, preparacion, adjudicacion
from campo.agro import Agronomy


def lab(**flags):
    return dict(seed=4, flags=flags, events=[], outbox=[], counts={}, people={})


def plot(**k):
    z = dict(crop="corn", cycle=120, age=40, water=80, fertility=70, protection=5, pest=False,
             biomass=0.0, loss=0, growth=33, version=1, x=0.0, y=0.0)
    z.update(k)
    return z


class Radiation(TestCase):
    def test_sunny_day_grows_more_than_cloudy(self):
        sun, cloud = plot(), plot()
        Agronomy().day(sun, dict(rain=3, et=4, rad=7.9, radiacion=True))
        Agronomy().day(cloud, dict(rain=3, et=4, rad=4.4, radiacion=True))
        self.assertAlmostEqual(sun["biomass"] / cloud["biomass"], 7.9 / 4.4, places=6)

    def test_initial_phase_grows_less_than_mid_season(self):
        young, mid = plot(age=5, growth=4), plot(age=60, growth=50)
        for z in (young, mid):
            Agronomy().day(z, dict(rain=3, et=4, rad=5.64, radiacion=True))
        self.assertLess(young["biomass"], mid["biomass"] / 2)


class Preparation(TestCase):
    def world(self):
        return dict(day=5, tick=1, minute=0, lab=lab(preparacion=True),
                    farmers=[dict(id=1, home=1, age=40, x=0.0, y=0.0, energy=90),
                             dict(id=2, home=1, age=35, x=0.0, y=0.0, energy=90)],
                    plots=[plot(age=0, growth=0, owner=1)])

    def test_new_crop_waits_for_56_hours_of_work(self):
        w = self.world()
        preparacion.mark(w)
        z = w["plots"][0]
        self.assertEqual(z["prep"], 3360)
        Agronomy().day(z, dict(rain=3, et=4))
        self.assertEqual((z["age"], z["stage"]), (0, "Preparando terreno"))

    def test_two_adults_halve_the_time(self):
        w = self.world()
        preparacion.mark(w)
        w["minute"] = 500
        preparacion.schedule(w, {a["id"]: a for a in w["farmers"]})
        self.assertTrue(all(a["assignment"] == "Preparando terreno" for a in w["farmers"]))
        for a in w["farmers"]:
            a.update(action="Preparando terreno")
        for _ in range(1680):
            preparacion.observe(w)
        self.assertNotIn("prep", w["plots"][0])
        preparacion.mark(w)
        self.assertNotIn("prep", w["plots"][0])  # misma versión: no se repite


class Shocks(TestCase):
    def test_shock_sizes_and_frequency_follow_the_thesis(self):
        w = dict(day=0, tick=1, minute=0, lab=lab(choques=True))
        hits = []
        for d in range(3000):
            w["day"] = d
            r = choques.day(w)
            if r:
                hits.append(r[1])
        self.assertTrue(10 <= len(hits) <= 55)
        self.assertTrue(all(5 <= p <= 160 and p % 5 == 0 for p in hits))
        s = w["choques"]
        self.assertTrue(all(v >= choques.FLOOR for v in [s["tools"], s["seeds"], *s["crop"].values()]))

    def test_factor_is_neutral_when_off(self):
        w = dict(lab=lab(choques=False), choques=dict(crop={"rice": 2.0}, tools=3.0, seeds=1.0))
        self.assertEqual(choques.factor(w, "crop", "rice"), 1.0)
        self.assertEqual(choques.factor(w, "tools"), 1.0)


class Adjudication(TestCase):
    def world(self):
        farmers = [dict(id=1, home=1, age=50, cash=1, titles=0), dict(id=2, home=2, age=40, cash=1, titles=1)]
        plots = [plot(owner=2), plot(owner=0, estado=True), plot(owner=0, frontier=True), plot(owner=0)]
        return dict(day=2, tick=1, minute=540, farmers=farmers, plots=plots, society=dict(events=[]),
                    homes=[dict(id=1, members=[1]), dict(id=2, members=[2])],
                    lab=lab(adjudicacion=True))

    def test_landless_family_asks_and_gets_a_free_plot_after_the_wait(self):
        w = self.world()
        adjudicacion.day(w)
        self.assertEqual(list(w["adjudicacion"]["pending"]), ["1"])
        w["day"] += adjudicacion.WAIT
        adjudicacion.day(w)
        self.assertEqual(w["plots"][1]["owner"], 1)
        self.assertEqual(w["plots"][2]["owner"], 0)  # el lote de selva no se adjudica
        self.assertEqual(w["plots"][3]["owner"], 0)  # la reserva comunal (10 %, al menos una) no se adjudica
        self.assertNotIn("estado", w["plots"][1])

    def test_untitled_land_above_the_reserve_is_assigned(self):
        w = self.world()
        w["plots"][1]["owner"] = 2
        w["plots"] += [plot(owner=0) for _ in range(6)]  # 10 parcelas: reserva de 1
        adjudicacion.day(w)
        w["day"] += adjudicacion.WAIT
        adjudicacion.day(w)
        self.assertEqual(sum(z["owner"] == 1 for z in w["plots"]), 1)
        self.assertEqual(len(adjudicacion.commons(w)), 6)

    def test_reserve_is_completed_once_from_multi_plot_owners(self):
        plots = [plot(owner=1), plot(owner=1, crop="empty"), plot(owner=1), plot(owner=2)] + [plot(owner=3) for _ in range(16)]
        w = dict(day=3, tick=1, minute=540, plots=plots, society=dict(events=[]),
                 farmers=[dict(id=i, home=i, age=40, cash=1, titles=0) for i in (1, 2, 3)],
                 homes=[], lab=lab(adjudicacion=True))
        adjudicacion.reserve(w)  # 20 parcelas: reserva de 2
        self.assertEqual(len(adjudicacion.commons(w)), 2)
        self.assertEqual(w["plots"][1]["owner"], 0)  # primero la que no tiene cultivo
        self.assertEqual(w["plots"][3]["owner"], 2)  # quien tiene una sola no la pierde
        self.assertEqual(len(w["adjudicacion"]["reserved"]), 2)
        w["plots"][1]["owner"] = 1
        adjudicacion.reserve(w)  # solo una vez
        self.assertEqual(len(w["adjudicacion"]["reserved"]), 2)

    def test_no_free_land_is_a_denial(self):
        w = self.world()
        w["plots"][1]["owner"] = 2
        adjudicacion.day(w)
        w["day"] += adjudicacion.WAIT
        adjudicacion.day(w)
        self.assertEqual(w["adjudicacion"]["denied"], 1)


class Road(TestCase):
    def world(self):
        return dict(day=1, tick=1, minute=0, weather=dict(rain=0), lab=lab(viaLluvia=True, closure=False))

    def test_heavy_rain_cuts_the_road_and_it_reopens(self):
        from campo import via
        w = self.world()
        for rain in (30, 30, 30):
            w["weather"]["rain"] = rain
            via.day(w)
            w["day"] += 1
        self.assertTrue(w["lab"]["flags"]["closure"])
        for _ in range(4):
            w["weather"]["rain"] = 0
            via.day(w)
            w["day"] += 1
        self.assertFalse(w["lab"]["flags"]["closure"])

    def test_manual_closure_is_not_lifted(self):
        from campo import via
        w = self.world()
        w["lab"]["flags"]["closure"] = True
        for _ in range(5):
            via.day(w)
        self.assertTrue(w["lab"]["flags"]["closure"])


class Flood(TestCase):
    def test_excess_water_damages_maize_not_rice(self):
        corn, rice = plot(water=95, biomass=1000.0), plot(crop="rice", water=95, biomass=1000.0)
        for z in (corn, rice):
            Agronomy().day(z, dict(rain=120, et=3, fao56=True, anegamiento=True))
        self.assertLess(corn["biomass"], 1000)
        self.assertGreater(rice["biomass"], 1000)


class InformalInterest(TestCase):
    def test_neighbor_loan_charges_ten_percent_monthly(self):
        from campo import livelihoods
        self.assertAlmostEqual(livelihoods.INFORMAL_WEEK * 4, 0.10)


class CommonsPreparation(TestCase):
    def test_community_crew_prepares_a_commons_plot(self):
        farmers = [dict(id=i, home=i, age=30, x=0.0, y=0.0, energy=90) for i in range(1, 6)]
        w = dict(day=5, tick=1, minute=0, lab=lab(preparacion=True), farmers=farmers,
                 society=dict(groups=[dict(members=[1, 2, 3, 4, 5])]),
                 plots=[plot(age=0, growth=0, owner=0, community=0)])
        preparacion.mark(w)
        w["minute"] = 500
        preparacion.schedule(w, {a["id"]: a for a in farmers})
        self.assertEqual(sum(a.get("assignment") == "Preparando terreno" for a in farmers), 3)


class PreparationAfterDailyTick(TestCase):
    def test_plot_at_age_one_still_asks_for_preparation(self):
        w = dict(day=5, minute=0, lab=lab(preparacion=True), farmers=[],
                 plots=[plot(age=1, growth=1, owner=1, version=7)])
        preparacion.mark(w)
        self.assertEqual(w["plots"][0]["prep"], 3360)
