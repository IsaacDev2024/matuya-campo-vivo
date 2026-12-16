"""Un paso lógico es un minuto. La escala solo cambia el ritmo de entrega."""

import time
from threading import Event


class Clock:
    def __init__(self, now=time.monotonic):
        self.now = now
        self.at = now()
        self.pending = 0.0
        self.changed = Event()

    def accrue(self, w):
        now = self.now()
        if not w["paused"]:
            self.pending += max(0, now - self.at) * w["speed"]
        self.at = now

    def delay(self, w):
        if w["paused"]:
            return None
        batch = min(16, max(1, int(w["speed"] * 0.012)))
        return max(0, (batch - self.pending) / w["speed"])
