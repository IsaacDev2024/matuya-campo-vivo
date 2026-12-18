"""La respuesta breve es exclusiva del visor. Comprobar el contrato de /live."""

import gzip
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from campo.live import World
from deploy import application, live_lab

VIEW = {"X-Matuya-Visor": "campo-v1"}
VERSION = "X-Matuya-Version"


class Viewer(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        w = self.world = World(Path(tmp.name) / "partida.json", population=50,
                               regional=True, expand=True, realism=True, seed=678)
        self.addCleanup(w.close)
        w.state["speed"] = 24
        for _ in range(10):
            w.advance(checkpoint=False)
        self.client = application(w, None).test_client()

    def test_preserves_state_and_full_readers(self):
        before = deepcopy(self.world.state)
        slim = self.client.get("/live", headers=VIEW)
        normal = self.client.get("/live")
        self.assertEqual(before, self.world.state)
        self.assertLess(len(slim.data), len(normal.data))
        self.assertEqual(self.client.get("/live", headers={"X-Matuya-Visor": "otro"}).data,
                         normal.data)
        brief, full = slim.json, normal.json
        self.assertEqual(len(brief["steps"]), 10)
        self.assertEqual(brief["steps"][-8:], full["steps"])
        brief["steps"] = brief["steps"][-8:]
        for k in ("trust", "favors"):
            self.assertNotIn(k, brief["lab"])
            self.assertIn(k, full["lab"])
            full["lab"].pop(k)
        for person in full["lab"]["people"].values():
            for k in list(person):
                if k not in ("travel", "hours", "contacts", "ill"):
                    del person[k]
        self.assertEqual(brief, full)
        self.assertNotIn("socialBook", full["lab"])
        self.assertNotIn("steps", before)

    def test_versions_and_cache_are_independent(self):
        with patch("deploy.live_lab", wraps=live_lab) as extract:
            full = self.client.get("/live")
            normal = {VERSION: full.headers[VERSION]}
            brief = self.client.get("/live", headers={**VIEW, **normal})
            short = {VERSION: brief.headers[VERSION]}
            self.assertNotEqual(normal, short)
            self.assertEqual(self.client.get("/live", headers=normal).status_code, 204)
            self.assertEqual(self.client.get("/live", headers={**VIEW, **short}).status_code, 204)
            self.assertEqual(self.client.get("/live", headers=short).data, full.data)
            gz = self.client.get("/live", headers={**VIEW, "Accept-Encoding": "gzip"})
            self.assertIn("X-Matuya-Visor", gz.vary)
            self.assertEqual(gzip.decompress(gz.data), brief.data)
            self.assertEqual(extract.call_count, 2)
            self.world.advance(checkpoint=False)
            for old in (normal, {**VIEW, **short}):
                r = self.client.get("/live", headers=old)
                self.assertEqual(r.json["tick"], brief.json["tick"] + 1)
                self.assertNotEqual(r.headers[VERSION], old[VERSION])
            self.assertEqual(extract.call_count, 4)

    def test_commands_still_require_their_own_header(self):
        change = dict(op="pause", value=True)
        self.assertEqual(self.client.post("/live", headers=VIEW, json=change).status_code, 403)
        result = self.client.post("/live", headers={**VIEW, "X-Campo": "1"}, json=change)
        self.assertTrue(result.json["paused"])
        self.assertNotIn("trust", result.json["lab"])
        general = self.client.get("/live").json
        self.assertTrue(general["paused"])
        self.assertIn("trust", general["lab"])
