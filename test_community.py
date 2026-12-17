"""Pruebas integradas para la imagen de producción. Sin alterar la partida activa."""

import csv
import io
from pathlib import Path
import tempfile
import unittest
from campo.live import World
from campo.history import History


class Services(unittest.TestCase):
    def test_week(self):
        with tempfile.TemporaryDirectory() as tmp:
            w = World(Path(tmp) / "world.json", regional=True, population=50)
            w.history = History(Path(tmp) / "history.sqlite")
            try:
                w.history.save(w.state, "inicio", w.state)
                w.request(dict(op="seats", value=6))
                w.request(dict(op="appointments", value=3))
                for person in w.state["life"]["people"].values():
                    person["due"] = 1
                w.state.update(day=1, minute=419)
                w.advance()
                self.assertEqual(w.state["life"]["attendance"]["present"], 6)
                self.assertGreater(w.state["life"]["schoolMissed"], 0)
                for _ in range(660):
                    w.advance()
                self.assertTrue(0 < w.state["life"]["consultations"] <= 3)
                self.assertGreater(w.state["life"]["minutes"]["sport"], 0)
                for table, n in (
                    ("personas", 50),
                    ("veredas", 2),
                    ("vida", 1),
                    ("hogares", 20),
                ):
                    rows = list(
                        csv.reader(io.StringIO("".join(w.history.export(table, 1, 1))))
                    )
                    self.assertEqual(len(rows), n + 1)
                for day, kinds in [(6, ("school",)), (7, ("faith", "secular", "free"))]:
                    w.state.update(day=day, minute=839)
                    for _ in range(181):
                        w.advance()
                    for kind in kinds:
                        self.assertGreater(w.state["life"]["minutes"][kind], 0)
                print(
                    "Minutos de participación",
                    w.state["life"]["minutes"],
                    "consultas",
                    w.state["life"]["consultations"],
                )
                self.assertIsNone(w.history.error)
            finally:
                w.close()

    def test_http(self):
        try:
            from deploy import application
        except ImportError:
            self.skipTest("Solo imagen Docker")
        with tempfile.TemporaryDirectory() as tmp:
            w = World(Path(tmp) / "world.json", regional=True, population=50)
            w.history = History(Path(tmp) / "history.sqlite")
            try:
                w.history.save(w.state, "inicio", w.state)
                client = application(w, None).test_client()
                first = client.get("/live")
                hdr = {"X-Matuya-Version": first.headers["X-Matuya-Version"]}
                self.assertEqual(client.get("/live", headers=hdr).status_code, 204)
                self.assertEqual(
                    client.post(
                        "/live",
                        headers={"X-Campo": "1"},
                        json={"op": "seats", "value": 6},
                    ).status_code,
                    200,
                )
                self.assertEqual(
                    client.get("/live", headers=hdr).json["life"]["seats"], 6
                )
                self.assertIn(b"edicion", client.get("/history/eventos.csv").data)
                self.assertEqual(client.get("/history/invalida.csv").status_code, 404)
                print(
                    "Estado",
                    len(first.data),
                    "gzip",
                    len(client.get("/live", headers={"Accept-Encoding": "gzip"}).data),
                )
            finally:
                w.close()


if __name__ == "__main__":
    unittest.main()
