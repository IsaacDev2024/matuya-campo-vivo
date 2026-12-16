import json, unittest
from campo.sim import ROOT, scenario, play


class CampoTest(unittest.TestCase):
    def test_pairs(self):
        data = json.loads((ROOT / "web/campo.json").read_text())
        zones = data["zones"]
        self.assertEqual(len(data["runs"]), 100)
        for seed, pair in enumerate(data["runs"]):
            hidden, alerts = scenario(seed, zones)
            for share, r in enumerate(pair):
                self.assertEqual(r["alerts"], alerts)
                self.assertEqual(len(r["path"]), 10)
                visited = set()
                for event in r["path"]:
                    j = event["zone"]
                    if share:
                        self.assertNotIn(j, visited)
                    visited.add(j)
                    self.assertEqual(event["hit"], j in hidden)
                    self.assertEqual(event["found"], len(visited & hidden))
                    self.assertEqual(event["coverage"], len(visited))

    def test_replace_policy(self):
        zones = json.loads((ROOT / "web/campo.json").read_text())["zones"]

        def decide(id, turn, score, reported):
            return 2 * turn + id

        self.assertEqual(play(zones, 5, True, decide)["coverage"], 10)
