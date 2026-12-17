"""Phase 1 – read-only analysis of the Meshy character .blend file.

Opens the given .blend, measures geometry / materials / rig / proportions,
writes a JSON report and (optionally) preview renders. The input file is
NEVER saved: the script hashes it before and after and aborts if it changed.

Usage (Blender as Python module, `pip install bpy==5.3.1`):
    python tools/blender/analyze_character.py --input path/to/model.blend \
        --out docs/character/analysis [--render]

Usage (Blender executable):
    blender -b --factory-startup --python tools/blender/analyze_character.py -- \
        --input path/to/model.blend --out docs/character/analysis --render
"""

import argparse
import hashlib
import json
import math
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Vector


def fail(msg):
    print(f"[analyze_character] ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def log(msg):
    print(f"[analyze_character] {msg}")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--render", action="store_true")
    p.add_argument("--res", type=int, default=800)
    return p.parse_args(argv)


# ----------------------------------------------------------------- geometry

def mesh_arrays(me):
    nv, ne, nf = len(me.vertices), len(me.edges), len(me.polygons)
    co = np.empty(nv * 3, np.float64)
    me.vertices.foreach_get("co", co)
    edges = np.empty(ne * 2, np.int64)
    me.edges.foreach_get("vertices", edges)
    loop_tot = np.empty(nf, np.int64)
    me.polygons.foreach_get("loop_total", loop_tot)
    loops = np.empty(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", loops)
    area = np.empty(nf, np.float64)
    me.polygons.foreach_get("area", area)
    return co.reshape(-1, 3), edges.reshape(-1, 2), loop_tot, loops, area


def islands(nv, edges):
    parent = np.arange(nv)

    def find(a):
        root = a
        while parent[root] != root:
            root = parent[root]
        while parent[a] != root:
            parent[a], a = root, parent[a]
        return root

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
    roots = np.array([find(i) for i in range(nv)])
    _, labels, counts = np.unique(roots, return_inverse=True, return_counts=True)
    return labels, counts


def topology_checks(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.edges.ensure_lookup_table()
    boundary = sum(1 for e in bm.edges if len(e.link_faces) == 1)
    nonmanifold_multi = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    wire = sum(1 for e in bm.edges if len(e.link_faces) == 0)
    loose_verts = sum(1 for v in bm.verts if not v.link_edges)
    nonmanifold_verts = sum(1 for v in bm.verts if v.link_edges and not v.is_manifold)
    # inconsistent winding: a manifold edge whose two faces walk it in the same direction
    inconsistent = 0
    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        dirs = []
        for f in e.link_faces:
            for l in f.loops:
                if l.edge == e:
                    dirs.append(l.vert == e.verts[0])
        if len(dirs) == 2 and dirs[0] == dirs[1]:
            inconsistent += 1
    # duplicate vertices (merge-by-distance would remove)
    dup = {}
    for d in (1e-6, 1e-4):
        before = len(bm.verts)
        tmp = bm.copy()
        bmesh.ops.remove_doubles(tmp, verts=tmp.verts, dist=d)
        dup[str(d)] = before - len(tmp.verts)
        tmp.free()
    # outward normals: fraction of faces whose normal points away from the island centroid
    bm.free()
    return dict(boundary_edges=boundary, nonmanifold_edges_gt2_faces=nonmanifold_multi,
                wire_edges=wire, loose_verts=loose_verts,
                nonmanifold_verts=nonmanifold_verts,
                inconsistent_winding_edges=inconsistent, duplicate_verts=dup)


def signed_volume(co, loop_tot, loops):
    """Positive when the closed surface's normals point outward."""
    starts = np.r_[0, np.cumsum(loop_tot)[:-1]]
    vol = 0.0
    for k in range(1, int(loop_tot.max()) - 1):
        m = loop_tot > k + 1
        s = starts[m]
        A, B, C = co[loops[s]], co[loops[s + k]], co[loops[s + k + 1]]
        vol += float(np.einsum("ij,ij->i", A, np.cross(B, C)).sum()) / 6.0
    return vol


# ----------------------------------------------------------------- proportions

def x_clusters(xs, gap):
    if len(xs) == 0:
        return []
    xs = np.sort(xs)
    splits = np.where(np.diff(xs) > gap)[0]
    starts = np.r_[0, splits + 1]
    ends = np.r_[splits, len(xs) - 1]
    return [(float(xs[s]), float(xs[e])) for s, e in zip(starts, ends)]


def surface_samples(co, loop_tot, loops, area, n=2_000_000, seed=0):
    """Area-weighted random points on the surface (triangulated by fan)."""
    rng = np.random.default_rng(seed)
    starts = np.r_[0, np.cumsum(loop_tot)[:-1]]
    a, b, c, w = [], [], [], []
    for k in range(1, int(loop_tot.max()) - 1):  # fan triangles
        m = loop_tot > k + 1
        s = starts[m]
        a.append(loops[s]); b.append(loops[s + k]); c.append(loops[s + k + 1])
    a, b, c = np.concatenate(a), np.concatenate(b), np.concatenate(c)
    A, B, C = co[a], co[b], co[c]
    w = 0.5 * np.linalg.norm(np.cross(B - A, C - A), axis=1)
    idx = rng.choice(len(w), size=n, p=w / w.sum())
    r1, r2 = rng.random(n), rng.random(n)
    sq = np.sqrt(r1)
    u, v = 1 - sq, sq * (1 - r2)
    return A[idx] * u[:, None] + B[idx] * v[:, None] + C[idx] * (1 - u - v)[:, None]


def proportions(co, samples, step=0.01, gap=0.012):
    zmin, zmax = co[:, 2].min(), co[:, 2].max()
    H = zmax - zmin
    rows = []
    z = zmin
    while z < zmax:
        sel = samples[(samples[:, 2] >= z) & (samples[:, 2] < z + step)]
        cl = x_clusters(sel[:, 0], gap) if len(sel) else []
        cl = [c for c in cl if c[1] - c[0] > 0.003]  # ignore sampling specks
        rows.append(dict(z=float(z + step / 2), n=int(len(sel)),
                         xmin=float(sel[:, 0].min()) if len(sel) else 0.0,
                         xmax=float(sel[:, 0].max()) if len(sel) else 0.0,
                         ymin=float(sel[:, 1].min()) if len(sel) else 0.0,
                         ymax=float(sel[:, 1].max()) if len(sel) else 0.0,
                         clusters=cl))
        z += step

    def rel(zv):
        return None if zv is None else round(float((zv - zmin) / H), 4)

    def f(r):
        return (r["z"] - zmin) / H

    def central(r):
        return [c for c in r["clusters"] if c[0] <= 0.0 <= c[1]]

    # hands: lowest slice above 25% height with a cluster entirely at |x| > 0.2
    hand_bottom = next((r["z"] for r in rows if f(r) > 0.25 and
                        any(min(abs(a), abs(b)) > 0.2 for a, b in r["clusters"])), None)
    # crotch: highest slice in 25..65% where x=0 is NOT covered (legs separated)
    crotch = None
    for r in rows:
        if 0.25 < f(r) < 0.65 and r["n"] and not central(r):
            crotch = r["z"]
    # armpit: highest slice above crotch whose clusters are >= 3 (arm, torso, arm)
    armpit = max((r["z"] for r in rows if crotch and crotch < r["z"] and f(r) < 0.9
                  and len(r["clusters"]) >= 3), default=None)
    # neck: narrowest central cluster in 80..93%
    neck, neck_w = None, 9.0
    for r in rows:
        if 0.80 < f(r) < 0.93 and central(r):
            c = central(r)[0]
            if c[1] - c[0] < neck_w:
                neck_w, neck = c[1] - c[0], r["z"]
    shoulder_rows = [r for r in rows if armpit and neck and armpit <= r["z"] < neck]
    shoulder = max(shoulder_rows, key=lambda r: r["xmax"] - r["xmin"]) if shoulder_rows else None
    # ankle: narrowest leg cluster in 3..15%
    ankle, ankle_w = None, 9.0
    for r in rows:
        if 0.03 < f(r) < 0.15 and len(r["clusters"]) == 2:
            w = max(b - a for a, b in r["clusters"])
            if w < ankle_w:
                ankle_w, ankle = w, r["z"]
    hip_rows = [r for r in rows if crotch and crotch < r["z"] < crotch + 0.12]
    hip_w = max((max(b - a for a, b in central(r)) for r in hip_rows if central(r)), default=None)
    head_rows = [r for r in rows if neck and r["z"] > neck]
    head_w = max((r["xmax"] - r["xmin"] for r in head_rows), default=None)
    head_d = max((r["ymax"] - r["ymin"] for r in head_rows), default=None)
    feet = samples[samples[:, 2] < zmin + 0.03]
    # arm abduction: centre of the outer (right side, x<0) cluster at armpit-5cm and above hand
    def arm_center(zv):
        r = min(rows, key=lambda r: abs(r["z"] - zv))
        outer = [c for c in r["clusters"] if c[1] < -0.12]
        return (outer[0][0] + outer[0][1]) / 2 if outer else None
    arm_angle = None
    if armpit and hand_bottom:
        z1, z2 = armpit - 0.05, hand_bottom + 0.15
        x1, x2 = arm_center(z1), arm_center(z2)
        if x1 is not None and x2 is not None:
            arm_angle = round(math.degrees(math.atan2(abs(x2 - x1), z1 - z2)), 1)
    head_h = (zmax - neck) if neck else None
    res = dict(
        height_m=round(float(H), 4), z_min=float(zmin), z_max=float(zmax),
        hand_bottom_z=hand_bottom, hand_bottom_rel=rel(hand_bottom),
        crotch_z=crotch, crotch_rel=rel(crotch),
        armpit_z=armpit, armpit_rel=rel(armpit),
        neck_z=neck, neck_rel=rel(neck), neck_width_m=round(neck_w, 4) if neck else None,
        shoulder_z=shoulder["z"] if shoulder else None, shoulder_rel=rel(shoulder["z"]) if shoulder else None,
        shoulder_width_incl_arms_m=round(shoulder["xmax"] - shoulder["xmin"], 4) if shoulder else None,
        hip_width_m=round(hip_w, 4) if hip_w else None,
        ankle_z=ankle, ankle_rel=rel(ankle),
        head_height_from_neck_min_m=round(float(head_h), 4) if head_h else None,
        heads_tall=round(float(H / head_h), 2) if head_h else None,
        head_width_m=round(head_w, 4) if head_w else None,
        head_depth_m=round(head_d, 4) if head_d else None,
        foot_length_m=round(float(feet[:, 1].max() - feet[:, 1].min()), 4) if len(feet) else None,
        foot_toe_y_m=round(float(feet[:, 1].min()), 4) if len(feet) else None,
        foot_heel_y_m=round(float(feet[:, 1].max()), 4) if len(feet) else None,
        stance_width_outer_m=round(float(feet[:, 0].max() - feet[:, 0].min()), 4) if len(feet) else None,
        leg_length_crotch_m=round(float(crotch - zmin), 4) if crotch else None,
        arm_abduction_deg_from_vertical=arm_angle,
        front_axis="-Y (face/toes point to -Y)" if len(feet) and abs(feet[:, 1].min()) > abs(feet[:, 1].max()) else "+Y",
    )
    from mathutils.kdtree import KDTree
    kd = KDTree(len(samples[::4]))
    for i, v in enumerate(samples[::4]):
        kd.insert(v, i)
    kd.balance()
    probe = samples[1::400]
    d = np.array([kd.find((-v[0], v[1], v[2]))[2] for v in probe])
    res["mirror_error_mean_mm"] = round(float(d.mean()) * 1000, 2)
    res["mirror_error_p95_mm"] = round(float(np.percentile(d, 95)) * 1000, 2)
    res["mirror_error_max_mm"] = round(float(d.max()) * 1000, 2)
    return res, rows


def region_density(co, loop_tot, loops, prop):
    """Triangles per body region (by face centre)."""
    # face centres from loops (all faces are triangles in Meshy exports but be generic)
    starts = np.r_[0, np.cumsum(loop_tot)[:-1]]
    centres = np.array([co[loops[s:s + t]].mean(0) for s, t in zip(starts, loop_tot)])
    z, x = centres[:, 2], np.abs(centres[:, 0])
    neck, crotch = prop["neck_z"], prop["crotch_z"]
    ankle = prop["ankle_z"] or (prop["z_min"] + 0.08)
    hand = prop["hand_bottom_z"] or crotch
    # torso half-width = hip width / 2 + 2 cm margin; everything further out above the hands is arm
    torso_half = (prop["hip_width_m"] or 0.34) / 2 + 0.02
    arm = (z < neck) & (z >= hand - 0.01) & (x > torso_half)
    regions = {
        "head_neck": z >= neck,
        "arms_hands": arm,
        "torso_belt": (z < neck) & (z >= crotch) & ~arm,
        "legs": (z < crotch) & (z >= ankle) & ~arm,
        "feet_shoes": z < ankle,
    }
    out = {}
    tri = loop_tot - 2
    for k, m in regions.items():
        out[k] = int(tri[m].sum())
    out["unassigned"] = int(tri.sum() - sum(out.values()))
    return out


# ----------------------------------------------------------------- renders

def setup_render(res):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = 32
    try:
        s.cycles.use_denoising = True
        s.cycles.denoiser = "OPENIMAGEDENOISE"
    except (AttributeError, TypeError):
        log("denoiser unavailable – renders will be noisier")
    s.render.resolution_x = res
    s.render.resolution_y = res
    s.render.film_transparent = False
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.render.image_settings.color_depth = "8"
    s.render.image_settings.compression = 100
    world = bpy.data.worlds.new("AnalysisWorld")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.18, 0.19, 0.21, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    s.world = world
    for name, rot, energy in [("Key", (0.9, 0.0, -0.6), 3.5), ("Fill", (1.1, 0.0, 2.4), 1.2),
                              ("Top", (0.0, 0.0, 0.0), 1.5)]:
        l = bpy.data.objects.new(name, bpy.data.lights.new(name, "SUN"))
        l.data.energy = energy
        l.rotation_euler = rot
        s.collection.objects.link(l)
    cam = bpy.data.objects.new("AnalysisCam", bpy.data.cameras.new("AnalysisCam"))
    s.collection.objects.link(cam)
    s.camera = cam
    return s, cam


def look_at(cam, loc, target):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def render_views(obj, out_dir, res, hand_z):
    s, cam = setup_render(res)
    bb = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
    hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
    c = (lo + hi) / 2
    H = hi.z - lo.z
    mat = bpy.data.materials.new("AnalysisClay")
    mat.diffuse_color = (0.75, 0.72, 0.68, 1)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.75, 0.72, 0.68, 1)
    bsdf.inputs["Roughness"].default_value = 0.9
    # Shows original material unchanged; clay is used only on a temporary wire copy.
    files = []
    views = {
        "front": (c + Vector((0, -6, 0)), True),
        "back": (c + Vector((0, 6, 0)), True),
        "side_left": (c + Vector((-6, 0, 0)), True),
        "side_right": (c + Vector((6, 0, 0)), True),
        "perspective": (c + Vector((-1.5, -2.3, 0.55)), False),
        "gta_topdown": (c + Vector((0, 0, 8)), True),
        "gta_oblique": (c + Vector((0, -4.0, 6.9)), True),
    }
    for name, (loc, ortho) in views.items():
        cam.data.type = "ORTHO" if ortho else "PERSP"
        cam.data.ortho_scale = H * {"gta_topdown": 0.5, "gta_oblique": 1.0}.get(name, 1.12)
        cam.data.lens = 50
        target = c.copy()
        if name == "gta_topdown":
            look_at(cam, loc, c)
            cam.rotation_euler = (0, 0, 0)
        else:
            look_at(cam, loc, target)
        s.render.filepath = os.path.join(out_dir, f"view_{name}.png")
        bpy.ops.render.render(write_still=True)
        files.append(s.render.filepath)
        if name == "gta_topdown":
            # GTA-1 scale test: a pedestrian sprite cell is 24x24 px
            s.render.resolution_x = s.render.resolution_y = 24
            s.render.filepath = os.path.join(out_dir, "view_gta_topdown_24px.png")
            bpy.ops.render.render(write_still=True)
            files.append(s.render.filepath)
            s.render.resolution_x = s.render.resolution_y = res

    # wireframe: temporary in-memory copy with Wireframe modifier (never saved)
    wire = obj.copy()
    wire.data = obj.data.copy()
    s.collection.objects.link(wire)
    obj.hide_render = True
    mod = wire.modifiers.new("AnalysisWire", "WIREFRAME")
    mod.thickness = 0.0008
    mod.use_replace = True
    wire.data.materials.clear()
    wmat = bpy.data.materials.new("AnalysisWireMat")
    wmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1)
    wire.data.materials.append(wmat)
    body = obj.copy()
    body.data = obj.data
    s.collection.objects.link(body)
    body.hide_render = False
    body.active_material = None
    body.data = obj.data.copy()
    body.data.materials.clear()
    body.data.materials.append(mat)
    for name, loc, scale, tgt in [
        ("wireframe_front", c + Vector((0, -6, 0)), H * 1.12, c),
        ("wireframe_head", Vector((c.x, -6, hi.z - 0.13)), 0.32, Vector((c.x, 0, hi.z - 0.13))),
        ("wireframe_hand", Vector((lo.x + 0.05, -6, hand_z + 0.07)), 0.22,
         Vector((lo.x + 0.05, 0, hand_z + 0.07))),
    ]:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = scale
        look_at(cam, loc, tgt)
        s.render.filepath = os.path.join(out_dir, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        files.append(s.render.filepath)
    obj.hide_render = False
    return files


def contact_sheet(out_dir, names, tile=360, cols=4):
    """Combine renders into one overview image (uses Blender's image API, no PIL needed)."""
    imgs = []
    for n in names:
        im = bpy.data.images.load(os.path.join(out_dir, n))
        im.scale(tile, tile)
        px = np.array(im.pixels[:], dtype=np.float32).reshape(tile, tile, 4)
        imgs.append(px)
        bpy.data.images.remove(im)
    rows = (len(imgs) + cols - 1) // cols
    sheet = np.zeros((rows * tile, cols * tile, 4), np.float32)
    sheet[..., 3] = 1
    for i, px in enumerate(imgs):
        r, c = divmod(i, cols)
        r = rows - 1 - r  # Blender images are stored bottom-up
        sheet[r * tile:(r + 1) * tile, c * tile:(c + 1) * tile] = px
    out = bpy.data.images.new("contact_sheet", cols * tile, rows * tile)
    out.pixels = sheet.ravel()
    out.filepath_raw = os.path.join(out_dir, "contact_sheet.png")
    out.file_format = "PNG"
    out.save()
    return "contact_sheet.png"


# ----------------------------------------------------------------- main

def main():
    args = parse_args()
    src = os.path.abspath(args.input)
    if not os.path.isfile(src):
        fail(f"input not found: {src}")
    if not src.endswith(".blend"):
        fail("input must be a .blend file")
    os.makedirs(args.out, exist_ok=True)
    out_dir = os.path.abspath(args.out)
    if os.path.dirname(src) == out_dir:
        fail("output directory must differ from the input file's directory")
    h_before = sha256(src)
    log(f"opening {src} (sha256 {h_before[:16]}…) read-only")
    bpy.ops.wm.open_mainfile(filepath=src, load_ui=False)
    file_version = list(bpy.data.version)

    report = dict(input=os.path.basename(src), sha256=h_before,
                  file_size_bytes=os.path.getsize(src),
                  blender_runtime=bpy.app.version_string,
                  file_saved_with=".".join(map(str, file_version)))
    sc = bpy.context.scene
    report["scene"] = dict(name=sc.name, fps=sc.render.fps, frame_start=sc.frame_start,
                           frame_end=sc.frame_end, unit_system=sc.unit_settings.system,
                           unit_scale=sc.unit_settings.scale_length)
    report["datablocks"] = dict(
        objects=len(bpy.data.objects), meshes=len(bpy.data.meshes),
        materials=len(bpy.data.materials), images=len(bpy.data.images),
        textures=len(bpy.data.textures), armatures=len(bpy.data.armatures),
        actions=len(bpy.data.actions), collections=len(bpy.data.collections),
        cameras=len(bpy.data.cameras), lights=len(bpy.data.lights),
        node_groups=len(bpy.data.node_groups), shape_keys=len(bpy.data.shape_keys))

    objs = []
    for o in bpy.data.objects:
        objs.append(dict(
            name=o.name, type=o.type, parent=o.parent.name if o.parent else None,
            collections=[c.name for c in o.users_collection],
            location=[round(v, 6) for v in o.location],
            rotation_mode=o.rotation_mode,
            rotation_euler_deg=[round(math.degrees(v), 4) for v in o.rotation_euler],
            scale=[round(v, 6) for v in o.scale],
            dimensions=[round(v, 4) for v in o.dimensions],
            modifiers=[(m.name, m.type) for m in o.modifiers],
            vertex_groups=[g.name for g in o.vertex_groups],
            material_slots=[s.material.name if s.material else None for s in o.material_slots],
            has_animation_data=o.animation_data is not None))
    report["objects"] = objs

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    if not mesh_objs:
        fail("no mesh objects in file")
    report["meshes"] = {}
    main_obj = max(mesh_objs, key=lambda o: len(o.data.vertices))
    for o in mesh_objs:
        me = o.data
        co, edges, loop_tot, loops, area = mesh_arrays(me)
        tris = int((loop_tot - 2).sum())
        labels, counts = islands(len(co), edges)
        isl = []
        for i in np.argsort(-counts)[:25]:
            pts = co[labels == i]
            isl.append(dict(verts=int(counts[i]),
                            bbox_min=[round(float(v), 4) for v in pts.min(0)],
                            bbox_max=[round(float(v), 4) for v in pts.max(0)]))
        el = np.linalg.norm(co[edges[:, 0]] - co[edges[:, 1]], axis=1)
        poly_sizes = {int(k): int(v) for k, v in zip(*np.unique(loop_tot, return_counts=True))}
        smooth = np.empty(len(me.polygons), bool)
        me.polygons.foreach_get("use_smooth", smooth)
        m = dict(
            vertices=len(co), edges=len(edges), faces=len(loop_tot), triangles=tris,
            polygon_sizes=poly_sizes, smooth_faces=int(smooth.sum()),
            uv_layers=[u.name for u in me.uv_layers],
            color_attributes=[(c.name, c.domain, c.data_type) for c in me.color_attributes],
            attributes=[(a.name, a.domain, a.data_type) for a in me.attributes
                        if not a.name.startswith(".")],
            has_custom_normals=me.has_custom_normals,
            shape_keys=bool(me.shape_keys),
            islands=int(len(counts)), largest_islands=isl,
            surface_area_m2=round(float(area.sum()), 4),
            degenerate_faces_area_lt_1e10=int((area < 1e-10).sum()),
            tiny_faces_area_lt_1e7=int((area < 1e-7).sum()),
            edge_length_m=dict(min=float(el.min()), p5=float(np.percentile(el, 5)),
                               median=float(np.median(el)), p95=float(np.percentile(el, 95)),
                               max=float(el.max())),
            bbox_min=[round(float(v), 5) for v in co.min(0)],
            bbox_max=[round(float(v), 5) for v in co.max(0)],
            origin_offset_from_feet_center=[round(float(v), 5) for v in
                                            (-(co.min(0) + co.max(0)) / 2 * np.array([1, 1, 0])
                                             - np.array([0, 0, co[:, 2].min()]))],
        )
        log(f"{o.name}: topology checks on {len(co)} verts …")
        m["topology"] = topology_checks(o)
        m["signed_volume_m3"] = round(signed_volume(co, loop_tot, loops), 5)
        m["normals_outward"] = m["signed_volume_m3"] > 0
        if o is main_obj:
            samples = surface_samples(co, loop_tot, loops, area)
            prop, rows = proportions(co, samples)
            m["proportions"] = prop
            m["triangles_per_region"] = region_density(co, loop_tot, loops, prop)
            with open(os.path.join(out_dir, "slices.json"), "w") as f:
                json.dump(rows, f)
        report["meshes"][o.name] = m

    mats = []
    for mat in bpy.data.materials:
        nodes = []
        if mat.node_tree:
            for n in mat.node_tree.nodes:
                d = dict(type=n.type, name=n.name)
                if n.type == "BSDF_PRINCIPLED":
                    d["base_color"] = list(n.inputs["Base Color"].default_value)
                    d["base_color_linked"] = n.inputs["Base Color"].is_linked
                    d["roughness"] = n.inputs["Roughness"].default_value
                    d["metallic"] = n.inputs["Metallic"].default_value
                if n.type == "TEX_IMAGE":
                    d["image"] = n.image.name if n.image else None
                nodes.append(d)
        mats.append(dict(name=mat.name, users=mat.users, nodes=nodes))
    report["materials"] = mats
    report["images"] = [dict(name=i.name, size=list(i.size), filepath=i.filepath,
                             packed=i.packed_file is not None) for i in bpy.data.images]
    report["armatures"] = [dict(name=a.name, bones=[b.name for b in a.bones])
                           for a in bpy.data.armatures]
    report["actions"] = [a.name for a in bpy.data.actions]

    if args.render:
        log("rendering previews (Cycles CPU) …")
        report["renders"] = [os.path.basename(f) for f in render_views(
            main_obj, out_dir, args.res, report["meshes"][main_obj.name]["proportions"]["hand_bottom_z"])]
        report["renders"].append(contact_sheet(out_dir, [n for n in report["renders"] if "24px" not in n]))

    h_after = sha256(src)
    if h_after != h_before:
        fail("INPUT FILE CHANGED DURING ANALYSIS – this must never happen")
    report["input_unchanged_verified"] = True
    path = os.path.join(out_dir, "analysis.json")
    with open(path, "w") as f:
        json.dump(report, f, indent=2)
    log(f"report written: {path}")


if __name__ == "__main__":
    main()
