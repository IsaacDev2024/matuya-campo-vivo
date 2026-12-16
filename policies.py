import numpy as np


class Scout:
    """Explora con cambios periódicos de rumbo y persigue o evade al rival visible."""

    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.turn = self.rng.choice([-1, 1])
        self.t = 0

    def __call__(self, o):
        self.t += 1
        if self.t % 50 == 0:
            self.turn = self.rng.choice([-1, 1])
        hide = bool(o[48])
        others = o[16:28].reshape(3, 4)
        enemies = others[1:] if hide else others[:2]
        targets = [p[1:3] for p in enemies if p[0]]
        f = o[4:6]
        v = f.copy()
        spin = 0.09 * self.turn
        if targets:
            v = min(targets, key=np.linalg.norm) * (-1 if hide else 1)
            v /= max(0.01, np.linalg.norm(v))
            spin = 3 * (f[0] * v[1] - f[1] * v[0])
        if o[8] < 1.35:
            spin = 1 if o[9] > o[15] else -1
            v = spin * np.array([-f[1], f[0]])
        lock = float(hide and o[6] and o[8] < 1.6)
        return np.clip([*v, spin, 0, lock], -1, 1).astype(np.float32)


class Random:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)

    def __call__(self, o):
        return self.rng.uniform(-1, 1, 5).astype(np.float32)
