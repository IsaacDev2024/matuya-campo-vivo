"""Una sola muestra cada cinco segundos, compartida por todos los visores."""

from collections import deque
from pathlib import Path
import shutil
import sys
import threading
import time


def pairs(path):
    return {
        row[0].rstrip(":"): int(row[1])
        for row in (line.split() for line in path.read_text().splitlines())
        if len(row) > 1
    }


class Monitor:
    def __init__(self, world, proc=Path("/proc"), group=Path("/sys/fs/cgroup")):
        self.world = world
        self.proc = proc
        self.group = group
        self.previous = None
        self.series = deque(maxlen=12)
        self.latest = None

    def counters(self):
        stat = (self.proc / "stat").read_text().splitlines()
        cores = sum(s.startswith("cpu") and s[3:4].isdigit() for s in stat)
        times = list(map(int, stat[0].split()[1:9]))
        total, idle = sum(times), times[3] + times[4]
        mem = pairs(self.proc / "meminfo")
        quota, period = (self.group / "cpu.max").read_text().split()
        limit = cores if quota == "max" else min(cores, int(quota) / int(period))
        usage = pairs(self.group / "cpu.stat")["usage_usec"]
        memory = (self.group / "memory.max").read_text().strip()
        host_total = mem["MemTotal"] * 1024
        host = dict(
            cores=cores,
            used=host_total - mem["MemAvailable"] * 1024,
            total=host_total,
        )
        simulation = dict(
            cores=limit,
            cpuLimited=quota != "max",
            memoryLimited=memory != "max",
            used=int((self.group / "memory.current").read_text()),
            total=host_total if memory == "max" else int(memory),
        )
        return total, idle, usage, host, simulation

    def sample(self, now):
        total, idle, usage, host, simulation = self.counters()
        folder = self.world.path.parent
        disk = shutil.disk_usage(folder)
        history = sum(
            f.stat().st_size for f in folder.glob("history.sqlite*") if f.is_file()
        )
        w = self.world.state
        tick = w["tick"]
        previous = self.previous
        self.previous = (now, total, idle, usage, tick)
        if previous is None:
            return
        at, old_total, old_idle, old_usage, old_tick = previous
        dt = now - at
        if dt <= 0 or total <= old_total:
            return
        cpu = round(100 * (1 - (idle - old_idle) / (total - old_total)), 1)
        capacity = dt * 1e6 * simulation["cores"]
        simulation_cpu = round(100 * (usage - old_usage) / capacity, 1)
        self.series.append(simulation_cpu)
        self.latest = dict(
            host=dict(host, cpu=cpu),
            container=dict(simulation, cpu=simulation_cpu),
            disk=dict(
                used=disk.used, free=disk.free, total=disk.total, history=history
            ),
            rate=round((tick - old_tick) / dt, 2),
            target=w["speed"],
            paused=w["paused"],
            tick=tick,
            agents=len(w["farmers"]),
            historyOK=bool(self.world.history and not self.world.history.error),
            engineOK=self.world.bridge.proc.poll() is None and not self.world.error,
            series=list(self.series),
            sampled=now,
        )

    def run(self):
        while not self.world.stop.is_set():
            try:
                self.sample(time.monotonic())
            except (OSError, ValueError, IndexError, KeyError, ZeroDivisionError):
                self.latest = None
                self.previous = None
            self.world.stop.wait(5)

    def start(self):
        threading.Thread(target=self.run, daemon=True, name="metrics").start()


class MacMonitor(Monitor):
    """Servidor nativo de macOS. La memoria de procesos es la suma de RSS."""

    def __init__(self, world, psutil):
        super().__init__(world)
        self.ps = psutil
        self.engine = None

    def counters(self):
        ps = self.ps
        proc = self.world.bridge.proc
        try:
            times = ps.cpu_times()
            cores = ps.cpu_count() or 1
            memory = ps.virtual_memory()
            cpu, rss = 0, 0
            processes = [ps.Process()]
            if proc.poll() is None:
                processes.append(ps.Process(proc.pid))
            for process in processes:
                t = process.cpu_times()
                cpu += t.user + t.system
                rss += process.memory_info().rss
        except ps.Error as exc:
            raise OSError("No se pudo leer la muestra de macOS") from exc
        # BESA puede reiniciarse. Nunca restar dos contadores de JVM distintas.
        pid = proc.pid if len(processes) == 2 else None
        if pid != self.engine:
            self.engine = pid
            self.previous = self.latest = None
            self.series.clear()
        host = dict(
            system="macOS",
            cores=cores,
            used=memory.total - memory.available,
            total=memory.total,
        )
        simulation = dict(
            cores=cores,
            used=rss,
            total=memory.total,
        )
        return sum(times), times.idle, cpu * 1e6, host, simulation


def monitor_for(world):
    if sys.platform != "darwin":
        return Monitor(world)
    try:
        import psutil
    except ImportError:
        return None
    return MacMonitor(world, psutil)
