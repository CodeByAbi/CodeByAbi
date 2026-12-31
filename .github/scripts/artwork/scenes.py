"""Blender scenes behind the hero and the four project plates.

One family of objects, and each shape always means the same thing:

    cube = data    ring = retrieval    sphere = model
    dark frame = the service around it    green = passed evaluation

Every scene uses the same camera angle, lights and matte ceramic materials. The
floor is a shadow catcher, so renders are transparent PNGs that plates.py lays
over flat linework drawn with the same projection.

    pip install bpy==5.3.1 fonttools brotli
    python scenes.py <hero|demolabs|waste|sentiment|rainfall> [--draft]
    python scenes.py hero --frames 0:80
"""
import argparse
import math
import os
from pathlib import Path

import bpy
from mathutils import Euler, Matrix, Vector

from design import (COBALT, DAY0, DAYS, ELEVATION, F1, F1_BASE, F1_GRID, F1_SCALE, GREEN, HERO_FPS, HERO_SECONDS, INK,
                    OCHRE, VERMILION, VIEWS, floor)

CACHE = Path(os.environ.get("ARTWORK_CACHE", Path(__file__).with_name(".cache")))
CERAMIC = "#F1EFE7"  # unglazed white, a touch lighter than the paper


# ------------------------------------------------------------- materials

def _linear(hex_colour):
    c = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]


def material(colour):
    name = colour
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"].inputs
    p["Base Color"].default_value = _linear(colour)
    p["Roughness"].default_value = 0.42
    p["Specular IOR Level"].default_value = 0.35
    return m


# --------------------------------------------------------------- objects

def _finish(obj, colour, bevel=0.0, smooth=False):
    obj.data.materials.append(material(colour))
    if bevel:
        b = obj.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, 4, "ANGLE"
        smooth = True
    if smooth:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
    return obj


