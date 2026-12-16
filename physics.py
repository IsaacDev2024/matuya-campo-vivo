import math
import numpy as np
import mujoco as mj

MASK = np.array([1, 0, 0, 0, 0, 0], np.uint8)


def world(layout):
    xml = """<mujoco><option timestep=".01" integrator="implicitfast"/>
    <asset><mesh name="r" vertex="-1.6 -1 0 -1.6 1 0 1.6 -1 0 1.6 1 0 1.6 -1 1.45 1.6 1 1.45"/></asset>
    <worldbody><geom type="plane" size="10 8 .1"/>"""
    for x, y, z, w, d, h in layout["walls"]:
        xml += f'<geom type="box" pos="{x} {y} {z}" size="{w / 2} {d / 2} {h / 2}"/>'
    for x, y, k in layout["ramps"]:
        xml += f'<geom type="mesh" mesh="r" pos="{x} {y} 0" quat="{int(k > 0)} 0 0 {int(k < 0)}"/>'
    for i in range(8):
        actor = i < 4
        xml += f'<body pos="0 0 {0 if actor else 0.65}">'
        for axis in np.eye(3, dtype=int)[: 3 if actor else 2]:
            xml += f'<joint type="slide" axis="{" ".join(map(str, axis))}" damping="{6 if actor else 12}"/>'
        xml += (
            '<geom group="1" type="sphere" size=".38" mass="1" condim="1" priority="1"/>'
            if actor
            else '<geom type="box" size=".65 .65 .65" mass="2"/>'
        )
        xml += "</body>"
    return mj.MjModel.from_xml_string(xml + "</worldbody></mujoco>")


class Physics:
    def __init__(self, layout):
        self.model = world(layout)
        self.data = mj.MjData(self.model)

    def reset(self, starts):
        mj.mj_resetData(self.model, self.data)
        self.p = self.data.qpos[:12].reshape(4, 3)
        self.v = self.data.qvel[:12].reshape(4, 3)
        self.b = self.data.qpos[12:].reshape(4, 2)
        self.p[:, 2] = 0.38
        self.p[:, :2], self.b[:] = starts[:4], starts[4:]
        mj.mj_forward(self.model, self.data)

    def ray(self, i, direction):
        hit = np.array([-1], np.int32)
        dist = mj.mj_ray(
            self.model, self.data, self.p[i], direction, MASK, True, -1, hit
        )
        return (dist if dist >= 0 else 30.0), int(hit[0]) - (self.model.ngeom - 4)

    def advance(self, state, u, preparing):
        frozen = (
            np.repeat([False] * 2 + [preparing] * 2, 3).tolist()
            + np.repeat(np.array(state.lock) != 0, 2).tolist()
        )
        fixed = self.data.qpos[frozen].copy()
        force = self.data.qfrc_applied
        for _ in range(5):
            force[:] = 0
            f = force[:12].reshape(4, 3)
            f[:, :2] = (
                20
                * u[:, :2]
                / np.maximum(1, np.linalg.norm(u[:, :2], axis=1, keepdims=True))
            )
            for i, j in enumerate(state.held):
                if j >= 0:
                    goal = self.p[i, :2] + 1.2 * np.array(
                        [math.cos(state.yaw[i]), math.sin(state.yaw[i])]
                    )
                    pull = np.clip(55 * (goal - self.b[j]), -22, 22)
                    force[12 + 2 * j : 14 + 2 * j] = pull
                    f[i, :2] -= pull
            mj.mj_step(self.model, self.data)
            self.data.qpos[frozen] = fixed
            self.data.qvel[frozen] = 0
        mj.mj_forward(self.model, self.data)
