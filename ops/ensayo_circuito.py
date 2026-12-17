"""Reproduce el ensayo de mañana a partir de una copia privada de medianoche."""

from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
import json
from time import perf_counter
import argparse
from campo.live import World


def replay(source, full=False):
    s = json.loads(source.read_bytes())
    if s["minute"] != 0:
        raise ValueError("Se requiere una escena de medianoche")
    if not full:
        s["minute"] = 350
        s["tick"] += 350
    with TemporaryDirectory() as tmp:
        p = Path(tmp) / "world.json"
        p.write_text(json.dumps(s))
        obj = World(p, regional=True, expand=True, realism=True)
        try:
            start = perf_counter()
            for _ in range(721 - s["minute"]):
                obj.advance(False)
                w = obj.state
                if w["minute"] not in (359, 360, 500, 720):
                    continue
                b = w["lab"]["socialBook"].get("maintenance", {})
                if b.get("prepared") != w["day"]:
                    raise ValueError(
                        "Activa talleres, infraestructura y mantenimiento en la copia"
                    )
                print(
                    json.dumps(
                        dict(
                            day=w["day"],
                            minute=w["minute"],
                            seed=w["lab"]["seed"],
                            vote=b.get("vote"),
                            stats=b["days"][0],
                            decisions=Counter(
                                x.get("choice")
                                for x in b["plans"].values()
                                if x["day"] == w["day"]
                            ),
                            minutes=sum(
                                x["minutes"]
                                for x in w["lab"].get("shifts", [])
                                if x.get("site") and x["day"] == w["day"]
                            ),
                            seconds=round(perf_counter() - start, 3),
                        )
                    ),
                    flush=True,
                )
        finally:
            obj.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument(
        "--full", action="store_true", help="Simular también la madrugada"
    )
    args = parser.parse_args()
    replay(args.scene, args.full)
