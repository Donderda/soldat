"""Phase 2 – prepare the working file Character_LowPoly_v002.blend.

Reads the reduced work file (v001), never writes to it or to the Meshy original,
and builds a NEW versioned file with:

  collections  REFERENCE  – REF_Meshy_Original (full-res reference, hidden)
               CHARACTER  – Body_LOD_3000 (primary), Body_LOD_4000/1500/800 (hidden)
               RIG        – filled by create_rig.py
               TEST       – test cameras (GTA oblique/top-down) and lights
  origin       all meshes moved so the floor point between the feet is (0,0,0);
               object transforms stay identity (no hidden scale/rotation)
  geometry     validation + safe fixes on Body_LOD_3000 (merge doubles, normals,
               symmetry check, self-intersection report)
  zones        face attribute "clothing_zone" (int) + "clothing_zone" vertex groups are
               NOT created – only the face attribute, which is invisible and changes nothing
               visually; it documents the visible clothing areas for Phase 5

Run with Blender 4.5 LTS (writes a classic, widely readable .blend header):
    python tools/blender/prepare_character.py \
        --input assets/character/work/Character_LowPoly_v001.blend \
        --original assets/character/source/Meshy_Character_ORIGINAL.blend \
        --output assets/character/work/Character_LowPoly_v002.blend \
        --report docs/character/phase23/prepare_report.json
"""

import argparse
import hashlib
import json
import math
import os
import sys

import bpy  # noqa: F401  (must precede bmesh)
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ZONES = {0: "unassigned", 1: "head_neck", 2: "shirt", 3: "arm_skin", 4: "hand",
         5: "belt", 6: "trousers", 7: "shoe"}


def log(m):
    print(f"[prepare_character] {m}")


def fail(m):
    print(f"[prepare_character] ERROR: {m}", file=sys.stderr)
    sys.exit(1)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def args_():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--original", required=True, help="Meshy original – only hashed, never opened for writing")
    p.add_argument("--output", required=True)
    p.add_argument("--report", required=True)
    p.add_argument("--overwrite", action="store_true", help="replace an existing OUTPUT file")
    return p.parse_args(argv)


# ----------------------------------------------------------------- landmarks

def landmarks(co):
    """Clothing/joint landmarks of the Meshy character, in the RE-ORIGINED frame
    (floor = 0). Derived from width profiles + visual check (docs/character/
    PHASE_2_3_MODEL_AND_RIG.md, section 'Landmarken'); scaled by body height so the
    rules stay valid if the reference height changes slightly."""
    H = co[:, 2].max() - co[:, 2].min()
    k = H / 1.9025
    f = lambda z_v001: (z_v001 + 0.952) * k  # v001 z -> floor-based z
    return dict(height=H, head_top=H, chin=f(0.70), collar=f(0.64), shoulder_top=f(0.60),
                sleeve_hem=f(0.38), elbow=f(0.26), wrist=f(0.02), fist_bottom=f(-0.137),
                belt_top=f(0.185), belt_bottom=f(0.115), crotch=f(-0.05), knee=f(-0.48),
                shoe_top=f(-0.85), arm_inner_x=0.205 * k)


def classify_faces(me, L):
    nf = len(me.polygons)
    cen = np.empty(nf * 3)
    me.polygons.foreach_get("center", cen)
    cen = cen.reshape(-1, 3)
    z, ax = cen[:, 2], np.abs(cen[:, 0])
    zone = np.zeros(nf, np.int32)
    arm = (ax > L["arm_inner_x"]) & (z < L["shoulder_top"] - 0.08) & (z > L["fist_bottom"] - 0.01)
    zone[z >= L["collar"]] = 1
    zone[(z < L["collar"]) & (z >= L["belt_top"]) & ~arm] = 2
    zone[arm & (z >= L["sleeve_hem"])] = 2                       # sleeves are shirt
    zone[arm & (z < L["sleeve_hem"]) & (z >= L["wrist"])] = 3
    zone[arm & (z < L["wrist"])] = 4
    zone[(z < L["belt_top"]) & (z >= L["belt_bottom"]) & ~arm] = 5
    zone[(z < L["belt_bottom"]) & (z >= L["shoe_top"]) & ~arm] = 6
    zone[z < L["shoe_top"]] = 7
    return zone


