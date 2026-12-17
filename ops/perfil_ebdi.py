"""Coste del ciclo de tarde en una réplica de Docker, fuera del servidor web."""

from campo.live import World, Bridge
from campo import ebdi
import time, os
from pathlib import Path
from collections import Counter

# Linux en Docker. El volumen se monta como /snapshot de solo lectura.
data = Path("/snapshot/world.json").read_bytes()


def measure(mod, k):
    f = getattr(mod, k)

    def call(*a, **kw):
        t = time.perf_counter()
        result = f(*a, **kw)
        sums[k] += time.perf_counter() - t
        if k == "proposals":
            sums["offers"] += len(result)
        return result

    setattr(mod, k, call)


def jcpu(obj):
    r = Path("/proc/%s/stat" % obj.bridge.proc.pid).read_text().split()
    return (int(r[13]) + int(r[14])) / os.sysconf("SC_CLK_TCK")


for k in ["update", "proposals", "observe", "schedule"]:
    measure(ebdi, k)
measure(Bridge, "exchange")
# Orden ABBA para limitar el sesgo por calentamiento. No se escribe el archivo histórico.
for flag in [True, False, False, True]:
    sums = Counter()
    path = Path("/tmp/t.json")
    path.write_bytes(data)
    obj = World(path, regional=True, expand=True, realism=True)
    try:
        w = obj.state
        w.update(minute=947, day=w["day"] + 1)
        w["lab"]["flags"]["ebdi"] = flag
        for i in range(12):
            obj.advance(False)
        sums.clear()
        t = time.perf_counter()
        cpu = time.process_time()
        jc = jcpu(obj)
        for i in range(60):
            obj.advance(False)
        sums.update(
            wall=time.perf_counter() - t,
            pythonCPU=time.process_time() - cpu,
            javaCPU=jcpu(obj) - jc,
        )
        print(
            flag,
            len(w["farmers"]),
            {k: round(v, 4) for k, v in sums.items()},
            flush=True,
        )
    finally:
        obj.close()
