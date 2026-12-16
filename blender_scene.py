"""Ejecutar en Blender en segundo plano con -- entrada.json salida.blend."""

import bpy as b
from mathutils import Vector
import sys, json, math
from pathlib import Path

src, out = sys.argv[sys.argv.index("--") + 1 :]
data = json.loads(Path(src).read_text())
assert data["version"] == 1 and data["frames"] and b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
scene = b.context.scene
scene.frame_end = len(data["frames"])
scene.render.fps = round(1 / data["dt"])
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.render.resolution_x = 1200
scene.render.resolution_y = 900
scene.world = b.data.worlds.new("Estudio")
scene.world.color = (0.065, 0.09, 0.14)


def material(name, rgb, metal=0):
    m = b.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.metallic = metal
    m.roughness = 0.32
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb,1)
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = .32
    return m


navy = material("Grafito", (0.025, 0.045, 0.08), 0.32)
steel = material("Acero", (0.18, 0.27, 0.37), 0.3)
floor = material("Porcelana", (0.6, 0.69, 0.72))
gold = material("Ámbar", (0.99, 0.43, 0.045))
white = material("Óptica", (0.94, 1, 1))
teams = [
    material("Ocultos", (0.01, 0.63, 0.92)),
    material("Buscadores", (0.97, 0.08, 0.025)),
]


def finish(name, mat, parent=None):
    obj = b.context.object
    obj.name = name
    obj.data.materials.append(mat)
    obj.parent = parent
    return obj


def cube(name, xyz, dims, mat, parent=None, edge=0.04):
    b.ops.mesh.primitive_cube_add(size=1, location=xyz)
    o = finish(name, mat, parent)
    o.dimensions = dims
    b.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod = o.modifiers.new("Bisel", "BEVEL")
    mod.width = edge
    mod.segments = 3
    return o


cube("Base", (0, 0, -0.32), (18.8, 14.8, 0.55), navy, edge=0.18)
for i in range(9):
    for j in range(7):
        cube(
            "Baldosa",
            (2 * i - 8, 2 * j - 6, -0.05),
            (1.99, 1.99, 0.1),
            floor,
            edge=0.012,
        )
for x, y, z, w, d, h in data["layout"]["walls"]:
    cube("Muro", (x, y, z), (w, d, h), steel)
    cube("Remate", (x, y, z + h / 2), (w + 0.02, d + 0.02, 0.06), navy)
for x, y, k in data["layout"]["ramps"]:
    shape = b.data.meshes.new("Cuña")
    shape.from_pydata(
        [(a, c, z) for c in (-1, 1) for a, z in [(-1.6, 0), (1.6, 0), (1.6, 1.45)]],
        [],
        [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)],
    )
    o = b.data.objects.new("Rampa", shape)
    scene.collection.objects.link(o)
    o.location = (x, y, 0)
    o.rotation_euler.z = 0 if k > 0 else math.pi
    shape.materials.append(steel)
    for i in range(7):
        a = (i - 3) * 0.43
        cube(
            "Tracción", (a, 0, (a + 1.6) * 1.45 / 3.2), (0.08, 1.92, 0.045), floor, o
        ).rotation_euler.y = -math.atan(1.45 / 3.2)

for i, name in enumerate(data["agents"]):
    mat = teams[i // 2]
    b.ops.mesh.primitive_uv_sphere_add(radius=0.38)
    bot = finish(name, mat)
    b.ops.object.shade_smooth()
    cube("Visor", (0.295, 0, 0.055), (0.19, 0.57, 0.24), navy, bot, 0.09)
    for y in [-0.13, 0.13]:
        cube("Lente", (0.393, y, 0.06), (0.03, 0.074, 0.105), white, bot)
    b.ops.mesh.primitive_torus_add(
        major_radius=0.33, minor_radius=0.04, location=(0, 0, -0.18)
    )
    finish("Anillo", navy, bot)
    for n, f in enumerate(data["frames"], 1):
        bot.location = f["p"][i]
        bot.rotation_euler.z = f["yaw"][i]
        bot.keyframe_insert("location", frame=n)
        bot.keyframe_insert("rotation_euler", index=2, frame=n)

for i in range(len(data["frames"][0]["b"])):
    crate = cube("Caja", (0, 0, 0), (1.3, 1.3, 1.3), gold, edge=0.08)
    for x in [-0.43, 0.43]:
        cube("Banda", (x, 0, 0), (0.12, 1.33, 1.33), navy, crate)
    for n, f in enumerate(data["frames"], 1):
        crate.location = (*f["b"][i], 0.65)
        crate.keyframe_insert("location", frame=n)

for pos, power, size in [((-5, -6, 14), 2400, 7), ((6, 8, 11), 1700, 9)]:
    b.ops.object.light_add(type="AREA", location=pos)
    lamp = b.context.object
    lamp.data.energy = power
    lamp.data.size = size
    lamp.rotation_euler = (-Vector(pos)).to_track_quat("-Z", "Y").to_euler()
b.ops.object.camera_add(location=(9, -21, 24))
cam = scene.camera = b.context.object
cam.rotation_euler = (-cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.type = "ORTHO"
cam.data.ortho_scale = 27
scene.frame_set(1)
for area in b.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.shading.color_type = "MATERIAL"
b.ops.wm.save_as_mainfile(filepath=str(Path(out).resolve()))
scene.render.filepath = str(Path(out).resolve().with_suffix(".png"))
b.ops.render.render(write_still=True)
