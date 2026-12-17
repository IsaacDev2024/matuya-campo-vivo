"""Repetir desde un cierre de las 18:00 hasta las 11:00 del día siguiente."""

from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import json
from campo.live import World
from campo.agenda import diary


def summary(slots):
    rows = list(slots)
    paid = [c for c in rows if c["status"] == "Pagado"]
    return dict(
        status=Counter(c["status"] for c in rows),
        counteroffers=sum(c.get("price", 0) > c["offer"] for c in rows),
        paidCents=sum(c["price"] for c in paid),
        punctual=sum(c.get("arrival", 9999) <= 555 for c in paid),
        secondWindow=sum(c["start"] == 600 for c in paid),
    )


def replay(source):
    raw = source.read_bytes()
    with TemporaryDirectory() as tmp:
        p = Path(tmp) / "world.json"
        p.write_bytes(raw)
        obj = World(p, regional=True, expand=True, realism=True)
        try:
            if obj.state["minute"] != 1080:
                raise ValueError("Se requiere el cierre de las 18:00")
            start = obj.state["tick"]
            for _ in range(1020):
                obj.advance(False)
            w = obj.state
            return dict(
                source=sha256(raw).hexdigest(),
                start=start,
                end=w["tick"],
                seed=w["lab"]["seed"],
                day=w["day"],
                **summary(diary(w)["slots"].values()),
                vacant=len(w["village"].get("vacant", [])),
                construction=w["village"]["tasks"].get("Construcción", {}).get("work"),
            )
        finally:
            obj.close()


if __name__ == "__main__":
    print(json.dumps(replay(Path("/original")), ensure_ascii=False))
