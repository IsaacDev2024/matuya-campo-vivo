from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from campo.live import World, initial
from campo.society import Society


class Institutions(TestCase):
    def setUp(self):
        self.w = initial()
        self.model = Society()
        self.w.update(day=1, minute=1020)
        self.model.setup(self.w)
        self.s = self.w["society"]

    def test_market_and_budget(self):
        left, right = self.s["groups"]
        gov = self.s["state"]
        market = self.s["market"]
        gov.update(budget=3)
        self.model.work(
            self.w, dict(id=1, community=0, effect="harvest"), self.w["plots"][0], 500
        )
        for day in range(1, 21):
            self.w["day"] = day
            self.model.close_market(self.w)
            snap = deepcopy(self.s)
            self.model.close_market(self.w)
            self.assertEqual(snap, self.s)
            self.assertGreaterEqual(gov["budget"], 0)
            self.assertAlmostEqual(gov["budget"] + gov["spent"], 3 + gov["tax"])
            self.assertAlmostEqual(
                left["cash"] + right["cash"] + gov["tax"], market["paid"] + gov["spent"]
            )
            self.assertAlmostEqual(
                sum(sum(g["stock"].values()) + g["eaten"] for g in (left, right))
                + sum(gov["stock"].values())
                + market["sold"],
                561,
            )
        self.assertGreater(gov["aid"], 0)
        self.assertGreater(self.s["shared"], 0)

    def test_policies_and_trust(self):
        self.model.configure(self.w, dict(op="public", value=False))
        self.model.configure(self.w, dict(op="mutual", value=False))
        for day in range(1, 6):
            self.w["day"] = day
            self.model.close_market(self.w)
        self.assertEqual(self.s["state"]["spent"], 0)
        self.assertEqual(self.s["state"]["tax"], 0)
        self.assertEqual(self.s["shared"], 0)
        self.assertGreater(self.s["groups"][1]["shortfall"], 0)
        link = self.s["links"][0]
        self.assertLess(link["trust"], 0.5)
        old = link["trust"]
        self.model.configure(self.w, dict(op="mutual", value=True))
        self.model.support(self.w, [1], [2])
        self.model.support(self.w, [2], [1])
        self.assertAlmostEqual(link["trust"], old + 0.09)
        self.assertEqual((link["ab"], link["ba"]), (1, 1))

    def test_demand_changes_price_and_volume(self):
        self.s["groups"][0]["stock"]["corn"] = 210
        other = deepcopy(self.w)
        for w, factor in ((self.w, 0.5), (other, 2)):
            self.model.configure(w, dict(op="demand", value=factor))
            self.model.close_market(w)
        for key in ["paid", "sold"]:
            self.assertLess(self.s["market"][key], other["society"]["market"][key])
        self.assertLess(
            self.s["market"]["prices"]["corn"],
            other["society"]["market"]["prices"]["corn"],
        )

    def test_besa_membership_and_restore(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "w.json"
            w = World(path)
            try:
                w.edit(dict(op="mutual", value=False))
                w.advance()
                self.assertEqual(w.state["farmers"][1]["focus"], 8)
                w.edit(dict(op="join", id=2, value=0))
                w.advance()
                self.assertEqual(w.state["farmers"][1]["community"], 0)
                w.edit(dict(op="add", plot=10))
                w.advance()
                self.assertEqual(len(w.state["society"]["links"]), 3)
                w.edit(dict(op="remove", id=1))
                self.assertEqual(len(w.state["society"]["links"]), 1)
            finally:
                w.close()
            recovered = World(path)
            try:
                self.assertEqual(recovered.state, w.state)
            finally:
                recovered.close()
