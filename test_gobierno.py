"""Conformidad del gobierno elegido (filas AX6, AX7, AX8, AX10 y AX12 de traceability_matrix.yaml).

Oráculos de docs/03_especificacion_auxilio.md, sección 9 y sección 8.6.
"""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from campo import gobierno as g


def world():
    farmers = [
        dict(uid=f"C{i}", id=i, home=i, cash=20.0, age=40, community=i % 2, x=0, y=0)
        for i in range(1, 8)
    ]
    homes = [dict(id=i, members=[i], relatives=[], x=0, y=0, condition=90) for i in range(1, 8)]
    return dict(
        lab=dict(
            flags=dict(gobierno=True),
            seed=5,
            people={str(i): {"ill": 0} for i in range(1, 8)},
            socialBook=dict(people={f"C{i}": dict(links={}) for i in range(1, 8)}),
            outbox=[],
            events=[],
            counts={},
        ),
        farmers=farmers,
        homes=homes,
        plots=[],
        day=30,
        minute=840,
        tick=1,
        society=dict(state=dict(enabled=True, budget=100.0)),
        village=dict(assets={"Vía norte": dict(x=0, y=14.5, condition=70)}, tasks={}, due={}),
    )


class Items(TestCase):
    """AX7: la suma de partidas es el presupuesto y nadie gasta fuera de su partida."""

    def test_allocation_conserves_money(self):
        w = world()
        g.state(w)["mayor"] = "C1"
        g.apply_allocation(w, [1 / 7] * 7)
        self.assertAlmostEqual(sum(g.state(w)["items"].values()), 100.0, places=3)
        with self.assertRaises(RuntimeError):
            g.apply_allocation(w, [0.5] * 7)

    def test_spend_only_from_item(self):
        w = world()
        g.apply_allocation(w, [0, 0, 1, 0, 0, 0, 0])
        self.assertFalse(g.can(w, "obras", 1))
        self.assertTrue(g.can(w, "cuidado", 50))
        self.assertEqual(g.available(w, "salud", 100), 0)
        g.charge(w, "cuidado", 30)
        self.assertAlmostEqual(g.state(w)["items"]["cuidado"], 70)

    def test_off_changes_nothing(self):
        w = world()
        w["lab"]["flags"]["gobierno"] = False
        self.assertTrue(g.can(w, "obras", 10**6))
        self.assertEqual(g.available(w, "obras", 5), 5)


class Signals(TestCase):
    """AX6: el registro se arma solo con reportes; las peticiones requieren N hogares."""

    def case(self, w, reported, known, kind="Sin atención", y=14.5):
        r = dict(x=0, y=y, severity="moderado", reported=reported, known=known, medicSince=None)
        g.accident_closed(w, r, kind)

    def test_unreported_not_registered(self):
        w = world()
        self.case(w, False, ["C1", "C2"])
        self.assertEqual(g.state(w)["registry"]["roads"], {})
        self.assertEqual(len(g.state(w)["lived"]["C1"]), 1)

    def test_reported_registered_on_segment(self):
        w = world()
        self.case(w, True, ["C1"])
        self.assertEqual(g.state(w)["registry"]["roads"]["Vía norte"][0][1], "moderado")

    def test_petition_needs_five_households(self):
        w = world()
        self.case(w, False, ["C1", "C2", "C3", "C4"])
        self.assertFalse(g.state(w)["petitions"])
        self.case(w, False, ["C5"])
        self.assertFalse(g.state(w)["petitions"])  # firmar no aprueba: convoca asamblea
        topics = {c["topic"] for c in g.state(w)["assemblies"]}
        self.assertIn("vías:Vía norte", topics)
        self.assertIn("salud:puesto", topics)

    def assembly(self, attend, yes):
        w = world()
        g.state(w)["assemblies"] = [dict(topic="vías:Vía norte", item="vías", day=30, homes=["1"])]

        class Bridge:
            def exchange(self, data):
                out = []
                for i, t in enumerate(data["civic"]):
                    out.append(dict(t, run=i < attend, vote="sí" if i < yes else "no"))
                return out

        w["farmers"] = [dict(uid=f"C{i}", id=i, home=1, cash=1, age=30, x=0, y=0) for i in range(1, 20)]
        g.assemblies(w, Bridge())
        return g.state(w)

    def test_assembly_quorum_and_vote(self):
        self.assertEqual(self.assembly(11, 11)["decided"][0]["result"], "sin quórum")
        self.assertEqual(self.assembly(12, 5)["decided"][0]["result"], "rechazada")
        approved = self.assembly(12, 7)
        self.assertEqual(approved["decided"][0]["result"], "aprobada")
        self.assertEqual(approved["petitions"][0]["item"], "vías")

    def test_story_travels_by_ties_only(self):
        w = world()
        links = w["lab"]["socialBook"]["people"]
        links["C1"]["links"] = {"C6": dict(strength=0.5), "C7": dict(strength=0.1)}
        self.case(w, False, ["C1"])
        self.assertIn("C6", g.state(w)["heard"])
        self.assertNotIn("C7", g.state(w)["heard"])

    def test_road_priority_from_reports(self):
        w = world()
        self.case(w, True, ["C1"])
        g.apply_allocation(w, [0, 1, 0, 0, 0, 0, 0])
        self.assertEqual(w["village"]["tasks"]["Obras viales"]["name"], "Vía norte")


