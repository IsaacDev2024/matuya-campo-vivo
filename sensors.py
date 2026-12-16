import math
import numpy as np


class Sensors:
    size = 50

    def observe(self, state):
        result = {}
        state.sight = []
        state.near = [[] for _ in state.possible_agents]
        for i, a in enumerate(state.possible_agents):
            c, s = math.cos(state.yaw[i]), math.sin(state.yaw[i])
            forward = np.array([c, s])
            row = [
                *state.engine.v[i],
                state.engine.p[i, 2],
                c,
                s,
                float(state.rules.preparing(state.t)),
                state.t / state.max_cycles,
            ]
            for angle in state.yaw[i] + np.arange(8) * math.pi / 4:
                row.append(
                    min(
                        12,
                        state.engine.ray(
                            i, np.array([math.cos(angle), math.sin(angle), 0.0])
                        )[0],
                    )
                )
            for j, p in enumerate(state.engine.p):
                if i == j:
                    continue
                d = p - state.engine.p[i]
                r = np.linalg.norm(d)
                visible = (
                    0 < r <= 12
                    and d[:2] @ forward >= 0.5 * np.linalg.norm(d[:2])
                    and state.engine.ray(i, d / r)[0] >= r
                )
                row.extend([1, *d] if visible else [0] * 4)
                if i >= 2 and j < 2 and visible and not state.rules.preparing(state.t):
                    state.sight.append([i, j])
            for j, b in enumerate(state.engine.b):
                d = np.r_[b, 0.65] - state.engine.p[i]
                r = np.linalg.norm(d)
                hit = state.engine.ray(i, d / max(r, 1e-8))[1] == j
                if hit and r < 1.65:
                    state.near[i].append((r, j))
                seen = (
                    hit
                    and r <= 12
                    and (r < 1.65 or d[:2] @ forward >= 0.5 * np.linalg.norm(d[:2]))
                )
                row.extend(
                    [1, *d[:2], state.lock[j], int(state.held[i] == j)]
                    if seen
                    else [0] * 5
                )
            row.extend([int(i < 2), i % 2])
            result[a] = np.array(row, np.float32)
        return result
