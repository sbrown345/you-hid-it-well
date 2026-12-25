"""Models a world in Blender and photographs every face, sprite and floor of it straight on, with each light kept apart.

blender -b --factory-startup --python art/render.py -- WORLD pictures SHARD SHARDS [NAME...]
blender -b --factory-startup --python art/render.py -- WORLD far
blender -b --factory-startup --python art/render.py -- WORLD still X,Y,Z,HEADING,TILT NAME [day|gold|night]
blender -b --factory-startup --python art/render.py -- WORLD map TILT
blender -b --factory-startup --python art/render.py -- WORLD save

`pictures` writes out/WORLD/raw/NAME.exr and skips what is there already, `far` writes out/WORLD/far.exr. `map` is the
whole world from above, tipped back by so many degrees, for art/maps.py to write on: out/WORLD/map.png.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit as K
import plan as T

SUPER = 3


def straight_on(cam, o, u, v, reach):
    o, u, v = Vector(o), Vector(u), Vector(v)
    right, up = u.normalized(), -v.normalized()
    out = right.cross(up)
    cam.matrix_world = K.Move(o + u / 2 + v / 2 + out * (reach[0] + 0.05)) @ Matrix((right, up, out)).transposed().to_4x4()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(u.length, v.length)
    cam.data.clip_start, cam.data.clip_end = 0.05, 0.05 + reach[0] + reach[1]


def pictures(world, shard, shards, only):
    K.build(world)
    scene, cam = K.cycles(48)
    K.light_up(scene, world)
    K.layered(scene)
    folder = T.OUT / world.name / "raw"
    folder.mkdir(parents=True, exist_ok=True)
    solid = [(name, obj) for name, objs in K.PARTS.items() for obj in objs]
    for n, job in enumerate(json.loads((T.OUT / world.name / "faces.json").read_text())):
        path = folder / f"{job['name']}.exr"
        if n % shards != shard or (only and job["name"] not in only) or (not only and path.exists()):
            continue
        for name, obj in solid:
            obj.visible_camera = name in job["part"] if isinstance(job["part"], list) else name == job["part"]
        straight_on(cam, job["o"], job["u"], job["v"], job["reach"])
        by = job.get("super", SUPER)
        # A picture fits its longer side to the camera, so the shorter one needs square pixels to come out whole.
        wide, tall = (n * by for n in job["size"])
        across, down = Vector(job["u"]).length / wide, Vector(job["v"]).length / tall
        scene.render.resolution_x, scene.render.resolution_y = wide, tall
        scene.render.pixel_aspect_x, scene.render.pixel_aspect_y = (across / down, 1) if across > down else (1, down / across)
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.ortho_scale = Vector(job["u"]).length
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)


def far(world):
    K.empty(world)
    world.far()
    scene, cam = K.cycles(96)
    K.light_up(scene, world)
    K.layered(scene)
    c = cam.data
    c.type, c.panorama_type = "PANO", "CENTRAL_CYLINDRICAL"
    c.clip_end = 5000
    c.central_cylindrical_range_u_min, c.central_cylindrical_range_u_max = -math.pi, math.pi
    c.central_cylindrical_range_v_min, c.central_cylindrical_range_v_max = -T.FAR_BELOW / T.FAR_FOCAL, T.FAR_ABOVE / T.FAR_FOCAL
    c.central_cylindrical_radius = 1.0
    cam.matrix_world = K.Move((0, 0, T.EYE)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    scene.render.resolution_x, scene.render.resolution_y = T.FAR_AROUND * 2, (T.FAR_ABOVE + T.FAR_BELOW) * 2
    scene.render.filepath = str(T.OUT / world.name / "far.exr")
    bpy.ops.render.render(write_still=True)


def still(world, where, name, hour="day"):
    K.build(world)
    scene, cam = K.cycles(96)
    K.light_up(scene, world)
    for obj in bpy.data.objects:
        if obj.type == "LIGHT":
            group = obj.lightgroup
            obj.hide_render = group == "evening" if hour == "day" else group == "morning" if hour == "gold" else group != "lamps"
    colour = {"day": (0.42, 0.6, 1.0, 1), "gold": (0.4, 0.38, 0.55, 1), "night": (0.05, 0.07, 0.18, 1)}[hour]
    next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = colour
    scene.cycles.use_denoising = True
    x, y, z, heading, tilt = map(float, where.split(","))
    cam.matrix_world = K.Move((x, y, z)) @ K.spin(-heading) @ K.spin(90 + tilt, "X")
    cam.data.sensor_width, cam.data.lens = 36, T.FOCAL / T.SCREEN * 36
    scene.render.resolution_x = scene.render.resolution_y = 932
    scene.render.filepath = str(T.OUT / world.name / f"{name}.png")
    bpy.ops.render.render(write_still=True)


MAP_PIXELS = 1800


def overview(world, tilt, pixels):
    K.build(world)
    scene, cam = K.cycles(128)
    K.light_up(scene, world)
    for obj in bpy.data.objects:
        if obj.type == "LIGHT":
            obj.hide_render = obj.lightgroup == "evening"
    next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.42, 0.55, 0.85, 1)
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    cam.data.type, cam.data.ortho_scale = "ORTHO", 2 * world.half
    cam.data.clip_end = 1000
    cam.matrix_world = K.spin(tilt, "X") @ K.Move((0, 0, 300))
    scene.render.resolution_x = scene.render.resolution_y = pixels
    scene.render.filepath = str(T.OUT / world.name / "map.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    name, mode, *rest = sys.argv[sys.argv.index("--") + 1:]
    world = T.load(name)
    if mode == "pictures":
        pictures(world, int(rest[0]), int(rest[1]), rest[2:])
    elif mode == "far":
        far(world)
    elif mode == "still":
        still(world, *rest)
    elif mode == "map":
        overview(world, float(rest[0]), int(rest[1]) if rest[1:] else MAP_PIXELS)
    elif mode == "save":
        K.build(world)
        K.light_up(K.cycles(128)[0], world)
        bpy.ops.wm.save_as_mainfile(filepath=str(T.OUT / name / f"{name}.blend"))