def box(at, size, colour, bevel=0.035, turn=0.0):
    """Box standing on `at` (its bottom centre)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(at[0], at[1], at[2] + size[2] / 2))
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler.z = turn
    return _finish(o, colour, bevel)


def cylinder(at, r, h, colour, bevel=0.03):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=128, location=(at[0], at[1], at[2] + h / 2))
    return _finish(bpy.context.object, colour, bevel)


def sphere(centre, r, colour):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=centre, segments=96, ring_count=48)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material(colour))
    return o


def ring(centre, r, tube, colour, tilt=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=tube, major_segments=192, minor_segments=40,
                                     location=centre, rotation=tilt)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material(colour))
    return o


def rod(a, b, r, colour):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=24, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
    o.data.materials.append(material(colour))
    return o


def portal(at, w, h, t, colour):
    """Open upright frame in the x-z plane; members butt so no faces overlap."""
    for dx in (-(w - t) / 2, (w - t) / 2):
        box((at[0] + dx, at[1], at[2]), (t, t, h), colour, 0.012)
    for z in (0, h - t):
        box((at[0], at[1], at[2] + z), (w - 2 * t, t, t), colour, 0.012)


def extrude(outline, at, depth, colour, bevel=0.03, turn=0.0):
    """Upright plate: a 2D outline (x, z) given thickness, standing on `at`."""
    n = len(outline)
    verts = [(x, -depth / 2, z) for x, z in outline] + [(x, depth / 2, z) for x, z in outline]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    faces += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    mesh = bpy.data.meshes.new("plate")
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    o = bpy.data.objects.new("plate", mesh)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.location, o.rotation_euler.z = at, turn
    return _finish(o, colour, bevel)


def rounded(w, h, r, steps=10):
    pts = []
    for cx, cz, a0 in ((w / 2 - r, r, -90), (w / 2 - r, h - r, 0), (-w / 2 + r, h - r, 90), (-w / 2 + r, r, 180)):
        for i in range(steps + 1):
            a = math.radians(a0 + 90 * i / steps)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


# ----------------------------------------------------------------- stage

def stage(width, height, span, centre, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.02
    s.cycles.use_denoising = True
    s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces = 6, 3, 2
    s.cycles.seed = 7
    s.render.film_transparent = True
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = width, height, 100
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = "Standard"

    world = bpy.data.worlds.new("studio")
    s.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"].inputs
    bg["Color"].default_value = _linear("#FFFDF8")
    bg["Strength"].default_value = 0.55

    target = Vector((0, 0, 0.8))
    for at, size, watts in (((-14.5, -11.0, 20.0), 7.5, 5400),  # key: upper left, soft-edged
                            ((15.0, -6.0, 8.0), 12.0, 520)):    # fill: low right
        light = bpy.data.lights.new("softbox", "AREA")
        light.size, light.energy, light.color = size, watts, (1.0, 0.97, 0.92)
        o = bpy.data.objects.new("softbox", light)
        o.location = at
        o.rotation_euler = (target - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        s.collection.objects.link(o)

    bpy.ops.mesh.primitive_plane_add(size=120)
    bpy.context.object.is_shadow_catcher = True

    cam = bpy.data.cameras.new("camera")
    cam.type, cam.ortho_scale = "ORTHO", span * max(1, height / width)
    cam.clip_end = 200
    o = bpy.data.objects.new("camera", cam)
    right = Vector((1, 1, 0)).normalized()
    away = Vector((-1, 1, 0)).normalized() * math.cos(ELEVATION) + Vector((0, 0, -math.sin(ELEVATION)))
    up = right.cross(away)
    o.matrix_world = Matrix.Translation(right * centre[0] + up * centre[1] - away * 40) @ \
        Matrix((right, up, -away)).transposed().to_4x4()
    s.collection.objects.link(o)
    s.camera = o


def blend(with_path, without_path, amount):
    import numpy as np
    from PIL import Image
    a, b = (np.asarray(Image.open(p).convert("RGBA")).astype(float) / 255 for p in (with_path, without_path))
    for i in (a, b):
        i[..., :3] *= i[..., 3:]
    m = a * amount + b * (1 - amount)
    m[..., :3] /= np.maximum(m[..., 3:], 1e-6)
    Image.fromarray((m.clip(0, 1) * 255).round().astype("uint8"), "RGBA").save(with_path)


def ease(t, start, length):
    """0 to 1, fast in and long settle (quintic out)."""
    x = min(1.0, max(0.0, (t - start) / length))
    return 1 - (1 - x) ** 5


# ------------------------------------------------------------------ hero

class Hero:
    """The sculpture is the pipeline: data, retrieval, model, service, evaluation."""

    MODEL = floor(0.35, 0.15, 2.38)
    TILT = Euler((math.radians(-24), math.radians(27), 0))

    def __init__(self):
        self.moves = []
        c = self.MODEL
        # Service: a dark frame that carries everything else.
        self.plinth = box((c[0], c[1], 0), (2.5, 2.5, 0.34), INK, 0.05)
        self.column = cylinder((c[0], c[1], 0.34), 0.62, 0.86, CERAMIC, 0.05)
        # Model
        self.model = sphere(c, 1.2, VERMILION)
        # Retrieval, with the documents it found riding on the ring
        self.orbit = ring(c, 2.12, 0.13, COBALT)
        self.thin = ring(c, 2.62, 0.028, INK)
        self.nodes = [(sphere(c, r, col), radius, angle) for r, col, radius, angle in (
            (0.27, OCHRE, 2.12, 205), (0.19, CERAMIC, 2.12, 262), (0.15, INK, 2.62, 38), (0.22, GREEN, 2.62, 318))]
        # Data: a lattice of equal chunks, some still arriving
        self.cubes = []
        step, origin = 0.56, floor(-2.65, -0.95)
        gaps = {(2, 2, 1), (2, 2, 2), (1, 2, 2), (2, 1, 2), (0, 2, 2)}
        accents = {(2, 0, 2): VERMILION, (0, 0, 1): INK, (1, 2, 1): CERAMIC, (2, 1, 0): CERAMIC}
        for z in range(3):
            for i in range(3):
                for j in range(3):
                    if (i, j, z) in gaps:
                        continue
                    at = (origin[0] + (i - 1) * step, origin[1] - (j - 1) * step, z * step)
                    o = box(at, (0.5, 0.5, 0.5), accents.get((i, j, z), OCHRE), 0.045)
                    self.cubes.append((o, o.location.copy(), z * 9 + i * 3 + j))
        loose = floor(-1.38, -2.05)
        o = box(loose, (0.5, 0.5, 0.5), OCHRE, 0.045, turn=math.radians(18))
        self.cubes.append((o, o.location.copy(), 27))
        # Evaluation: one passes, the rest are still being measured
        self.gauges = []
        for k, (h, col) in enumerate(((0.55, CERAMIC), (1.0, CERAMIC), (1.55, GREEN))):
            at = floor(2.35 + k * 0.6, -1.35 + k * 0.06)
            self.gauges.append((cylinder(at, 0.2, h, col, 0.035), h))
        # The rest of the service: an open frame with two nodes on the line
        a, b, top = (c[0] - 1.95, c[1] + 2.45), (c[0] + 1.8, c[1] + 2.45), 4.3
        self.frame = [box((*a, 0), (0.17, 0.17, top), INK, 0.02), box((*b, 0), (0.17, 0.17, top), INK, 0.02)]
        self.beam = box(((a[0] + b[0]) / 2, a[1], top + 0.004), (b[0] - a[0] + 0.17, 0.17, 0.17), INK, 0.02)
        self.hung = [(rod((x, a[1], top), (x, a[1], z), 0.018, INK), sphere((x, a[1], z), r, col), top, z)
                     for x, z, r, col in ((b[0] - 0.62, 3.0, 0.3, CERAMIC), (b[0] - 1.35, 3.72, 0.2, OCHRE))]

    def pose(self, t):
        """Place every object for time t in seconds; t >= HERO_SECONDS is the final state."""
        grow = lambda o, k: setattr(o, "scale", (max(k, 1e-4),) * 3) or setattr(o, "hide_render", k < 0.004)
        k = ease(t, 0.0, 1.5)
        self.plinth.scale = (k or 1e-4, k or 1e-4, 1)
        self.plinth.hide_render = k < 0.01
        k = ease(t, 0.35, 1.4)
        self.column.scale.z = max(k, 1e-3)
        self.column.location.z = 0.34 + 0.43 * k
        self.column.hide_render = k < 0.02
        k = ease(t, 0.6, 1.9)
        grow(self.model, k)
        self.model.location = Vector(self.MODEL) + Vector((0, 0, 1.5 * (1 - k)))
        for o, start, turn in ((self.orbit, 0.9, 1.5), (self.thin, 1.15, -1.2)):
            k = ease(t, start, 2.4)
            grow(o, k)
            o.rotation_euler = Euler((self.TILT.x + turn * (1 - k), self.TILT.y - turn * 0.7 * (1 - k), 0))
        for n, (o, radius, angle) in enumerate(self.nodes):
            k = ease(t, 1.1 + 0.09 * n, 2.3)
            grow(o, k)
            host = self.orbit if radius < 2.3 else self.thin
            a = math.radians(angle - 170 * (1 - k))
            o.location = Vector(self.MODEL) + host.rotation_euler.to_matrix() @ Vector(
                (radius * math.cos(a), radius * math.sin(a), 0)) * max(ease(t, 0.9, 2.4), 0.01)
        for o, home, order in self.cubes:
            k = ease(t, 0.25 + order * 0.045, 1.35)
            grow(o, min(1, k * 1.15))
            slide = Vector(((-1.6, 0, 0), (0, -1.6, 0), (0, 0, 1.6))[order % 3])
            o.location = home + slide * (1 - k)
        for n, (o, h) in enumerate(self.gauges):
            k = ease(t, 1.5 + 0.16 * n, 1.7)
            o.scale.z = max(k, 1e-3)
            o.location.z = h / 2 * k
            o.hide_render = k < 0.02
        for n, o in enumerate(self.frame):
            k = ease(t, 0.3 + 0.15 * n, 1.6)
            o.scale.z, o.location.z = max(k, 1e-3), 2.15 * k
            o.hide_render = k < 0.02
        k = ease(t, 1.0, 1.5)
        self.beam.scale.x, self.beam.hide_render = max(k, 1e-3), k < 0.02
        for n, (line, node, top, z) in enumerate(self.hung):
            k = ease(t, 1.7 + 0.15 * n, 1.6)
            line.scale.z, line.location.z = max(k, 1e-3), top - (top - z) / 2 * k
            node.location.z = top - (top - z) * k
            grow(node, k)
            line.hide_render = k < 0.02


# -------------------------------------------------------------- projects

def page(at, w, h, colour, lines=0, turn=0.0):
    """A document: thin rounded slab with a few raised lines of text."""
    extrude(rounded(w, h, 0.1), at, 0.12, colour, 0.02, turn)
    for i in range(lines):
        length = w * (0.62 if i < lines - 1 else 0.36)
        box((at[0] - w * 0.31 + length / 2, at[1] - 0.075, at[2] + h * 0.76 - i * 0.26), (length, 0.03, 0.07), INK, 0.008)


def bubble(at, w, h, colour, lines=2):
    """A message: rounded slab with a tail."""
    pts = rounded(w, h, 0.24)
    pts = [(x, z + 0.34) for x, z in pts]
    tail = [(-w * 0.30, 0.34), (-w * 0.30, 0.0), (-w * 0.08, 0.34)]
    # The outline runs anticlockwise from the bottom right, so the tail closes it.
    extrude(pts + tail, at, 0.2, colour, 0.03)
    for i in range(lines):
        length = w * (0.64 if i < lines - 1 else 0.4)
        box((at[0] - w * 0.32 + length / 2, at[1] - 0.115, at[2] + 0.34 + h * 0.62 - i * 0.3), (length, 0.03, 0.09),
            CERAMIC if colour in (INK, VERMILION) else INK, 0.01)


def demolabs():
    """Queue, then vector search or Text-to-SQL, then the model, then an answer or a chart."""
    # Queue: jobs waiting on a rail
    box(floor(-5.0, 0), (3.1, 0.92, 0.18), INK, 0.03, turn=math.radians(45))
    for i in range(4):
        box(floor(-6.08 + i * 0.72, 0, 0.18), (0.56, 0.56, 0.56), VERMILION if i == 3 else CERAMIC, 0.05,
            turn=math.radians(45))
    # Documents on a shelf, one of them found by the ring
    for i in range(5):
        x, y, _ = floor(-2.1, 2.15)
        y += i * 0.62
        box((x, y, 0), (1.5, 0.34, 0.26), INK, 0.02)
        page((x, y, 0.26), 1.35, 1.8, CERAMIC, 4 if i == 0 else 0)
    x, y, _ = floor(-2.1, 2.15)
    ring((x, y, 1.27), 1.2, 0.085, COBALT, (math.radians(90), 0, 0))
    # Database: three platters, one table read
    d = floor(-1.6, -2.6)
    for i, colour in enumerate((INK, CERAMIC, VERMILION)):
        cylinder((d[0], d[1], i * 0.52), 1.0, 0.44, colour, 0.05)
    # Model
    m = floor(2.35, -0.1)
    box((m[0], m[1], 0), (2.1, 2.1, 0.3), INK, 0.05)
    cylinder((m[0], m[1], 0.3), 0.5, 0.45, CERAMIC, 0.04)
    sphere((m[0], m[1], 1.85), 1.15, VERMILION)
    ring((m[0], m[1], 1.85), 1.62, 0.026, INK, (math.radians(-22), math.radians(24), 0))
    # Output: text or a chart
    bubble(floor(5.55, 1.9), 2.1, 1.25, INK, 3)
    for i, h in enumerate((0.6, 1.05, 0.8, 1.55)):
        x, y, _ = floor(5.45, -1.55)
        box((x + (i - 1.5) * 0.5, y, 0), (0.4, 0.4, h), VERMILION if i == 3 else CERAMIC, 0.03)


def waste():
    """An image, five folds that each train a model, and three classes."""
    # Camera frame with the item to classify
    f = floor(-5.35, -0.1)
    portal(f, 2.7, 2.75, 0.13, INK)
    cylinder((f[0], f[1], 0.13), 0.44, 1.1, GREEN, 0.07)
    cylinder((f[0], f[1], 1.21), 0.2, 0.42, GREEN, 0.05)
    cylinder((f[0], f[1], 1.61), 0.24, 0.2, CERAMIC, 0.04)
    # Five folds: the green block is held out, the model sits on top
    g = floor(-0.75, 0.1)
    for k in range(5):
        x = g[0] + (k - 2) * 0.88
        y = g[1] + (k - 2) * 0.34
        for z in range(5):
            box((x, y, z * 0.5), (0.62, 0.62, 0.45), GREEN if z == k else CERAMIC, 0.04)
        sphere((x, y, 2.5 + 0.27), 0.27, INK)

    # Three classes
    def tray(at, colour):
        w, h, t = 1.5, 0.95, 0.1
        for dx in (-(w - t) / 2, (w - t) / 2):
            box((at[0] + dx, at[1], at[2]), (t, w, h), colour, 0.012)
        for dy in (-(w - t) / 2, (w - t) / 2):
            box((at[0], at[1] + dy, at[2]), (w - 2 * t, t, h), colour, 0.0)
        box((at[0], at[1], at[2]), (w - 2 * t, w - 2 * t, t), colour, 0.0)

    b1, b2, b3 = floor(3.35, 2.45), floor(5.75, 0.05), floor(3.35, -2.35)
    tray(b1, GREEN), tray(b2, INK), tray(b3, OCHRE)
    for dx, dy, h, c in ((-0.32, 0.3, 1.45, CERAMIC), (0.3, 0.28, 1.2, GREEN), (0.28, -0.3, 1.3, CERAMIC),
                         (-0.3, -0.3, 1.1, COBALT)):
        cylinder((b1[0] + dx, b1[1] + dy, 0.1), 0.24, h, c, 0.05)
    for dx, dy, z, turn in ((-0.28, 0.25, 0.72, 10), (0.3, -0.22, 0.86, -14)):
        o = (b2[0] + dx, b2[1] + dy, z)
        box(o, (0.62, 0.62, 0.16), COBALT, 0.02, math.radians(turn))
        box((o[0], o[1], o[2] + 0.165), (0.3, 0.3, 0.08), CERAMIC, 0.015, math.radians(turn))
    for dx, dy, z, r, c in ((-0.33, 0.3, 0.9, 0.34, VERMILION), (0.33, 0.32, 0.88, 0.32, GREEN),
                            (0.3, -0.32, 0.92, 0.35, OCHRE), (-0.33, -0.33, 0.86, 0.3, VERMILION),
                            (0, 0, 1.28, 0.3, GREEN)):
        sphere((b3[0] + dx, b3[1] + dy, z), r, c)


def sentiment():
    """Reviews pass six cleaning gates into a two by two comparison."""
    bubble(floor(-6.1, 2.2), 2.1, 1.25, CERAMIC, 2)
    bubble(floor(-6.2, 0.0), 1.8, 1.05, INK, 2)
    bubble(floor(-5.1, -1.9), 2.0, 1.15, OCHRE, 2)
    # Gates shrink as noise is removed
    for i in range(6):
        w = 2.7 - i * 0.26
        portal(floor(-3.0 + i * 0.86, 0.05), w, w, 0.13, OCHRE if i == 5 else INK)
    c = floor(*F1_GRID)
    box((c[0], c[1], 0), (3.5, 3.5, 0.16), INK, 0.03)
    for key, (f1, dx, dy) in F1.items():
        box((c[0] + dx, c[1] + dy, 0.16), (1.14, 1.14, (f1 - F1_BASE) * F1_SCALE),
            OCHRE if key == "tfidf_nb" else CERAMIC, 0.045)


def rainfall():
    """Ten years of station days feed a 16-8-2 network that predicts tomorrow."""
    # Cloud and rain
    c = floor(-4.85, 2.0)
    for dx, dy, dz, r in ((0, 0, 0, 0.95), (-1.0, -0.1, -0.2, 0.7), (1.05, 0.1, -0.18, 0.76),
                          (0.35, -0.6, -0.28, 0.66), (-0.5, -0.58, -0.34, 0.6)):
        sphere((c[0] + dx, c[1] + dy, 2.6 + dz), r, CERAMIC)
    for i, dx in enumerate((-1.15, -0.75, -0.35, 0.05, 0.45, 0.85, 1.25)):
        z = 1.6 - (i * 0.47) % 0.9
        rod((c[0] + dx, c[1] - 0.3, z), (c[0] + dx, c[1] - 0.3, z - 0.62), 0.05, COBALT)
    # One column per day, wet days in cobalt; the last one is what the model has to call
    for i, h in enumerate(DAYS):
        cylinder(floor(DAY0 + i * 0.86, -2.55), 0.3, h, COBALT if h > 0.9 else CERAMIC, 0.05)
    ghost = cylinder(floor(DAY0 + 12 * 0.86, -2.55), 0.36, 1.55, COBALT, 0.05)
    # The network at its real size: 16, 8 and 2 units
    for u, cols, r in ((0.15, 4, 0.2), (2.75, 2, 0.24)):
        p = floor(u, 1.35)
        for i in range(4):
            for j in range(cols):
                sphere((p[0] + (j - (cols - 1) / 2) * 0.66, p[1], 0.3 + i * 0.66), r, INK)
    p = floor(5.35, 1.35)
    for dx, colour in ((0.85, COBALT), (-0.85, CERAMIC)):
        cylinder((p[0] + dx, p[1], 0), 0.36, 0.5, INK, 0.03)
        sphere((p[0] + dx, p[1], 0.5 + 0.56), 0.58, colour)
    return [ghost]


BUILD = {"demolabs": demolabs, "waste": waste, "sentiment": sentiment, "rainfall": rainfall}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scene", choices=VIEWS)
    ap.add_argument("--draft", action="store_true", help="half size, few samples")
    ap.add_argument("--frames", help="hero only: first:last frame of the formation")
    a = ap.parse_args()
    view = VIEWS[a.scene]
    k = 0.6 if a.draft else 1
    out = CACHE / a.scene
    out.mkdir(parents=True, exist_ok=True)
    still_scale = 1 if a.frames or a.draft else 2 if a.scene == "hero" else 1
    stage(round(view["width"] * k * still_scale), round(view["height"] * k * still_scale),
          view["span"], view["centre"], 16 if a.draft else 24 if a.frames else 96)
    ghosts = []
    if a.scene == "hero":
        hero = Hero()
        if a.frames:
            first, last = map(int, a.frames.split(":"))
            todo = [(i / HERO_FPS, out / f"frame-{i:03d}.png") for i in range(first, last)]
        else:
            todo = [(HERO_SECONDS + 9, out / ("draft.png" if a.draft else "still.png"))]
    else:
        ghosts = BUILD[a.scene]() or []
        todo = [(None, out / ("draft.png" if a.draft else "still.png"))]
    for t, path in todo:
        if t is not None:
            hero.pose(t)
        bpy.context.scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
    if ghosts:
        # Translucent objects are a blend of two clean renders, which avoids grain.
        for o in ghosts:
            o.hide_render = True
        bpy.context.scene.render.filepath = str(path.with_name("without.png"))
        bpy.ops.render.render(write_still=True)
        blend(path, path.with_name("without.png"), 0.5)


if __name__ == "__main__":
    main()
