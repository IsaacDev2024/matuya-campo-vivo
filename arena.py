import math
import numpy as np
from gymnasium.spaces import Box
from pettingzoo import ParallelEnv

NAMES = ["h0", "h1", "s0", "s1"]


class Arena(ParallelEnv):
    metadata = dict(name="refugio_v0", render_modes=[])
    render_mode = None

    def __init__(
        self,
        prep=60,
        horizon=400,
        *,
        scenario=None,
        physics=None,
        sensors=None,
        rules=None,
    ):
        if not 0 <= prep < horizon:
            raise ValueError("Se requiere 0 <= prep < horizon")
        self.prep, self.max_cycles = prep, horizon
        self.possible_agents = NAMES.copy()

        if scenario is None:
            from scenario import Map

            scenario = Map()
        if physics is None:
            from physics import Physics

            physics = Physics
        if sensors is None:
            from sensors import Sensors

            sensors = Sensors()
        if rules is None:
            from rules import Rules

            rules = Rules(prep)
        self.scenario, self.sensors, self.rules = scenario, sensors, rules
        self.layout = scenario.layout()
        self.engine = physics(self.layout)
        self.actions = {a: Box(-1.0, 1.0, (5,), np.float32) for a in NAMES}
        self.obs = {a: Box(-np.inf, np.inf, (sensors.size,), np.float32) for a in NAMES}

    def observation_space(self, agent):
        return self.obs[agent]

    def action_space(self, agent):
        return self.actions[agent]

    def reset(self, seed=None, options=None):
        rng = np.random.default_rng(seed)
        self.agents = NAMES.copy()
        self.t = 0
        self.yaw = np.array([0.0, 0.0, math.pi, math.pi])
        self.lock = [0] * 4
        self.held = [-1] * 4

        self.engine.reset(self.scenario.spawn(rng))
        return self.sensors.observe(self), {a: {} for a in NAMES}

    def step(self, actions):
        if not self.agents:
            raise RuntimeError("Llama reset() antes del siguiente episodio")
        u = np.array([actions[a] for a in NAMES], float)
        if u.shape != (4, 5) or not np.isfinite(u).all():
            raise ValueError("Se esperan cinco números finitos por agente")
        u = u.clip(-1, 1)
        preparing = self.rules.preparing(self.t)
        if preparing:
            u[2:] = 0
        self.yaw += u[:, 2] * 0.18

        self.rules.interact(self, u)
        self.engine.advance(self, u, preparing)
        self.t += 1
        obs = self.sensors.observe(self)
        rewards = self.rules.rewards(NAMES, preparing, self.sight)
        done = self.t >= self.max_cycles
        if done:
            self.agents = []
        return (
            obs,
            rewards,
            dict.fromkeys(NAMES, False),
            dict.fromkeys(NAMES, done),
            {a: {} for a in NAMES},
        )
