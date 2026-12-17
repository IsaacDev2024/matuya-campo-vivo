"""Ensayo sobre una copia del mundo. Solo emite agregados horarios."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from campo.live import World


def sample(w):
    plans = w["lab"]["socialBook"]["rhythm"]["plans"].values()
    n = w["night"]
    return {
        "day": w["day"],
        "minute": w["minute"],
        "sleep": n["sleeping"],
        "outside": sum(not a["indoors"] for a in w["farmers"]),
        "sites": {x["key"]: [x["staff"], x["visitors"]] for x in n["places"]},
        "paid": round(sum(x.get("paid", 0) for x in plans), 3),
        "pairs": sum("partner" in x for x in plans) // 2,
        "buyers": sum("purchase" in x for x in plans),
    }


def main(snapshot):
    with TemporaryDirectory() as tmp:
        p = Path(tmp) / "world.json"
        p.write_bytes(snapshot.read_bytes())
        s = json.loads(p.read_text())
        if not 960 <= s["minute"] < 1080:
            raise ValueError(
                "Usar una copia entre las 16:00 y las 17:59 con ritmos habilitados"
            )
        obj = World(p, regional=True, expand=True, realism=True)
        try:
            while obj.state["day"] == s["day"] or obj.state["minute"] < 480:
                obj.advance(False)
                w = obj.state
                if w["minute"] % 60 == 0:
                    print(json.dumps(sample(w)), flush=True)
        finally:
            obj.close()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