class Taxes(TestCase):
    """AX10: nadie paga más que su saldo; lo no pagado queda como deuda con mora."""

    def test_partial_payment_becomes_debt(self):
        w = world()
        task = dict(key="H1", uid="C1", due=30.0)
        g.apply_tax(w, task, dict(pay=50))
        self.assertEqual(w["farmers"][0]["cash"], 0)
        self.assertEqual(g.state(w)["debts"]["H1"], 10.0)
        g.arrears(w)
        self.assertEqual(g.state(w)["debts"]["H1"], 10.1)
        self.assertAlmostEqual(w["society"]["state"]["budget"], 120.0)


class Learning(TestCase):
    """AX7-AX8: la estimación converge al resultado observado y no se hereda directamente."""

    def test_learning_and_succession(self):
        w = world()
        g.handover(w, "C1", {"C1": 3})
        mind = g.mayor_mind(w)
        mind["estimates"]["vías"] = 0.9
        g.handover(w, "C2", {"C2": 4})  # sin vínculo con C1
        self.assertEqual(g.mayor_mind(w)["estimates"]["vías"], 0.5)
        g.apply_allocation(w, [1 / 7] * 7)
        for _ in range(40):
            g.learn(w)
        self.assertAlmostEqual(g.mayor_mind(w)["estimates"]["vías"], 0.5, places=3)


class Agents(TestCase):
    """AX8 con agentes BESA reales: candidaturas, votos, reparto y predial."""

    def test_election_allocation_and_tax(self):
        from campo.live import World
        from campo import transito

        with TemporaryDirectory() as tmp:
            obj = World(Path(tmp) / "w.json", population=50, regional=True,
                        expand=True, realism=True)
            try:
                obj.state["lab"]["flags"].update(gobierno=True, auxilio=True)
                while obj.state["minute"] != 841:
                    obj.advance(checkpoint=False)
                w = obj.state
                s = g.state(w)
                if s["mayor"] is None:
                    self.assertTrue(any("Sin candidaturas" in e["text"] for e in w["lab"]["events"]))
                    return
                mayor = next(a for a in w["farmers"] if a["uid"] == s["mayor"])
                self.assertGreaterEqual(mayor["age"], g.MIN_AGE)
                self.assertEqual(len(s["agenda"]), 2)
                self.assertAlmostEqual(
                    sum(s["items"].values()), w["society"]["state"]["budget"], delta=0.05
                )
                self.assertGreater(s["collected"]["predial"], 0)
                for a in w["farmers"]:
                    self.assertGreaterEqual(a["cash"], -1e-6)
            finally:
                obj.close()


