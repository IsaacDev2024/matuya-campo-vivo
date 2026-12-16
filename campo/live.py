"""Reloj continuo, persistencia del mundo y puente local a los agentes BESA."""

import json
import os
from pathlib import Path
import subprocess
import select
import threading
from .clock import Clock
from .agro import PROFILES, Agronomy, weather
from copy import deepcopy

ROOT = Path(__file__).resolve().parents[1]
STATE = Path(os.environ.get("CAMPO_STATE", ROOT / "campo/world.json"))
CROPS = (*PROFILES, "empty")


class Bridge:
    def __init__(self):
        self.proc = subprocess.Popen(
            ["bash", str(ROOT / "campo/besa.sh"), "Live"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )

    def step(self, world):
        print(
            json.dumps({k: world[k] for k in ("tick", "minute", "plots", "farmers")}),
            file=self.proc.stdin,
            flush=True,
        )
        while select.select([self.proc.stdout], [], [], 8)[0]:
            line = self.proc.stdout.readline()
            if not line:
                break
            if line.startswith("LIVE "):
                return json.loads(line[5:])
        raise RuntimeError("Motor BESA detenido")

    def close(self):
        try:
            self.proc.stdin.close()
        except BrokenPipeError:
            pass
        try:
            self.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.proc.stdout.close()


def initial():
    zones = json.loads((ROOT / "web/campo.json").read_text())["zones"]
    plots = []
    for i, z in enumerate(zones):
        xs, ys = zip(*z["polygon"])
        x, y = sum(xs) / len(xs), sum(ys) / len(ys)
        plots.append(
            dict(
                x=(x - y) / 141.42,
                y=(x + y - 2160) / 141.42,
                crop=(
                    "corn",
                    "banana",
                    "beans",
                    "beans",
                    "corn",
                    "banana",
                    "corn",
                    "banana",
                    "beans",
                    "corn",
                    "corn",
                    "banana",
                    "beans",
                )[i],
                version=1,
                alert=i == 8,
                dry=False,
                water=73 + i * 2,
                growth=55 + i * 3,
                checks=0,
            )
        )
    return dict(
        tick=0,
        plots=plots,
        farmers=[
            dict(id=i + 1, x=plots[j]["x"], y=plots[j]["y"], goal=-1)
            for i, j in enumerate((1, 11))
        ],
        serial=2,
        paused=False,
        speed=1,
        log=[],
        inspections=0,
    )


class World:
    def __init__(
        self,
        path=STATE,
        bridge=None,
        agro=None,
        clock=None,
        climate=weather,
        autosave=True,
    ):
        self.path = path
        self.state = json.loads(path.read_text()) if path.exists() else initial()
        self.state.setdefault("harvests", 0)
        self.agro = agro or Agronomy()
        self.climate = climate
        self.autosave = autosave
        w = self.state
        if "minute" not in w:
            if path.exists():
                backup = path.with_name(path.name + ".pre-clock")
                if not backup.exists():
                    backup.write_bytes(path.read_bytes())
            w.update(
                minute=480,
                day=1,
                weather=self.climate(1),
                yieldKg=0.0,
                yieldByCrop={},
                schema=2,
            )
            for z in w["plots"]:
                self.agro.plant(z, z["growth"])
        self.bridge = bridge or Bridge()
        self.clock = clock or Clock()
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.error = None

    def save(self):
        if not self.autosave:
            return
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state, ensure_ascii=False))
        tmp.replace(self.path)

    def note(self, msg):
        w = self.state
        w["log"] = [
            dict(tick=w["tick"], day=w["day"], minute=w["minute"], text=msg),
            *w["log"][:11],
        ]

    def edit(self, c):
        w = self.state
        op = c["op"]
        if op in ("pause", "speed", "until"):
            self.clock.accrue(w)
            self.clock.changed.set()
        if op == "pause" and type(c.get("value")) is bool:
            w["paused"] = c["value"]
        elif (
            op == "speed"
            and type(c.get("value")) in (float, int)
            and 0.4 <= c["value"] <= 1440
        ):
            w["speed"] = c["value"]
            # No arrastrar un retraso grande al volver a la velocidad de observación.
            self.clock.pending = min(self.clock.pending, max(1, w["speed"] * 0.05))
        elif op == "until" and c.get("value") in (300, 360, 720, 840, 1020, 1080, 1260):
            steps = (int(c["value"]) - w["minute"]) % 1440 or 1440
            for _ in range(steps):
                self.advance(checkpoint=False)
            self.clock.at = self.clock.now()
            self.clock.pending = 0.0
        elif op == "remove":
            a = next((a for a in w["farmers"] if a["id"] == c["id"]), None)
            if not a:
                raise ValueError("Agente ausente")
            w["farmers"].remove(a)
            self.note(f"Se retiró C{a['id']}")
        else:
            i = c["plot"]
            if type(i) != int or not 0 <= i < len(w["plots"]):
                raise ValueError("Parcela inválida")
            z = w["plots"][i]
            if op in CROPS:
                if z["crop"] == op:
                    raise ValueError("La parcela ya está así")
                z.update(
                    crop=op,
                    version=z["version"] + 1,
                    alert=False,
                    dry=False,
                    growth=0 if op == "empty" else 28,
                    water=85,
                )
                self.agro.plant(z)
                label = dict(
                    yam="Ñame",
                    rice="Arroz",
                    corn="Maíz",
                    banana="Plátano",
                    beans="Fríjol",
                    empty="Cultivo retirado",
                )[op]
            elif op == "add":
                if len(w["farmers"]) >= 8:
                    raise ValueError("Máximo de 8 campesinos activos")
                w["serial"] += 1
                w["farmers"].append(dict(id=w["serial"], x=z["x"], y=z["y"], goal=-1))
                label = f"Se incorporó C{w['serial']}"
            elif op in ("alert", "urgent", "clear", "dry") and z["crop"] != "empty":
                if op == "dry":
                    z.update(water=5, dry=True)
                else:
                    z["alert"] = op != "clear"
                    z["urgent"] = op == "urgent"
                label = dict(
                    urgent="Alerta urgente",
                    alert="Alerta de plaga",
                    clear="Alerta retirada",
                    dry="Suelo seco",
                )[op]
            else:
                raise ValueError("Acción no disponible")
            self.note(f"{label} · P{i + 1}")
        self.save()

    def advance(self, checkpoint=True):
        w = deepcopy(self.state)
        w["tick"] += 1
        w["minute"] = (w["minute"] + 1) % 1440
        if w["minute"] == 0:
            for i, z in enumerate(w["plots"]):
                previous = z["pest"]
                self.agro.day(z, w["weather"])
                if z["pest"] and not previous:
                    w["log"] = [
                        dict(
                            tick=w["tick"],
                            minute=0,
                            day=w["day"] + 1,
                            text=f"Señal de plaga · P{i + 1}",
                        ),
                        *w["log"][:11],
                    ]
            w["day"] += 1
            w["weather"] = self.climate(w["day"])
        w["farmers"] = self.bridge.step(w)
        self.state = w
        for a in w["farmers"]:
            effect = a["effect"]
            if not effect:
                continue
            i = a["focus"]
            z = w["plots"][i]
            z["checks"] += 1
            if effect == "water":
                z["water"] = min(100, z["water"] + 25)
                self.agro.stage(z)
            if effect == "harvest":
                kg = self.agro.harvest(z)
                w["yieldKg"] += kg
                yields = w["yieldByCrop"]
                yields[z["crop"]] = yields.get(z["crop"], 0) + kg
                w["harvests"] += 1
            if effect == "inspect":
                z.update(alert=False, urgent=False)
                if z["pest"]:
                    z.update(pest=False, protection=30)
                w["inspections"] += 1
            msg = dict(
                harvest="cosechó",
                water="regó",
                inspect="inspeccionó la alerta en",
                visit="revisó",
            )[effect]
            self.note(f"C{a['id']} {msg} P{i + 1}")
        if checkpoint and w["tick"] % max(20, round(w["speed"] * 2)) == 0:
            self.save()

    def run(self):
        while not self.stop.is_set():
            with self.lock:
                self.clock.changed.clear()
                if self.stop.is_set():
                    return
                try:
                    self.clock.accrue(self.state)
                    if not self.state["paused"]:
                        # Lotes cortos para responder al editor incluso a un día por segundo.
                        self.clock.pending = min(
                            self.clock.pending, max(2, self.state["speed"] * 0.25)
                        )
                        for _ in range(min(16, int(self.clock.pending))):
                            self.advance()
                            self.clock.pending -= 1
                        self.clock.accrue(self.state)
                    self.error = None
                    delay = self.clock.delay(self.state)
                except (OSError, RuntimeError, ValueError) as e:
                    self.error = str(e)
                    self.bridge.close()
                    self.bridge = Bridge()
                    self.clock.pending = 0
                    self.clock.at = self.clock.now() + 2
                    delay = 2
            self.clock.changed.wait(delay)

    def request(self, command=None):
        with self.lock:
            if command is not None:
                self.edit(command)
            return dict(deepcopy(self.state), error=self.error)

    def close(self):
        self.stop.set()
        self.clock.changed.set()
        with self.lock:
            self.save()
            self.bridge.close()
