import hashlib
import json
import sqlite3
import threading
from types import SimpleNamespace
from unittest import TestCase

from campo import pueblo, replay


class Replay(TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.r = replay.Recorder(self.db)
        self.w = {
            "town": {"half": 54, "core": 4, "pitch": 6, "rings": 9},
            "homes": [{"id": 1, "x": 3, "y": 4, "relatives": []}],
            "plots": [],
            "farmers": [
                {
                    "uid": "C1",
                    "id": 1,
                    "age": 31,
                    "community": 0,
                    "home": 1,
                    "x": 5,
                    "y": 0,
                    "action": "En camino",
                    "energy": 54,
                }
            ],
            "day": 2,
            "tick": 10,
            "minute": 100,
            "lab": {
                "seed": 42,
                "flags": {"observatorio": True, "costumbres": True, "rhythms": True},
                "socialBook": {},
            },
            "society": {"groups": [{"name": "La Vega"}]},
        }

    def take(self, k, n=1):
        self.w.update(
            tick=k,
            minute=k % 1440,
            night={"places": [{"key": "plaza", "staff": 1, "visitors": n - 1}]},
        )
        self.r.record(self.w)
        self.assertIsNone(self.r.error)

    def test_exact(self):
        self.take(11)
        self.take(12, 5)
        self.take(13, 6)
        data = replay.clip(self.r.read(11, 13))
        self.take(14, 3)
        self.assertEqual(data, replay.clip(self.r.read(11, 13)))
        doc = json.loads(data)
        self.assertEqual(
            doc["sha256"], hashlib.sha256(replay.encode(doc["data"])).hexdigest()
        )
        self.assertEqual(self.r.index(14)["days"], [(2, "plaza", 6, 13, 15)])
        self.assertEqual(len(self.r.index(14)["marks"]), 2)

    def test_gap(self):
        self.take(5)
        self.take(7)
        self.assertIsNone(self.r.read(5, 7))
        self.w["lab"]["flags"]["observatorio"] = False
        self.take(8)
        self.assertIsNone(self.r.read(8, 8))

    def test_restart(self):
        self.take(5)
        self.take(6, 9)
        self.r = replay.Recorder(self.db)
        self.take(6, 3)
        self.assertEqual(self.r.index(6)["days"], [(2, "plaza", 3, 6, 4)])

    def test_retention(self):
        self.take(1)
        self.take(4380)
        self.assertIsNone(self.r.read(1, 1))

    def test_revision(self):
        self.take(1)
        self.w["townRevision"] = 2
        self.w["homes"][0]["level"] = 2
        self.take(2)
        self.assertEqual(len(self.r.read(1, 2)[1]), 2)

    def test_collective(self):
        b = pueblo.init(self.w)
        self.w["lab"]["socialBook"]["rhythm"] = {
            "day": 1,
            "plans": {"C1": {"site": "cafe", "minutes": 11}},
        }
        for _ in range(2):
            pueblo.traditions(self.w, b, {"C1": self.w["farmers"][0]})
        self.assertEqual(b["traditions"]["0/cafe"]["value"], 0.25)
        self.assertEqual(len(b["traditions"]["0/cafe"]["history"]), 1)

    def test_http(self):
        from deploy import application

        self.take(10)
        world = SimpleNamespace(
            lock=threading.Lock(), history=SimpleNamespace(replay=self.r), state=self.w
        )
        c = application(world, None).test_client()
        self.assertEqual(c.get("/replay").json["last"], 10)
        self.assertEqual(c.get("/replay?start=10&end=10").status_code, 200)
        self.assertEqual(c.get("/replay?start=9&end=10").status_code, 404)
        self.assertEqual(c.get("/replay?start=10&end=11").status_code, 400)
        self.assertEqual(c.post("/replay").status_code, 405)
        world.state["tick"] = 1000
        self.assertEqual(c.get("/replay?start=1&end=122").status_code, 400)
