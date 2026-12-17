"""Ejecutar en un contenedor aislado con el mundo montado de solo lectura."""

import json
from pathlib import Path
from campo.live import World

p = Path("/tmp/recorrido.json")
p.write_bytes(Path("/snapshot/world.json").read_bytes())
obj = World(p, regional=True, expand=True, realism=True)
obj.state.update(minute=809, paused=False)
clip = {}
try:
    for i in range(136):
        obj.advance(False)
        if i < 60:
            continue
        w = obj.state
        people = [*w["farmers"], *(r for h in w["homes"] for r in h["relatives"])]
        if not clip:
            clip = dict(
                day=w["day"],
                minute=w["minute"],
                town=w["town"],
                homes=[
                    {k: h.get(k) for k in ("id", "x", "y", "level", "rural")}
                    for h in w["homes"]
                ],
                plots=[dict(x=z["x"], y=z["y"]) for z in w["plots"]],
                people={
                    r["uid"]: {
                        k: r.get(k) for k in ("uid", "sex", "age", "role", "category")
                    }
                    for r in people
                },
                frames=[],
            )
        clip["frames"].append(
            {
                r["uid"]: [r["x"], r["y"], ""]
                if r.get("id")
                else [r["mapX"], r["mapY"], r.get("gait", "")]
                for r in people
                if r.get("id")
                and not r.get("indoors")
                or not r.get("id")
                and r.get("mapX") is not None
            }
        )
finally:
    obj.close()
print(json.dumps(clip, ensure_ascii=False, separators=(",", ":")))
