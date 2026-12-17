"""Phase 3 – render every rig test pose (read-only; never saves the .blend).

Per pose: front, side and GTA oblique view (flat-shaded mesh, thin wireframe,
bones drawn as lines), plus a 24x24 px top-down render (original sprite size).
Also renders the rest pose coloured by the 'clothing_zone' face attribute.
Writes PNGs + contact sheets into --out (images of our own model only).

    python tools/blender/render_rig_tests.py --input assets/character/work/Character_LowPoly_v002.blend \
        --out docs/character/phase23/renders [--validation docs/character/phase23/rig_validation.json]
"""

import argparse
import json
import math
import os
import sys
import tempfile

import bpy
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig_test_poses import POSES, apply_pose, reset  # noqa: E402

ZONE_COLORS = {0: (0.5, 0.5, 0.5), 1: (0.85, 0.65, 0.5), 2: (0.9, 0.85, 0.2), 3: (0.95, 0.7, 0.55),
               4: (0.8, 0.5, 0.4), 5: (0.25, 0.15, 0.1), 6: (0.2, 0.3, 0.65), 7: (0.95, 0.95, 0.95)}
STATUS_COL = {"PASS": (80, 200, 80), "WARN": (240, 190, 40), "FAIL": (230, 60, 60)}


def fail(m):
    print(f"[render_rig_tests] ERROR: {m}", file=sys.stderr)
    sys.exit(1)


def setup(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    w = bpy.data.worlds.new("rt_world")
    w.color = (0.22, 0.23, 0.26)
    scene.world = w
    for o in scene.objects:
        o.hide_render = o.name not in ("Body_LOD_3000", "LGT_Key", "LGT_Fill")


def clay_and_wire(body):
    m = bpy.data.materials.new("rt_clay")
    m.diffuse_color = (0.78, 0.76, 0.72, 1)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.78, 0.76, 0.72, 1)
    body.data.materials.clear()
    body.data.materials.append(m)
    wire = body.copy()
    wire.data = body.data.copy()
    wire.name = "rt_wire"
    bpy.context.scene.collection.objects.link(wire)
    wm = wire.modifiers.new("w", "WIREFRAME")
    wm.thickness = 0.0015
    wm.use_replace = True
    k = bpy.data.materials.new("rt_black")
    k.use_nodes = True
    k.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1)
    wire.data.materials.clear()
    wire.data.materials.append(k)
    wire.hide_render = False
    return wire


