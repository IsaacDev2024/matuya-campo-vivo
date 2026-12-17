import gzip, json, sqlite3, zlib
from unittest import TestCase
from unittest.mock import patch
from campo import archivo, biografia
from campo.live import Bridge
from campo.history import History
from tempfile import TemporaryDirectory
from pathlib import Path


class Cold(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.h = History(Path(tmp.name) / "db")
        self.db = self.h.db
        self.addCleanup(self.db.close)
        with self.db as d:
            d.execute(
                "INSERT INTO escenas VALUES(1,1,100,?)", (gzip.compress(b'{"day":1}'),)
            )
            for i in [1, 2]:
                d.execute(
                    "INSERT INTO dialogos VALUES(?,?,1,'C1','C2',?)",
                    (str(i), i, json.dumps(dict(tick=i))),
                )
                d.execute(
                    "INSERT INTO traza_besa VALUES(1,?,?,100,'r',?)",
                    (i, i, zlib.compress(b"[]")),
                )

    def test_roundtrip(self):
        h = self.h.archive
        self.assertTrue(archivo.move(self.db, 1))
        self.assertFalse(archivo.move(self.db, 1))
        self.assertEqual(h.index(), [(1, 1, 100)])
        self.assertEqual(gzip.decompress(h.lookup(1)), b'{"day":1}')
        self.assertEqual(h.dialogues("C2", 1), [dict(tick=1)])
        self.assertEqual(len(list(archivo.traces(self.db, 1, 100, homes={1}))), 1)
        self.assertFalse(list(archivo.traces(self.db, 1, 99)))
        self.db.execute("UPDATE frio SET bloque=x'00' WHERE tipo='escenas'")
        with self.assertRaises(ValueError):
            h.lookup(1)

    def test_atomic(self):
        self.db.execute(
            "CREATE TRIGGER falla BEFORE DELETE ON dialogos BEGIN SELECT RAISE(ABORT,'fallo'); END"
        )
        with self.assertRaises(sqlite3.Error):
            archivo.move(self.db, 1)
        self.assertEqual(
            self.db.execute("select count(*) from escenas").fetchone()[0], 1
        )
        self.assertFalse(self.db.execute("select * from frio").fetchall())

    def test_no_expiry(self):
        with patch.dict("os.environ", CAMPO_PARQUET="1"):
            self.h.journal.flush(105)
            self.assertEqual(
                self.db.execute("select count(*) from traza_besa").fetchone()[0], 2
            )


class Reflect(TestCase):
    def setUp(self):
        self.p, self.q = {}, {}
        self.a = dict(uid="C1", id=1, home=1, stress=20)
        self.w = dict(
            tick=1000,
            day=1,
            minute=1000,
            farmers=[self.a],
            lab=dict(
                learningMode="C",
                events=[],
                outbox=[],
                counts={},
                flags=dict(ebdi=True, reflection=True),
                socialBook=dict(people=dict(C1=self.p, C2=self.q)),
            ),
        )
        self.o = [
            dict(
                id=k,
                tier=3,
                base=v,
                action="A",
                family="otra",
                x=0,
                y=0,
                recall=r,
                socialSignal=0,
            )
            for k, v, r in [("A", 0.5, -0.5), ("B", 0.45, 0.5)]
        ]

    def test_java_and_retry(self):
        b = Bridge()
        self.addCleanup(b.close)
        d = b.exchange(
            dict(
                tick=1,
                minute=960,
                choiceSeed=381,
                variability=0,
                emotionWeight=1,
                agendas=dict(
                    C1=dict(happiness=0.4, security=0.3, hope=0.5, options=self.o)
                ),
                farmers=[
                    dict(id=1, uid="C1", reason="Inicio", outing="", assignment="")
                ],
                plots=[dict(x=6, crop="corn", version=1)],
            )
        )[0]["decision"]
        self.assertEqual(d["selected"], "B")
        d.update(day=1, tick=970, minutes=0, learningMode="C", situation="habitual")
        self.assertEqual(
            biografia.alternative(self.w, self.a, self.p, dict(d, minutes=1))[
                "selected"
            ],
            "B",
        )
        self.assertEqual(
            biografia.alternative(self.w, self.a, self.p, d)["selected"], "A"
        )

    def test_transmission(self):
        self.p.update(
            intention=dict(
                selected="A",
                options=self.o,
                tick=960,
                day=1,
                situation="habitual",
                minutes=10,
                done=990,
                stressBefore=24,
            )
        )
        for _ in range(2):
            biografia.close(self.w)
            biografia.exchange(self.w, dict(source="C1", target="C2", key="dialogue"))
        self.assertEqual(len(self.p["autobiography"]), 1)
        self.assertEqual(len(self.q["testimony"]), 1)
        opts = [dict(id="A", tier=3), dict(id="B", tier=1)]
        biografia.recall(self.w, self.a, self.q, opts)
        self.assertEqual(opts[0]["witness"], "C1")
        self.assertNotIn("recall", opts[1])
        self.w["lab"]["learningMode"] = "B"
        biografia.recall(self.w, self.a, self.q, opts)
        self.assertEqual(opts[0]["socialSignal"], 0)
