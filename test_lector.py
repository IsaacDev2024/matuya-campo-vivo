"""Lector del historial para un LLM: solo lectura, herramientas y servidor MCP."""

import io
import json
import sqlite3
import zlib
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from campo.history import History
from campo import lector


class Reader(TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.path = str(Path(self.tmp.name) / "history.sqlite")
        h = History(self.path)
        db = h.db
        for d in (9, 10):
            db.execute("INSERT INTO horas(sesion,utc_s,paso,dia,minuto,agentes,hogares) VALUES('s',0,?,?,1380,3,2)", (d * 1440, d))
            for m, cash in ((600, 10.0), (1380, 12.5)):
                db.execute("INSERT INTO personas(sesion,utc_s,paso,dia,minuto,agente,hogar,edad,saldo_um,energia) "
                           "VALUES('s',0,0,?,?,7,3,40,?,80)", (d, m, cash))
            db.execute("INSERT INTO canastas(sesion,utc_s,paso,dia,minuto,hogar,necesidad_kg,sin_dinero_kg) VALUES('s',0,0,?,1380,3,4,1.5)", (d,))
        db.execute("INSERT INTO decisiones VALUES('s',0,14940,10,540,'tierra',7,3,5,'La autoridad adjudica P5 a C7',0)")
        db.execute("INSERT INTO decisiones VALUES('s',0,14941,10,541,'decisión',7,3,5,'Caminando · Alerta de plaga',0)")
        db.execute("INSERT INTO hitos VALUES('C7',14940,10,540,'tierra','Recibió P5',3)")
        db.execute("INSERT INTO jornadas VALUES(7,10,?)", (json.dumps(dict(actions={"Sembrando": 300, "Durmiendo": 480}, peers={"8": 40}, cash=12.5)),))
        states = [dict(minute=500, tick=14900, action="Durmiendo", reason="Descanso"),
                  dict(minute=540, tick=14940, action="Sembrando", reason="Cultivo", rule="Parcela propia",
                       winner=dict(total=0.8, propiedad=0.5), alternate=dict(total=0.4), profile=dict(risk=0.3)),
                  dict(minute=700, tick=15100, action="Comiendo", reason="Hambre")]
        db.execute("INSERT INTO traza_besa VALUES(10,7,3,500,'s',?)", (zlib.compress(json.dumps(states).encode()),))
        db.commit()
        h.db.close()
        self.r = lector.Reader(self.path)

    def tearDown(self):
        self.r.db.close()
        self.tmp.cleanup()

    def test_writes_are_impossible(self):
        for bad in ("DELETE FROM horas", "UPDATE horas SET dia=1", "DROP TABLE horas", "ATTACH 'x' AS y"):
            with self.assertRaises(ValueError):
                self.r.sql(bad)
        with self.assertRaises(Exception):
            self.r.db.execute("DELETE FROM horas")
        self.assertEqual(sqlite3.connect(self.path).execute("SELECT count(*) FROM horas").fetchone()[0], 2)

    def test_tables_are_described(self):
        t = {x["tabla"]: x for x in self.r.tables()}
        self.assertIn("QUÉ pasó", t["decisiones"]["descripcion"])
        self.assertEqual(t["personas"]["columnas"]["saldo_um"], "saldo (UM)")
        self.assertIn("minuto del día", t["personas"]["columnas"]["minuto"])
        self.assertIn("## decisiones", self.r.diccionario())

    def test_person_uses_the_closing_row_of_each_day(self):
        p = self.r.persona("c7")
        self.assertEqual((p["desde"], p["hasta"]), (4, 10))
        self.assertEqual([r["saldo_um"] for r in p["estado_diario"]], [12.5, 12.5])
        self.assertEqual(p["jornadas"][0]["acciones_min"]["Sembrando"], 300)
        self.assertEqual(p["jornadas"][0]["con_quien"], {"C8": 40})
        self.assertEqual([e["tipo"] for e in p["eventos"]], ["tierra"])
        self.assertEqual(p["hitos"][0]["detalle"], "Recibió P5")

    def test_why_returns_the_state_at_that_minute(self):
        w = self.r.por_que("C7", 10, 600)
        self.assertEqual(w["estados"][-1]["action"], "Sembrando")
        self.assertEqual(w["estados"][-1]["winner"]["propiedad"], 0.5)
        self.assertEqual(w["perfil"], dict(risk=0.3))
        self.assertTrue(all(s["minute"] <= 600 for s in w["estados"]))
        self.assertIn("error", self.r.por_que("C7", 3, 600))

    def test_why_reads_archived_days(self):
        from campo import archivo
        self.r.db.close()
        db = sqlite3.connect(self.path)
        archivo.setup(db)
        self.assertTrue(archivo.move(db, 10))
        db.close()
        self.r = lector.Reader(self.path)
        self.assertEqual(self.r.query("SELECT count(*) AS n FROM traza_besa")[0][0]["n"], 0)
        self.assertEqual(self.r.por_que("C7", 10, 600)["estados"][-1]["action"], "Sembrando")

    def test_day_search_and_household(self):
        d = self.r.dia(10)
        self.assertEqual(d["comida"]["sin_dinero_kg"], 1.5)
        self.assertEqual([e["tipo"] for e in d["eventos_notables"]], ["tierra"])
        self.assertEqual(len(self.r.buscar("adjudica")["filas"]), 1)
        self.assertEqual(self.r.hogar("H3")["comida"][0]["necesidad_kg"], 4)

    def test_long_query_is_cancelled(self):
        lector.TIMEOUT_S, old = 0.2, lector.TIMEOUT_S
        try:
            with self.assertRaises(ValueError):
                self.r.sql("WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM n) SELECT count(*) FROM n")
        finally:
            lector.TIMEOUT_S = old

    def test_mcp_session(self):
        msgs = [dict(jsonrpc="2.0", id=1, method="initialize", params=dict(protocolVersion="2025-06-18")),
                dict(jsonrpc="2.0", method="notifications/initialized"),
                dict(jsonrpc="2.0", id=2, method="tools/list"),
                dict(jsonrpc="2.0", id=3, method="tools/call", params=dict(name="dia", arguments=dict(dia=10))),
                dict(jsonrpc="2.0", id=4, method="tools/call", params=dict(name="sql", arguments=dict(consulta="DELETE FROM horas")))]
        out = io.StringIO()
        lector.serve(self.r, io.StringIO("\n".join(json.dumps(m) for m in msgs) + "\n"), out)
        replies = [json.loads(l) for l in out.getvalue().splitlines()]
        self.assertEqual([r["id"] for r in replies], [1, 2, 3, 4])
        self.assertEqual(replies[0]["result"]["protocolVersion"], "2025-06-18")
        self.assertIn("por_que", [t["name"] for t in replies[1]["result"]["tools"]])
        self.assertEqual(json.loads(replies[2]["result"]["content"][0]["text"])["dia"], 10)
        self.assertTrue(replies[3]["result"]["isError"])