def zone_material(body):
    m = bpy.data.materials.new("rt_zones")
    m.use_nodes = True
    nt = m.node_tree
    attr = nt.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "clothing_zone"
    attr.attribute_type = "GEOMETRY"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    while len(els) > 1:
        els.remove(els[-1])
    els[0].color = (*ZONE_COLORS[0], 1)
    for z in range(1, 8):
        e = els.new((z - 0.5) / 8)
        e.color = (*ZONE_COLORS[z], 1)
    div = nt.nodes.new("ShaderNodeMath")
    div.operation = "DIVIDE"
    div.inputs[1].default_value = 8
    nt.links.new(attr.outputs["Fac"], div.inputs[0])
    nt.links.new(div.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def draw_bones(path, cam, arm, scene):
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    W, H = im.size
    def px(p):
        v = world_to_camera_view(scene, cam, arm.matrix_world @ p)
        return v.x * W, (1 - v.y) * H
    for pb in arm.pose.bones:
        col = (255, 60, 60) if pb.name.endswith(".L") else (60, 140, 255) if pb.name.endswith(".R") else (60, 230, 90)
        a, b = px(pb.head), px(pb.tail)
        d.line([a, b], fill=col, width=3)
        d.ellipse([a[0] - 3, a[1] - 3, a[0] + 3, a[1] + 3], fill=(255, 255, 255))
    im.save(path)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--validation")
    p.add_argument("--tile", type=int, default=300)
    a = p.parse_args(argv)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.input), load_ui=False)
    sc = bpy.context.scene
    arm, body = bpy.data.objects.get("Armature"), bpy.data.objects.get("Body_LOD_3000")
    if not arm or not body:
        fail("Armature / Body_LOD_3000 missing")
    val = json.load(open(a.validation))["poses"] if a.validation and os.path.exists(a.validation) else {}
    os.makedirs(a.out, exist_ok=True)
    setup(sc)
    H = 1.9
    cams = {
        "front": ((0, -8, H / 2), (math.pi / 2, 0, 0), H * 1.18),
        "side": ((8, 0, H / 2), (math.pi / 2, 0, math.pi / 2), H * 1.18),
        "gta": ((0, -3.6, H / 2 + 6.2), (math.radians(30), 0, 0), H * 1.2),
    }
    cam = bpy.data.objects.new("rt_cam", bpy.data.cameras.new("rt_cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    zmat = zone_material(body)
    orig_mats = list(body.data.materials)
    wire = clay_and_wire(body)
    wire.modifiers.move(len(wire.modifiers) - 1, len(wire.modifiers) - 1)
    tmp = tempfile.mkdtemp()
    sheet_rows = []
    for name, ops in POSES.items():
        apply_pose(arm, ops)
        row = []
        for view, (loc, rot, scale) in cams.items():
            cam.location, cam.rotation_euler, cam.data.ortho_scale = loc, rot, scale
            sc.render.resolution_x = sc.render.resolution_y = a.tile
            fp = os.path.join(a.out, f"{name}_{view}.png")
            sc.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            draw_bones(fp, cam, arm, sc)
            row.append(fp)
        # 24 px top-down without wireframe (sprite-size readability test)
        wire.hide_render = True
        cam.location, cam.rotation_euler, cam.data.ortho_scale = (0, 0, 10), (0, 0, 0), 1.45
        sc.render.resolution_x = sc.render.resolution_y = 24
        sc.render.filter_size = 0.01
        fp = os.path.join(a.out, f"{name}_top24.png")
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        wire.hide_render = False
        sc.render.filter_size = 1.5
        row.append(fp)
        sheet_rows.append((name, row))
        print(f"[render_rig_tests] {name}")
    # joint close-ups of the critical poses (camera aimed at the joint's posed head)
    closeups = [("03_elbows_90", "LowerArm.L", "side_out"), ("01_arms_side_90", "UpperArm.L", "front"),
                ("02_arms_forward_90", "UpperArm.L", "side_out"), ("05_knee_90", "LowerLeg.L", "side_out"),
                ("06_thigh_forward_90", "UpperLeg.L", "side_out"), ("06_thigh_forward_90", "UpperLeg.L", "front"),
                ("07_one_leg_stance", "UpperLeg.L", "front"), ("04_arms_crossed", "LowerArm.L", "front")]
    close_files = []
    for pose, bone, view in closeups:
        apply_pose(arm, POSES[pose])
        c = arm.matrix_world @ arm.pose.bones[bone].head
        if view == "front":
            cam.location, cam.rotation_euler = (c.x, c.y - 4, c.z), (math.pi / 2, 0, 0)
        else:  # from the character's left side (+X)
            cam.location, cam.rotation_euler = (c.x + 4, c.y, c.z), (math.pi / 2, 0, math.pi / 2)
        cam.data.ortho_scale = 0.55
        sc.render.resolution_x = sc.render.resolution_y = a.tile
        fp = os.path.join(a.out, f"closeup_{pose}_{bone}_{view}.png")
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        draw_bones(fp, cam, arm, sc)
        close_files.append((f"{pose}\n{bone} {view}", fp))
    cs = Image.new("RGB", (4 * a.tile, 2 * (a.tile + 30)), (20, 20, 24))
    dd = ImageDraw.Draw(cs)
    for i, (label, f) in enumerate(close_files):
        x, y = (i % 4) * a.tile, (i // 4) * (a.tile + 30)
        cs.paste(Image.open(f).convert("RGB"), (x, y + 30))
        dd.text((x + 4, y + 2), label.replace("\\n", " | "), fill=(255, 255, 0))
    cs.save(os.path.join(a.out, "contact_sheet_joint_closeups.png"))
    reset(arm)
    # clothing zones at rest
    body.data.materials.clear()
    body.data.materials.append(zmat)
    wire.hide_render = True
    for view in ("front", "side"):
        loc, rot, scale = cams[view]
        cam.location, cam.rotation_euler, cam.data.ortho_scale = loc, rot, scale
        sc.render.resolution_x = sc.render.resolution_y = 420
        sc.render.filepath = os.path.join(a.out, f"clothing_zones_{view}.png")
        bpy.ops.render.render(write_still=True)
    body.data.materials.clear()
    for m in orig_mats:
        body.data.materials.append(m)
    # contact sheet: one row per pose, 3 views + enlarged 24 px tile + label
    T = a.tile
    lab = 150
    sheet = Image.new("RGB", (lab + 4 * T, len(sheet_rows) * T), (20, 20, 24))
    d = ImageDraw.Draw(sheet)
    for r, (name, files) in enumerate(sheet_rows):
        for c, f in enumerate(files):
            im = Image.open(f).convert("RGB")
            if im.width == 24:
                im = im.resize((T, T), Image.NEAREST)
            sheet.paste(im, (lab + c * T, r * T))
        st = val.get(name, {}).get("status", "")
        d.text((8, r * T + 10), name, fill=(255, 255, 255))
        if st:
            d.text((8, r * T + 30), st, fill=STATUS_COL[st])
            v = val[name]
            d.text((8, r * T + 50), f"vol {v['volume_ratio']}\nstretch {v['max_stretch']}\n"
                   f"compress {v['min_compress']}\nfolded {v['folded_triangles']}\n"
                   f"isect +{v['new_self_intersections']}", fill=(200, 200, 200))
    d.text((lab + 4, 4), "front", fill=(255, 255, 0))
    d.text((lab + T + 4, 4), "side (left)", fill=(255, 255, 0))
    d.text((lab + 2 * T + 4, 4), "GTA oblique", fill=(255, 255, 0))
    d.text((lab + 3 * T + 4, 4), "top-down 24x24 px", fill=(255, 255, 0))
    sheet.save(os.path.join(a.out, "contact_sheet_rig_tests.png"))
    print(f"[render_rig_tests] written {a.out}/contact_sheet_rig_tests.png")


if __name__ == "__main__":
    main()
