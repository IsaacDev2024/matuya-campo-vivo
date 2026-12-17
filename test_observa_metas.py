import gzip
import json
import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase

from ops.observa_metas import archive, observe


def scene(day=1):
    goal = dict(id="G2", home=1, parent="G1", root="G1", target=2, since=1, trials=0)
    person = dict(goals=dict(coverage=goal), episodes=[])
    learning = dict(closed=day, persons=dict(C1=person), days=[])
    book = dict(people=dict(C1={}), learning=learning)
    return dict(
        farmers=[],
        homes=[],
        day=day,
        minute=1080,
        tick=1440 * day,
        lab=dict(seed=381, socialBook=book, learningMode="C"),
    )


class Observation(TestCase):
    def test_received_vs_adopted(self):
        w = scene()
        p = w["lab"]["socialBook"]["learning"]["persons"]["C1"]
        row = observe(w)["metrics"]["coverage"]
        self.assertEqual((row["receivedActive"], row["adoptedActive"]), (1, 0))
        p["goals"]["coverage"]["trials"] = 1
        self.assertEqual(observe(w)["metrics"]["coverage"]["adoptedActive"], 1)

    def test_retirement(self):
        w = scene(2)
        p = w["lab"]["socialBook"]["learning"]["persons"]["C1"]
        p.update(
            goals={},
            episodes=[
                dict(
                    day=2,
                    event="retirada",
                    metric="coverage",
                    goal="G2",
                    reason="mudanza",
                )
            ],
        )
        row = observe(w, dict(day=1, ids={"G2", "G3"}))
        self.assertEqual(row["exits"], dict(mudanza=1))
        self.assertEqual(row["unexplained"], 1)
        self.assertIsNone(observe(w, dict(day=0, ids=set()))["unexplained"])

    def test_cuts(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "example.sqlite"
            db = sqlite3.connect(path)
            db.execute(
                "create table escenas(paso integer primary key,dia,minuto,estado)"
            )
            for d in [1, 2]:
                w = scene(d)
                w["homes"] = [dict(food=dict(day=d, need=1, missing=1e-13), pantry={})]
                db.execute(
                    "insert into escenas values(?,?,?,?)",
                    (w["tick"], d, 1080, gzip.compress(json.dumps(w).encode())),
                )
            db.execute("insert into escenas values(999,1,960,null)")
            db.commit()
            db.close()
            before = path.read_bytes()
            rows = list(archive(path, 1))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[1]["unexplained"], 0)
            self.assertEqual(rows[0]["food"]["affected"], 0)
            self.assertEqual(before, path.read_bytes())

    def test_work_today_vs_cumulative(self):
        w = scene(2)
        self.assertIsNone(observe(w)["housing"])
        plan = dict(
            day=2,
            stage="Reprogramar",
            invite="C2",
            accepted=True,
            paid=True,
            contributors={"C1": 1, "C2": 1},
            units=1,
            fund=0,
            blocks=5,
            materials=240,
            wages=30,
        )
        w["lab"]["socialBook"]["housing"] = dict(
            closed=2, plans={"1": plan, "2": dict(plan, day=1)}
        )
        row = observe(w)["housing"]
        self.assertEqual((row["paid"], row["blocks"], row["shared"]), (1, 2, 1))
        self.assertEqual(row["cumulative"]["blocks"], 10)
        self.assertEqual(row["inventory"]["units"], 2)
