from collections import namedtuple
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from campo.metrics import MacMonitor, Monitor, monitor_for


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


class NativeMetricsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.proc = SimpleNamespace(pid=80, poll=lambda: None)
        self.world = SimpleNamespace(
            path=Path(folder.name) / "world.json",
            state=dict(tick=100, farmers=[{}], speed=4, paused=False),
            bridge=SimpleNamespace(proc=self.proc),
            history=SimpleNamespace(error=None),
            error=None,
        )
        Times = namedtuple("Times", ["user", "nice", "system", "idle"])
        self.i = 0

        def process(pid=None):
            return SimpleNamespace(
                cpu_times=lambda: SimpleNamespace(
                    user=self.i * (3 if pid else 1), system=0.5 * self.i
                ),
                memory_info=lambda: SimpleNamespace(rss=1200 if pid else 300),
            )

        self.ps = SimpleNamespace(
            Process=process,
            Error=OSError,
            cpu_times=lambda: Times(10 * self.i, 0, 2 * self.i, 8 * self.i),
            cpu_count=lambda: 4,
            virtual_memory=lambda: SimpleNamespace(total=6400, available=2400),
        )
        self.monitor = MacMonitor(self.world, self.ps)

    def step(self):
        self.i += 1
        self.world.state["tick"] += 20
        self.monitor.sample(self.i * 5)

    def test_shared_cpu_and_resident_memory(self):
        self.step()
        self.assertIsNone(self.monitor.latest)
        self.step()
        m = self.monitor.latest
        self.assertEqual(m["host"]["cpu"], 60)
        self.assertEqual(m["host"]["used"], 4000)
        self.assertEqual(m["container"]["used"], 1500)
        self.assertEqual(m["container"]["cpu"], 25)
        self.assertEqual(m["rate"], 4)
        self.assertEqual(m["agents"], 1)
        self.assertTrue(m["engineOK"] and m["historyOK"])

    def test_new_engine_does_not_inherit_the_old_counters(self):
        self.step()
        self.step()
        self.proc.pid = 93
        self.step()
        self.assertIsNone(self.monitor.latest)
        self.step()
        self.assertEqual(self.monitor.latest["series"], [25])
        self.proc.poll = lambda: 1
        self.step()
        self.step()
        self.assertFalse(self.monitor.latest["engineOK"])
        self.assertEqual(self.monitor.latest["container"]["used"], 300)

    def test_native_dependency_is_optional(self):
        with patch("sys.platform", "darwin"), patch.dict("sys.modules", psutil=None):
            self.assertIsNone(monitor_for(self.world))
        with patch("sys.platform", "darwin"), patch.dict("sys.modules", psutil=self.ps):
            self.assertIsInstance(monitor_for(self.world), MacMonitor)
        with patch("sys.platform", "linux"):
            self.assertIs(type(monitor_for(self.world)), Monitor)
