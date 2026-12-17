"""Render front / side / head close-up (+ wireframe overlay) of mesh objects
from a .blend file, side by side, for visual QA. Read-only: never saves.

Usage:
    python tools/blender/render_preview.py --input file.blend --objects A B C \
        --out preview.png [--views front head side gta] [--include-hidden]
"""

import argparse
import math
import os
import sys
import tempfile

import bpy
import numpy as np


def fail(msg):
    print(f"[render_preview] ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


VIEWS = {  # name: (camera location offset, rotation, ortho scale factor, z focus as fraction of height)
    "front": ((0, -6, 0), (math.pi / 2, 0, 0), 1.08, 0.5),
    "side": ((6, 0, 0), (math.pi / 2, 0, math.pi / 2), 1.08, 0.5),
    "back": ((0, 6, 0), (math.pi / 2, 0, math.pi), 1.08, 0.5),
    "head": ((0, -6, 0), (math.pi / 2, 0, 0), 0.18, 0.93),
    "gta": ((0, -3.2, 6.0), (math.radians(28), 0, 0), 1.0, 0.5),
}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--objects", nargs="+", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--views", nargs="+", default=["front", "head"])
    p.add_argument("--tile", type=int, default=360)
    p.add_argument("--no-wire", action="store_true")
    a = p.parse_args(argv)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.input), load_ui=False)
    s = bpy.context.scene
    objs = []
    for n in a.objects:
        o = bpy.data.objects.get(n)
        if o is None or o.type != "MESH":
            fail(f"mesh object not found: {n}")
        objs.append(o)
    for o in s.objects:
        o.hide_render = True
    s.render.engine = "CYCLES"
    s.cycles.samples = 16
    s.render.image_settings.color_mode = "RGB"
    w = bpy.data.worlds.new("pv")
    s.world = w
    w.color = (0.2, 0.2, 0.22)
    for rot, e in [((0.9, 0, -0.6), 3.5), ((1.1, 0, 2.4), 1.2), ((0, 0, 0), 1.0)]:
        l = bpy.data.objects.new("pvl", bpy.data.lights.new("pvl", "SUN"))
        l.data.energy = e
        l.rotation_euler = rot
        s.collection.objects.link(l)
    cam = bpy.data.objects.new("pvc", bpy.data.cameras.new("pvc"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.type = "ORTHO"
    wmat = bpy.data.materials.new("pv_wire")
    wmat.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.02, 0.02, 0.02, 1)
    tmp = tempfile.mkdtemp()
    tiles = []
    for o in objs:
        o.hide_render = False
        o.hide_set(False)
        wire = None
        if not a.no_wire:
            wire = o.copy()
            s.collection.objects.link(wire)
            wire.modifiers.clear()
            for m in o.modifiers:  # keep armature deformation if any
                if m.type == "ARMATURE":
                    nm = wire.modifiers.new(m.name, "ARMATURE")
                    nm.object = m.object
            tris = sum(len(pp.vertices) - 2 for pp in o.data.polygons)
            wm = wire.modifiers.new("w", "WIREFRAME")
            wm.thickness = 0.0012 if tris < 20000 else 0.0005
            wm.use_replace = True
            wire.data = o.data
            for slot in wire.material_slots:
                slot.link = "OBJECT"
                slot.material = wmat
            if not wire.material_slots:
                wire.data.materials.append(wmat)  # in-memory only, never saved
            wire.hide_render = False
        dg = bpy.context.evaluated_depsgraph_get()
        eo = o.evaluated_get(dg)
        co = np.array([eo.matrix_world @ v.co for v in eo.to_mesh().vertices])
        eo.to_mesh_clear()
        lo, hi = co.min(0), co.max(0)
        H = hi[2] - lo[2]
        cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        col = []
        for v in a.views:
            off, rot, sc, zf = VIEWS[v]
            zc = lo[2] + H * zf
            cam.location = (cx + off[0], cy + off[1], zc + off[2])
            cam.rotation_euler = rot
            cam.data.ortho_scale = H * sc
            s.render.resolution_x = a.tile
            s.render.resolution_y = int(a.tile * 1.5) if v in ("front", "side", "back") else a.tile
            fp = os.path.join(tmp, f"{o.name}_{v}.png")
            s.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            col.append(fp)
        tiles.append(col)
        o.hide_render = True
        if wire:
            bpy.data.objects.remove(wire)
    # compose grid: one column per object, one row per view
    heights = [int(a.tile * 1.5) if v in ("front", "side", "back") else a.tile for v in a.views]
    W, Ht = a.tile * len(objs), sum(heights)
    sheet = np.zeros((Ht, W, 4), np.float32)
    sheet[..., 3] = 1
    y = 0
    for r, h in enumerate(heights):
        for c, col in enumerate(tiles):
            im = bpy.data.images.load(col[r])
            px = np.array(im.pixels[:], np.float32).reshape(h, a.tile, 4)
            sheet[Ht - y - h:Ht - y, c * a.tile:(c + 1) * a.tile] = px
            bpy.data.images.remove(im)
        y += h
    out = bpy.data.images.new("sheet", W, Ht)
    out.pixels = sheet.ravel()
    out.filepath_raw = os.path.abspath(a.out)
    out.file_format = "PNG"
    out.save()
    print(f"[render_preview] written {a.out}  (columns: {', '.join(a.objects)})")


if __name__ == "__main__":
    main()
