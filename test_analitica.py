"""Copia analítica en Parquet y consultas con DuckDB. Necesita pyarrow y duckdb."""

import io
import json
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path

import importlib.util

READY = all(importlib.util.find_spec(m) for m in ("duckdb", "pyarrow"))
if READY:
    import pyarrow.parquet as pq


def poblar(path, dias, por_dia=3, decimal_desde=None):
    from campo.history import History

    h = History(path)
    db = h.db
    for d in range(1, dias + 1):
        for i in range(por_dia):
            cantidad = 1.5 if decimal_desde and d >= decimal_desde else 2
            db.execute(
                "INSERT INTO decisiones VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                ("s", 0, d * 1440 + i, d, i, "Siembra", 7, 3, None, "detalle", cantidad),
            )
        db.execute(
            "INSERT INTO horas(sesion,utc_s,paso,dia,minuto,agentes) VALUES(?,?,?,?,?,?)",
            ("s", 0, d * 1440, d, 0, 450),
        )
        db.execute("INSERT INTO hitos VALUES(?,?,?,?,?,?,?)", ("C1", d * 1440, d, 0, "nace", "x", 1))
    db.commit()
    return h


@unittest.skipUnless(READY, "requiere duckdb y pyarrow")
class Export(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.path = self.dir / "history.sqlite"
        self.out = self.dir / "analitica"

    def test_closed_days_only_and_tramos(self):
        from campo import analitica

        poblar(self.path, 65)  # día 65 en curso: copia hasta el 63
        analitica.exportar(self.path, self.out, limite=1000, log=lambda m: None)
        names = sorted(p.name for p in (self.out / "decisiones").glob("*.parquet"))
        self.assertEqual(names, ["d61.parquet", "d62.parquet", "d63.parquet", "t1.parquet", "t31.parquet"])
        con = analitica.conectar(self.out)
        self.assertEqual(con.execute("SELECT count(*), max(dia) FROM decisiones").fetchone(), (63 * 3, 63))
        self.assertEqual(analitica.cobertura(self.out)["decisiones"], 63)

    def test_tramo_replaces_day_files(self):
        from campo import analitica

        h = poblar(self.path, 35)
        analitica.exportar(self.path, self.out, limite=1000, log=lambda m: None)
        self.assertIn("d31.parquet", {p.name for p in (self.out / "decisiones").iterdir()})
        for d in range(36, 63):
            h.db.execute("INSERT INTO horas(sesion,utc_s,paso,dia,minuto) VALUES('s',0,?,?,0)", (d * 1440, d))
            h.db.execute("INSERT INTO decisiones VALUES('s',0,?,?,0,'Riego',7,3,NULL,'x',1)", (d * 1440, d))
        h.db.commit()
        analitica.exportar(self.path, self.out, limite=1000, log=lambda m: None)
        names = {p.name for p in (self.out / "decisiones").iterdir() if p.suffix == ".parquet"}
        self.assertIn("t31.parquet", names)
        self.assertFalse({n for n in names if n.startswith("d") and 31 <= int(n[1:-8]) <= 60})
        con = analitica.conectar(self.out)
        self.assertEqual(con.execute("SELECT count(*) FROM decisiones WHERE dia=31").fetchone()[0], 3)

    def test_view_skips_day_files_covered_by_a_tramo(self):
        # Un corte entre escribir el tramo y borrar los días no duplica filas.
        from campo import analitica

        poblar(self.path, 35)
        analitica.exportar(self.path, self.out, limite=1000, log=lambda m: None)
        folder = self.out / "decisiones"
        tipos = json.loads((folder / "esquema.json").read_text())
        with sqlite3.connect(self.path) as db:
            analitica.escribir(db, folder, "decisiones", tipos, 1, 30, "t1.parquet")
            analitica.escribir(db, folder, "decisiones", tipos, 5, 5, "d5.parquet")
        con = analitica.conectar(self.out)
        self.assertEqual(con.execute("SELECT count(*) FROM decisiones WHERE dia=5").fetchone()[0], 3)

    def test_integer_column_widens_to_decimal(self):
        from campo import analitica

        h = poblar(self.path, 33)
        analitica.exportar(self.path, self.out, limite=1000, log=lambda m: None)
        h.db.execute("INSERT INTO decisiones VALUES('s',0,1,32,0,'Venta',7,3,NULL,'x',2.5)")
        h.db.execute("INSERT INTO horas(sesion,utc_s,paso,dia,minuto) VALUES('s',0,1,34,0)")
        h.db.commit()
        analitica.exportar(self.path, self.out, limite=1000, log=lambda m: None)
        con = analitica.conectar(self.out)
        self.assertAlmostEqual(con.execute("SELECT sum(cantidad) FROM decisiones").fetchone()[0], 32 * 3 * 2 + 2.5)

    def test_unindexed_table_uses_rowid_ranges(self):
        # hitos no tiene índice por día: el intervalo se ubica por rowid y da las mismas filas.
        from campo import analitica

        h = poblar(self.path, 70)
        self.assertFalse(analitica.indexada(h.db, "hitos"))
        self.assertTrue(analitica.indexada(h.db, "decisiones"))
        for desde, hasta in ((1, 1), (5, 34), (69, 70), (71, 80)):
            esperado = h.db.execute("SELECT persona,dia FROM hitos WHERE dia BETWEEN ? AND ? ORDER BY rowid", (desde, hasta)).fetchall()
            self.assertEqual(analitica.filas(h.db, "hitos", ["persona", "dia"], desde, hasta), esperado)
        self.assertEqual(analitica.primer_dia(h.db, "hitos"), 1)

    def test_history_is_not_modified(self):
        from campo import analitica

        poblar(self.path, 40)
        before = self.path.read_bytes()
        analitica.exportar(self.path, self.out, limite=1000, log=lambda m: None)
        self.assertEqual(self.path.read_bytes(), before)

    def test_limit_spreads_work(self):
        from campo import analitica

        poblar(self.path, 95)
        self.assertEqual(analitica.exportar(self.path, self.out, limite=4, log=lambda m: None), 4)
        while analitica.exportar(self.path, self.out, limite=4, log=lambda m: None):
            pass
        con = analitica.conectar(self.out)
        self.assertEqual(con.execute("SELECT count(*) FROM decisiones").fetchone()[0], 93 * 3)


@unittest.skipUnless(READY, "requiere duckdb y pyarrow")
class Download(unittest.TestCase):
    def setUp(self):
        from campo import analitica
        from deploy import application

        self.dir = Path(tempfile.mkdtemp())
        h = poblar(self.dir / "history.sqlite", 40)
        analitica.exportar(h.path, analitica.carpeta(h.path), limite=1000, log=lambda m: None)

        class W:
            lock = threading.RLock()
            state = dict(tick=1, day=40, minute=1, farmers=[], paused=False)
            history = h

        self.client = application(W(), threading.Thread()).test_client()

    def test_parquet_whole_history(self):
        r = self.client.get("/history/decisiones.parquet")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers["X-Hasta-Dia"], "38")
        t = pq.read_table(io.BytesIO(r.get_data()))
        self.assertEqual(t.num_rows, 38 * 3)

    def test_parquet_range_and_unknown(self):
        t = pq.read_table(io.BytesIO(self.client.get("/history/decisiones.parquet?desde=10&hasta=12").get_data()))
        self.assertEqual(sorted(set(t.column("dia").to_pylist())), [10, 11, 12])
        self.assertEqual(self.client.get("/history/escenas.parquet").status_code, 404)
        self.assertEqual(self.client.get("/history/decisiones.parquet?desde=9&hasta=2").status_code, 400)


if __name__ == "__main__":
    unittest.main()
