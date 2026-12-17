"""Ensayo pareado de tarde. Ejecutar dentro de la imagen, sin volumen de producción."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from campo.live import World
from campo.ebdi import report


def run(seed=381):
    with TemporaryDirectory() as folder:
        path = Path(folder) / "base.json"
        base = World(
            path, population=50, regional=True, expand=True, realism=True, seed=seed
        )
        try:
            base.state["minute"] = 959
            base.state["lab"]["risk"]["settings"]["variability"] = 0
            source = json.dumps(base.state)
        finally:
            base.close()
        rows = {}
        for weight in (0, 70):
            path.write_text(source)
            world = World(path, regional=True, expand=True, realism=True)
            try:
                world.state["lab"]["risk"]["settings"]["emotion"] = weight
                for _ in range(121):
                    world.advance(checkpoint=False)
                data = report(world.state, None)
                rows[weight] = dict(
                    summary=data["days"][-1],
                    goals=data["town"],
                    choices={i["uid"]: i["goal"] for i in data["cases"]},
                )
            finally:
                world.close()
        a, b = (row["choices"] for row in rows.values())
        both = a.keys() & b.keys()
        return dict(
            seed=seed,
            common=len(both),
            different=sorted(i for i in both if a[i] != b[i]),
            runs=rows,
        )


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False))
