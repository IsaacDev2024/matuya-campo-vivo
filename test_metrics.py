import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from campo.metrics import Monitor


class MetricsTest(unittest.TestCase):
    def test_limits_and_rates(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            w = SimpleNamespace(
                path=base / "world.json",
                state=dict(tick=0, farmers=[], speed=2, paused=False),
                bridge=SimpleNamespace(proc=SimpleNamespace(poll=lambda: None)),
                history=SimpleNamespace(error=None),
                error=None,
            )
            monitor = Monitor(w, base, base)
            (base / "cpu.max").write_text("200000 100000")
            (base / "memory.max").write_text("2147483648")
            (base / "memory.current").write_text("1234567")
            (base / "meminfo").write_text(
                "MemTotal: 8000000 kB\nMemAvailable: 6000000 kB"
            )
            for i in range(15):
                (base / "stat").write_text(
                    f"cpu {25 * i} 0 0 {75 * i} 0 0 0 0 0 0\ncpu0 0\ncpu1 0\ncpu2 0\ncpu3 0"
                )
                (base / "cpu.stat").write_text(f"usage_usec {5000000 * i}")
                w.state["tick"] = 10 * i
                monitor.sample(5 * i)
            m = monitor.latest
            self.assertEqual(m["host"]["cpu"], 25)
            self.assertEqual(m["host"]["used"], 2000000 * 1024)
            self.assertEqual(m["container"]["cpu"], 50)
            self.assertEqual(m["rate"], 2)
            self.assertEqual(len(m["series"]), 12)
            self.assertTrue(m["container"]["cpuLimited"])
            (base / "cpu.max").write_text("max 100000")
            (base / "memory.max").write_text("max")
            (base / "stat").write_text(
                "cpu 375 0 0 1125 0 0 0 0 0 0\ncpu0 0\ncpu1 0\ncpu2 0\ncpu3 0"
            )
            (base / "cpu.stat").write_text("usage_usec 75000000")
            monitor.sample(75)
            c = monitor.latest["container"]
            self.assertFalse(c["cpuLimited"] or c["memoryLimited"])
            self.assertEqual(c["total"], 8000000 * 1024)
            self.assertEqual(c["cpu"], 25)
