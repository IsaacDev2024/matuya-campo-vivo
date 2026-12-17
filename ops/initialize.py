"""Inicializa exclusivamente un volumen de laboratorio nuevo y vacío."""

from pathlib import Path
import json
from campo.live import World
from campo import dynamics

source = Path("/snapshot/world.json")
target = Path("/data/world.json")
w = json.loads(source.read_bytes())
if "lab" in w or "town" not in w or any(target.parent.iterdir()):
    raise ValueError("Se requiere copia clásica, pueblo y volumen vacío")
w.update(paused=True, speed=4)
w.pop("jumpTo", None)
with target.open("x") as out:
    json.dump(w, out)
obj = World(target, regional=True, expand=True, realism=True, bridge=object())
w = obj.state
dynamics.balance(w)
dynamics.ages(w)
w["lab"]["flags"].update(relations=True, demography=True)
if len(w["lab"]["dynamics"]["swaps"]) != 6:
    raise ValueError("No hay seis pares")
w["paused"] = False
obj.save()
print("Preparado", len(w["farmers"]), w["tick"], len(w["homes"]))