# ----------------------------------------------------------------- checks

def mesh_checks(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    co = np.array([v.co[:] for v in bm.verts])
    vol = sum(f.calc_area() * f.normal.dot(f.calc_center_median()) for f in bm.faces) / 3.0
    # self-intersections between faces that share no vertex
    bvh = BVHTree.FromBMesh(bm)
    pairs = bvh.overlap(bvh)
    isect = []
    for a, b in pairs:
        if a >= b:
            continue
        va = {v.index for v in bm.faces[a].verts}
        if va & {v.index for v in bm.faces[b].verts}:
            continue
        isect.append((a, b))
    isect_pts = [tuple(round(x, 3) for x in bm.faces[a].calc_center_median()) for a, _ in isect]
    from mathutils.kdtree import KDTree
    kd = KDTree(len(co))
    for i, v in enumerate(co):
        kd.insert(v, i)
    kd.balance()
    sym = np.array([kd.find((-v[0], v[1], v[2]))[2] for v in co])
    dups = sum(1 for v in co if len(kd.find_range(v, 1e-5)) > 1)
    res = dict(
        vertices=len(bm.verts), triangles=sum(len(f.verts) - 2 for f in bm.faces),
        boundary_edges=sum(e.is_boundary for e in bm.edges),
        nonmanifold_edges=sum(not e.is_manifold for e in bm.edges),
        nonmanifold_verts=sum(not v.is_manifold for v in bm.verts),
        duplicate_vertices_1e5=dups,
        zero_area_faces=sum(f.calc_area() < 1e-10 for f in bm.faces),
        volume_m3=round(vol, 5), normals_outward=vol > 0,
        symmetry_max_mm=round(float(sym.max() * 1000), 4),
        self_intersecting_face_pairs=len(isect),
        self_intersection_samples=isect_pts[:12],
        bbox_min=[round(float(v), 4) for v in co.min(0)],
        bbox_max=[round(float(v), 4) for v in co.max(0)])
    bm.free()
    return res


def safe_fix(obj):
    """Only operations that cannot change the visible shape."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    n0 = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    merged = n0 - len(bm.verts)
    bm.to_mesh(obj.data)
    bm.free()
    for p in obj.data.polygons:
        p.use_smooth = False
    return dict(merged_vertices=merged, normals_recalculated=True, flat_shading=True)


# ----------------------------------------------------------------- main

def main():
    a = args_()
    inp, org, out = map(os.path.abspath, (a.input, a.original, a.output))
    for p in (inp, org):
        if not os.path.isfile(p):
            fail(f"missing file: {p}")
    if out in (inp, org):
        fail("output must differ from input and original")
    if os.path.exists(out) and not a.overwrite:
        fail(f"output exists, pass --overwrite to rebuild it: {out}")
    h_in, h_org = sha256(inp), sha256(org)
    log(f"Blender {bpy.app.version_string}; input {os.path.basename(inp)}")
    bpy.ops.wm.open_mainfile(filepath=inp, load_ui=False)
    need = ["Mesh_0", "Body_LOD_4000", "Body_LOD_3000", "Body_LOD_1500", "Body_LOD_800"]
    missing = [n for n in need if n not in bpy.data.objects]
    if missing:
        fail(f"input lacks expected objects: {missing}")
    sc = bpy.context.scene
    sc.name = "Character"
    # ---- collections
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    cols = {}
    for n in ("REFERENCE", "CHARACTER", "RIG", "TEST"):
        cols[n] = bpy.data.collections.new(n)
        sc.collection.children.link(cols[n])
    for o in list(sc.collection.objects):
        sc.collection.objects.unlink(o)
    ref = bpy.data.objects["Mesh_0"]
    ref.name = ref.data.name = "REF_Meshy_Original"
    cols["REFERENCE"].objects.link(ref)
    for n in need[1:]:
        cols["CHARACTER"].objects.link(bpy.data.objects[n])
    body = bpy.data.objects["Body_LOD_3000"]
    for o in bpy.data.objects:
        if o.type == "MESH":
            if any(abs(v) > 1e-6 for v in (*o.location, *o.rotation_euler)) or \
                    any(abs(s - 1) > 1e-6 for s in o.scale):
                fail(f"{o.name} has non-identity object transform – refusing to guess")
    # ---- origin: floor point between the feet, measured on the primary mesh
    co = np.array([v.co[:] for v in body.data.vertices])
    zmin = co[:, 2].min()
    sole = co[co[:, 2] < zmin + 0.02]
    offset = Vector((0.0, round(float((sole[:, 1].min() + sole[:, 1].max()) / 2), 4), float(zmin)))
    T = Matrix.Translation(-offset)
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.data.transform(T)
            o.data.update()
    sc["origin_offset_applied_m"] = list(offset)
    log(f"origin moved: mesh data translated by {tuple(round(-v, 4) for v in offset)}")
    # ---- visibility
    for o in bpy.data.objects:
        hidden = o.name != "Body_LOD_3000"
        o.hide_render = hidden
        o.hide_viewport = False
        o.hide_set(hidden)
    # ---- geometry
    before = mesh_checks(body)
    fixes = safe_fix(body)
    after = mesh_checks(body)
    # ---- clothing zones (documentation attribute, invisible)
    L = landmarks(np.array([v.co[:] for v in body.data.vertices]))
    zone = classify_faces(body.data, L)
    attr = body.data.attributes.get("clothing_zone") or \
        body.data.attributes.new("clothing_zone", "INT", "FACE")
    attr.data.foreach_set("value", zone)
    zone_stats = {ZONES[k]: int((zone == k).sum()) for k in ZONES}
    body["clothing_zones"] = json.dumps(ZONES)
    # ---- test cameras / lights (TEST)
    def cam(name, loc, rot, ortho):
        c = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        c.location, c.rotation_euler = loc, rot
        c.data.type = "ORTHO"
        c.data.ortho_scale = ortho
        cols["TEST"].objects.link(c)
        return c
    H = L["height"]
    gta = cam("CAM_GTA_Oblique", (0, -3.6, H * 0.5 + 6.2), (math.radians(30), 0, 0), H * 1.15)
    cam("CAM_GTA_TopDown", (0, 0, 10), (0, 0, 0), H * 0.55)
    cam("CAM_Front", (0, -8, H / 2), (math.pi / 2, 0, 0), H * 1.1)
    cam("CAM_Side", (8, 0, H / 2), (math.pi / 2, 0, math.pi / 2), H * 1.1)
    sc.camera = gta
    for n, rot, e in (("LGT_Key", (0.9, 0, -0.6), 3.5), ("LGT_Fill", (1.1, 0, 2.4), 1.2)):
        l = bpy.data.objects.new(n, bpy.data.lights.new(n, "SUN"))
        l.rotation_euler, l.data.energy = rot, e
        cols["TEST"].objects.link(l)
    sc.render.fps = 30
    sc.unit_settings.system, sc.unit_settings.scale_length = "METRIC", 1.0
    # ---- save
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=False)
    for p, h in ((inp, h_in), (org, h_org)):
        if sha256(p) != h:
            fail(f"SOURCE CHANGED: {p}")
    rep = dict(blender=bpy.app.version_string, input=os.path.relpath(inp), output=os.path.relpath(out),
               input_sha256=h_in, original_sha256=h_org, sources_unchanged=True,
               origin_offset_removed_m=list(offset), landmarks_m={k: round(v, 4) for k, v in L.items()},
               body_checks_before=before, safe_fixes=fixes, body_checks_after=after,
               clothing_zone_faces=zone_stats,
               collections={n: [o.name for o in c.objects] for n, c in cols.items()})
    os.makedirs(os.path.dirname(os.path.abspath(a.report)), exist_ok=True)
    with open(a.report, "w") as fh:
        json.dump(rep, fh, indent=2)
    log(f"written {out}")
    log(f"body: {after['triangles']} tris, non-manifold {after['nonmanifold_edges']}, "
        f"self-intersecting pairs {after['self_intersecting_face_pairs']}, symmetry max {after['symmetry_max_mm']} mm")


if __name__ == "__main__":
    main()
