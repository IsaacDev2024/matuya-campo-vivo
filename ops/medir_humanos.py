"""Comparación en Docker. /snapshot/world.json es de solo lectura, /tmp es efímero."""

from pathlib import Path
import json
from statistics import median, quantiles
from tempfile import TemporaryDirectory
from time import perf_counter
from campo.live import World
from campo.history import History


def cpu():
    return int(Path("/sys/fs/cgroup/cpu.stat").read_text().split()[1]) / 1e6


def main():
    with TemporaryDirectory() as root:
        path = Path(root) / "world.json"
        path.write_bytes(Path("/snapshot/world.json").read_bytes())
        obj = World(path, regional=True, expand=True, realism=True)
        obj.history = History(path.with_suffix(".sqlite"))
        try:
            # Igual ventana de mañana para ambas imágenes, con turnos de cuidado.
            obj.state["minute"] = 329
            for _ in range(30):
                obj.advance(False)
            durations = []
            start = cpu()
            for _ in range(120):
                t = perf_counter()
                obj.advance(False)
                durations.append(perf_counter() - t)
            cputime = cpu() - start
            elapsed = sum(durations)
            data = dict(
                day=obj.state["day"],
                workers=len(obj.state["farmers"]),
                registry=obj.state.get("humanRegistry"),
                steps=len(durations),
                stepsPerSecond=round(len(durations) / elapsed, 2),
                medianMs=round(median(durations) * 1000, 2),
                p95Ms=round(quantiles(durations, n=20)[18] * 1000, 2),
                cpuCores=round(cputime / elapsed, 2),
                peakMiB=round(
                    int(Path("/sys/fs/cgroup/memory.peak").read_text()) / 2**20, 1
                ),
                diskKiB=round(
                    sum(p.stat().st_size for p in Path(root).glob("*.sqlite*")) / 1024
                ),
                error=obj.error or obj.history.error,
            )
            print(json.dumps(data))
        finally:
            obj.close()


if __name__ == "__main__":
    main()