class Electorate(TestCase):
    """AX12 · R1 (docs/04_realismo_pendiente.md): votan todos los adultos, con costo de movilidad."""

    def elders(self):
        w = world()
        w["homes"][0]["relatives"] = [
            dict(uid="R1", role="Abuela", age=80),
            dict(uid="R2", role="Hijo", age=10),
        ]
        w["homes"][0].update(x=40, y=0)
        w["plots"] = [dict(owner=None, fertility=10)]
        return w

    def test_census_is_every_present_adult(self):
        w = self.elders()
        uids = [a["uid"] for a in g.voters(w)]
        self.assertIn("R1", uids)
        self.assertNotIn("R2", uids)
        self.assertEqual(len(uids), len(w["farmers"]) + 1)

    def test_elder_pays_mobility_only_with_reduced_mobility(self):
        w = self.elders()
        tasks = {t["uid"]: t for t in g.vote_tasks(w, [dict(uid="C2", agenda=[0, 1])])}
        self.assertGreater(tasks["R1"]["due"], 0)
        self.assertEqual(tasks["C1"]["due"], 0.0)
        far = tasks["R1"]["due"]
        w["lab"]["socialBook"]["mobility"] = dict(fleet={"C1": dict(kind="Moto")})
        tasks = {t["uid"]: t for t in g.vote_tasks(w, [dict(uid="C2", agenda=[0, 1])])}
        self.assertAlmostEqual(tasks["R1"]["due"], far * g.VEHICLE_RELIEF, places=2)

    def test_ballot_cost_grows_with_distance(self):
        w = self.elders()
        costs = []
        for x in (0, 5, 15, 30):
            costs.append(g.ballot_cost(w, dict(uid="R1", age=80, home=1, x=x, y=0)))
        self.assertEqual(costs, sorted(costs))
        self.assertEqual(costs[0], 0.0)
        self.assertEqual(costs[-1], 1.0)
        self.assertEqual(g.ballot_cost(w, dict(uid="C1", age=40, home=1, x=30, y=0)), 0.0)

    def test_resident_does_not_own_unowned_plots(self):
        w = self.elders()
        elder = next(a for a in g.voters(w) if a["uid"] == "R1")
        self.assertEqual(g.salience(w, elder)[g.ITEMS.index("suelo")], 0.0)

    def test_elders_vote_in_besa(self):
        from unittest.mock import patch
        from campo.live import World

        seen = []
        original = g.exchange

        def spy(bridge, tasks, w=None):
            out = original(bridge, tasks, w)
            if tasks and tasks[0]["kind"] == "vote":
                seen.append((len(tasks), len(g.voters(w)), out))
            return out

        with TemporaryDirectory() as tmp, patch.object(g, "exchange", spy):
            obj = World(Path(tmp) / "w.json", population=50, regional=True,
                        expand=True, realism=True)
            try:
                obj.state["lab"]["flags"].update(gobierno=True)
                while obj.state["minute"] != 841:
                    obj.advance(checkpoint=False)
            finally:
                obj.close()
        if not seen:
            self.skipTest("Sin candidaturas en esta semilla")
        n, census, results = seen[0]
        self.assertEqual(n, census)
        elders = [r for r in results if r["uid"].startswith("R")]
        self.assertTrue(elders)
        self.assertTrue(any(r.get("vote") for r in elders), "Ninguna persona mayor votó")


class Civism(TestCase):
    """AX13 · CR-13: civismo propio desde rasgos y experiencia en asambleas."""

    def test_civic_varies_with_traits(self):
        w = world()
        w["lab"]["people"]["1"].update(duty=0.9, attachment=0.9, solidarity=0.9, tradition=0.9, social=0.9)
        w["lab"]["people"]["2"].update(duty=0.1, attachment=0.1, solidarity=0.1, tradition=0.1, social=0.1)
        hi = g.civic(w, w["farmers"][0])
        lo = g.civic(w, w["farmers"][1])
        self.assertAlmostEqual(hi, 0.9, places=3)
        self.assertAlmostEqual(lo, 0.1, places=3)

    def test_resident_traits_are_stable_and_seeded(self):
        w = world()
        elder = dict(uid="R9", age=80, home=1, x=0, y=0)
        self.assertEqual(g.civic(w, elder), g.civic(w, elder))
        self.assertGreaterEqual(g.civic(w, elder), 0.0)
        self.assertLessEqual(g.civic(w, elder), 1.0)

    def test_assembly_experience_moves_civic_within_cap(self):
        w = world()
        a = w["farmers"][0]
        before = g.civic(w, a)
        for _ in range(20):
            g.civic_experience(w, [a["uid"]], g.CIVIC_APPROVED)
        self.assertAlmostEqual(g.civic(w, a), min(1.0, before + g.CIVIC_EXPERIENCE_CAP), places=3)
        g.civic_experience(w, [a["uid"]], g.CIVIC_FAILED)
        self.assertLess(g.civic(w, a), min(1.0, before + g.CIVIC_EXPERIENCE_CAP))

    def test_assembly_records_experience_of_attendees_only(self):
        w = world()
        g.state(w)["assemblies"] = [dict(topic="vías:Vía norte", item="vías", day=30, homes=["1"])]

        class Bridge:
            def exchange(self, data):
                return [dict(t, run=t["uid"] in ("C1", "C2"), vote="sí") for t in data["civic"]]

        g.assemblies(w, Bridge())
        exp = g.state(w)["civicExperience"]
        self.assertEqual(set(exp), {"C1", "C2"})
        self.assertEqual(exp["C1"], g.CIVIC_FAILED)  # dos asistentes: sin quórum


