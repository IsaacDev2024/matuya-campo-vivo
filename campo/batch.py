"""Ejecuta días completos con BESA sin navegador ni esperas de reloj."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from .live import World


def simulate(days, source=None, public=None, mutual=None, demand=None):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "world.json"
        if source:
            path.write_bytes(source.read_bytes())
        world = World(path, autosave=False)
        try:
            for key, value in [
                ("public", public),
                ("mutual", mutual),
                ("demand", demand),
            ]:
                if value is not None:
                    world.edit(dict(op=key, value=value))
            for _ in range(days):
                for _ in range(1440):
                    world.advance()
                w = world.state
                print(
                    json.dumps(
                        {
                            k: w[k]
                            for k in (
                                "day",
                                "minute",
                                "tick",
                                "harvests",
                                "inspections",
                                "yieldKg",
                                "yieldByCrop",
                            )
                        }
                        | {"society": world.society.report(w)}
                    ),
                    flush=True,
                )
        finally:
            world.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=1)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--public", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--mutual", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--demand", type=float, choices=[0.5, 1, 2])
    args = parser.parse_args()
    if args.days <= 0:
        parser.error("Se requiere al menos un día")
    simulate(args.days, args.source, args.public, args.mutual, args.demand)
