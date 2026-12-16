import unittest
import numpy as np
from pettingzoo.test import parallel_api_test
from arena import Arena
from experiment import run, snapshot
from rules import Rules
from scenario import Map
from policies import Random


class Tests(unittest.TestCase):
    def test_api(self):
        parallel_api_test(Arena(), num_cycles=100)

    def test_replay(self):
        a = run(5)
        self.assertEqual(a, run(5))
        self.assertEqual(a["metrics"]["returns"]["s0"], 2 * a["metrics"]["seen"] - 340)
        self.assertEqual(len(a["frames"]), 401)
        self.assertEqual(a["frames"][0]["lock"], [0] * 4)

    def test_preparation(self):
        e = Arena(prep=2, horizon=3)
        e.reset(seed=2)
        p = e.engine.p.copy()
        u = {a: np.ones(5) for a in e.agents}
        for _ in range(2):
            _, r, _, _, _ = e.step(u)
            np.testing.assert_array_equal(e.engine.p[2:], p[2:])
            self.assertFalse(any(r.values()))
        _, r, _, truncated, _ = e.step(u)
        self.assertTrue(all(truncated.values()))
        self.assertEqual(abs(r["h0"]), 1)

    def test_occlusion(self):
        class Stage(Map):
            def spawn(self, rng):
                p = super().spawn(rng)
                p[0] = [-2, 0]
                p[2] = [2, 0]
                return p

        class Empty(Stage):
            def layout(self):
                return dict(walls=[], ramps=[])

        for stage, visible in [(Stage(), False), (Empty(), True)]:
            e = Arena(prep=0, scenario=stage)
            e.reset(seed=9)
            self.assertEqual([2, 0] in e.sight, visible)

    def test_tool(self):
        class Stage(Map):
            def spawn(self, rng):
                p = super().spawn(rng)
                p[0] = [-3, -2]
                p[4] = [-1.8, -2]
                return p

        e = Arena(scenario=Stage())
        e.reset(seed=2)
        before = snapshot(e)
        u = {a: np.zeros(5) for a in e.agents}
        u["h0"][4] = 1
        e.step(u)
        self.assertEqual(e.lock[0], 1)
        self.assertEqual(before["lock"][0], 0)
        u["h0"][3:] = [1, -1]
        e.step(u)
        self.assertEqual(e.held[0], 0)
        self.assertEqual(e.lock[0], 0)

    def test_injection(self):
        class Stub:
            def __init__(self, layout):
                pass

            def reset(self, starts):
                self.n = 0

            def advance(self, state, u, preparing):
                self.n += 1

        class Clock:
            size = 1

            def observe(self, state):
                state.sight = []
                state.near = [[] for _ in state.agents]
                return {a: np.array([state.engine.n], np.float32) for a in state.agents}

        class Constant(Rules):
            def rewards(self, names, preparing, sight):
                return dict.fromkeys(names, 2)

        e = Arena(physics=Stub, sensors=Clock(), rules=Constant(0), prep=0, horizon=3)
        d = run(8, dict.fromkeys(e.possible_agents, Random), env=e, capture=None)
        self.assertEqual(d["metrics"]["returns"]["h0"], 6)
        self.assertEqual(e.engine.n, 3)


if __name__ == "__main__":
    unittest.main()