class Transfers(TestCase):
    """AX14 · R2: transferencias de la Nación con destinación específica."""

    def funded(self):
        w = world()
        w["lab"]["flags"]["transferencias"] = True
        g.state(w)["transferYear"] = 365.0  # 28 UM por ciclo
        return w

    def test_share_of_total_revenue(self):
        w = self.funded()
        w["land"] = dict(price=100, fencePrice=0)
        w["plots"] = [dict(owner=i) for i in range(1, 8)]
        g.state(w)["icaDue"] = 10.0
        g.assess_year(w, [])
        s = g.state(w)
        base = s["ownBase"]
        self.assertAlmostEqual(base, 7 * 100 * g.PREDIAL + 10.0, places=2)
        self.assertAlmostEqual(s["transferYear"] / (s["transferYear"] + base), g.TRANSFER_SHARE, places=3)

    def test_earmarked_money_survives_mayor_shares(self):
        w = self.funded()
        w["society"]["state"]["budget"] = 0.0
        g.giro(w)
        self.assertAlmostEqual(w["society"]["state"]["budget"], 28.0, places=2)
        # El alcalde pone todo en nómina: salud y agua conservan su destino; inversión no va a nómina.
        shares = [0, 0, 0, 0, 0, 0, 1]
        g.apply_allocation(w, shares)
        s = g.state(w)
        total = sum(g.COMPONENTS.values())
        self.assertAlmostEqual(s["items"]["salud"] + s["items"]["obras"] + s["items"]["vías"] + s["items"]["cuidado"]
                               + s["items"]["alimentación"] + s["items"]["suelo"],
                               28 * (g.COMPONENTS["salud"] + g.COMPONENTS["agua"]
                                     + g.COMPONENTS["general"] * (1 - g.FREE_GENERAL)) / total, places=2)
        self.assertGreaterEqual(s["items"]["salud"], 28 * g.COMPONENTS["salud"] / total - 1e-3)
        self.assertAlmostEqual(s["items"]["nómina"], 28 * g.COMPONENTS["general"] * g.FREE_GENERAL / total, places=2)
        self.assertAlmostEqual(sum(s["items"].values()), 28.0, places=2)

    def test_unspent_earmark_keeps_destination(self):
        w = self.funded()
        w["society"]["state"]["budget"] = 0.0
        g.giro(w)
        g.apply_allocation(w, [0, 0, 0, 0, 0, 0, 1])
        salud = g.state(w)["earmarked"]["salud"]
        g.charge(w, "salud", 1.0)
        w["society"]["state"]["budget"] -= 1.0
        g.apply_allocation(w, [0, 0, 0, 0, 0, 0, 1])
        self.assertAlmostEqual(g.state(w)["earmarked"]["salud"], salud - 1.0, places=3)
        self.assertAlmostEqual(g.state(w)["items"]["salud"], salud - 1.0, places=3)

    def test_flag_turned_on_mid_year_still_pays(self):
        w = world()
        w["lab"]["flags"]["transferencias"] = True
        w["land"] = dict(price=100, fencePrice=0)
        w["plots"] = [dict(owner=1)]
        w["society"]["state"]["budget"] = 0.0
        g.giro(w)
        self.assertGreater(g.state(w)["transferYear"], 0)
        self.assertGreater(w["society"]["state"]["budget"], 0)

    def test_off_changes_nothing(self):
        w = world()
        w["society"]["state"]["budget"] = 70.0
        g.apply_allocation(w, [0, 0, 0, 0, 0, 0, 1])
        self.assertEqual(g.state(w)["items"]["nómina"], 70.0)
        self.assertNotIn("earmarked", g.state(w))

    def test_besa_town_receives_transfers(self):
        from campo.live import World

        with TemporaryDirectory() as tmp:
            obj = World(Path(tmp) / "w.json", population=50, regional=True,
                        expand=True, realism=True)
            try:
                obj.state["lab"]["flags"].update(gobierno=True, transferencias=True)
                while obj.state["minute"] != 841:
                    obj.advance(checkpoint=False)
                w = obj.state
                s = g.state(w)
                if s["mayor"] is None:
                    self.skipTest("Sin candidaturas en esta semilla")
                self.assertGreater(s["collected"].get("sgp", 0), 0)
                for k, v in s["earmarked"].items():
                    self.assertGreaterEqual(s["items"][k] + 1e-6, v)
                self.assertAlmostEqual(sum(s["items"].values()), w["society"]["state"]["budget"], delta=0.05)
            finally:
                obj.close()
