"""Clean, region-weighted polygon reduction of the Meshy character.

Reads the ORIGINAL .blend, never writes to it (sha256 checked before/after)
and writes a NEW .blend containing one low-poly object per requested LOD
plus the untouched original (hidden, in collection "Reference").

Steps per LOD:
  1. copy the original mesh (the source object is never modified)
  2. repair: merge vertices < 0.05 mm, remove loose geometry, fill tiny holes,
     dissolve degenerate geometry, recalculate outward normals
  3. per-region triangle budgets (REGION_BUDGET): head/face/hair, hands and shoes
     keep proportionally more detail than torso/legs
  4. Decimate (Collapse, X-symmetric) region by region, each region masked
     via a temporary vertex group so the other regions and seams stay locked
  5. flat shading, custom split normals removed (PS1 look)
  6. validation: manifold, symmetry, surface deviation vs. original

Usage:
    python tools/blender/reduce_polycount.py --input original.blend \
        --output assets/character/work/character_lowpoly.blend --targets 3000 1500 \
        [--report docs/character/analysis/reduction_report.json]
"""

import argparse
import hashlib
import json
import os
import sys

import bpy  # must be imported before bmesh when running as Python module
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree


def log(msg):
    print(f"[reduce_polycount] {msg}")


def fail(msg):
    print(f"[reduce_polycount] ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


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
    p.add_argument("--output", required=True)
    p.add_argument("--object", default=None, help="source mesh (default: largest mesh)")
    p.add_argument("--targets", type=int, nargs="+", default=[3000, 1500])
    p.add_argument("--no-symmetrize", action="store_true")
    p.add_argument("--report", default=None)
    p.add_argument("--overwrite", action="store_true", help="allow replacing an existing OUTPUT file")
    return p.parse_args(argv)


# ------------------------------------------------------------------ repair

def _nonmanifold_stats(bm):
    return dict(boundary_edges=sum(e.is_boundary for e in bm.edges),
                nonmanifold_edges=sum(not e.is_manifold for e in bm.edges),
                nonmanifold_verts=sum(1 for v in bm.verts if not v.is_manifold))


def repair(obj, symmetrize=True):
    """Local repair of tiny tangles, then optional exact X-symmetrisation."""
    from mathutils.kdtree import KDTree
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    before = _nonmanifold_stats(bm)
    v0 = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=5e-5)
    for radius, dist in ((0.006, 0.002), (0.012, 0.004)):
        bad = [v.co.copy() for v in bm.verts if not v.is_manifold]
        if not bad:
            break
        kd = KDTree(len(bm.verts))
        for v in bm.verts:
            kd.insert(v.co, v.index)
        kd.balance()
        bm.verts.ensure_lookup_table()
        near = {i for c in bad for (_, i, _) in kd.find_range(c, radius)}
        bmesh.ops.remove_doubles(bm, verts=[bm.verts[i] for i in near], dist=dist)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
        bm.verts.index_update()
    if symmetrize:
        # copy the +X half onto -X: the result is mirror-exact (needed for mirrored weights)
        bmesh.ops.symmetrize(bm, input=bm.verts[:] + bm.edges[:] + bm.faces[:],
                             direction="X", dist=1e-4)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    sym = None
    for attempt in range(4):
        bad = [v.co.copy() for v in bm.verts if not v.is_manifold]
        if not bad:
            break
        # last resort: delete faces near remaining defects (growing radius) and close the holes
        radius = 0.006 * (attempt + 1)
        faces = {f for f in bm.faces if any((f.calc_center_median() - c).length < radius for c in bad)}
        bmesh.ops.delete(bm, geom=list(faces), context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=5e-5)
        if symmetrize:
            bmesh.ops.symmetrize(bm, input=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                 direction="X", dist=1e-4)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    if symmetrize:
        sym = "+X mirrored to -X"
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    after = _nonmanifold_stats(bm)
    stats = dict(before=before, after=after, verts_delta=len(bm.verts) - v0, symmetrize=sym)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    return stats


# ------------------------------------------------------------------ regions

# Share of the triangle budget per region. Landmarks are fractions of body height
# measured in INITIAL_MODEL_ANALYSIS (neck 0.875, hands 0.43-0.50, ankle 0.04).
REGION_BUDGET = {"head": 0.30, "hands": 0.10, "shoes": 0.10, "body": 0.50}


def region_masks(co):
    z0, z1 = co[:, 2].min(), co[:, 2].max()
    f = (co[:, 2] - z0) / (z1 - z0)
    ax = np.abs(co[:, 0])
    head = f > 0.865
    hands = (f > 0.40) & (f < 0.505) & (ax > 0.225)
    shoes = f < 0.055
    body = ~(head | hands | shoes)
    return {"head": head, "hands": hands, "shoes": shoes, "body": body}


def tri_count(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def region_tris(me, region):
    """Triangles whose vertices all belong to the region (vertex index mask)."""
    return sum(len(p.vertices) - 2 for p in me.polygons if all(region[v] for v in p.vertices))


def decimate_region(obj, mask, region_budget, symmetric):
    """Collapse only vertices in `mask` (vertex group as decimate mask)."""
    me = obj.data
    cur_total = tri_count(me)
    cur_region = region_tris(me, mask)
    goal_total = cur_total - max(0, cur_region - region_budget)
    if goal_total >= cur_total:
        return cur_region, cur_region
    vg = obj.vertex_groups.new(name="Decimate_Mask")
    idx = np.where(mask)[0].tolist()
    vg.add(idx, 1.0, "REPLACE")  # weight 0 / unassigned = locked
    mod = obj.modifiers.new("Decimate", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.use_symmetry = symmetric
    mod.symmetry_axis = "X"
    mod.use_collapse_triangulate = True
    mod.vertex_group = "Decimate_Mask"
    ratio = goal_total / cur_total
    for _ in range(10):
        mod.ratio = min(1.0, max(1e-5, ratio))
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        ev = obj.evaluated_get(dg)
        got = tri_count(ev.to_mesh())
        ev.to_mesh_clear()
        if abs(got - goal_total) <= max(4, goal_total * 0.005):
            break
        ratio *= goal_total / max(got, 1)
    with bpy.context.temp_override(object=obj, active_object=obj, selected_objects=[obj]):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    g = obj.vertex_groups.get("Decimate_Mask")
    if g:
        obj.vertex_groups.remove(g)
    return cur_region, region_budget


# ------------------------------------------------------------------ validation

def count_slivers(bm, limit=200.0):
    """Triangles with longest_edge^2 / area above `limit` (needle/sliver shapes)."""
    n = 0
    for f in bm.faces:
        a = f.calc_area()
        if a <= 0:
            n += 1
            continue
        if max(e.calc_length() for e in f.edges) ** 2 / a > limit:
            n += 1
    return n


def symmetry_error(co):
    from mathutils.kdtree import KDTree
    kd = KDTree(len(co))
    for i, v in enumerate(co):
        kd.insert(v, i)
    kd.balance()
    d = np.array([kd.find((-v[0], v[1], v[2]))[2] for v in co])
    return float(d.mean() * 1000), float(d.max() * 1000)


def deviation(orig_bvh, orig_co, obj):
    bvh = BVHTree.FromObject(obj, bpy.context.evaluated_depsgraph_get())
    probe = orig_co[:: max(1, len(orig_co) // 20000)]
    d1 = np.array([bvh.find_nearest(p)[3] for p in probe])
    lco = [v.co for v in obj.data.vertices]
    d2 = np.array([orig_bvh.find_nearest(p)[3] for p in lco])
    return dict(orig_to_low_mean_mm=round(float(d1.mean() * 1000), 3),
                orig_to_low_p99_mm=round(float(np.percentile(d1, 99) * 1000), 2),
                low_to_orig_max_mm=round(float(d2.max() * 1000), 2),
                hausdorff_approx_mm=round(float(max(d1.max(), d2.max()) * 1000), 2))


def main():
    args = parse_args()
    src_path = os.path.abspath(args.input)
    out_path = os.path.abspath(args.output)
    if not os.path.isfile(src_path):
        fail(f"input not found: {src_path}")
    if out_path == src_path:
        fail("output must not be the input file")
    if os.path.exists(out_path) and not args.overwrite:
        fail(f"output exists (use --overwrite to replace it): {out_path}")
    if sha256(src_path) == (sha256(out_path) if os.path.exists(out_path) else None):
        fail("output path holds an identical copy of the original – refusing to overwrite it")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    h0 = sha256(src_path)

    bpy.ops.wm.open_mainfile(filepath=src_path, load_ui=False)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if not meshes:
        fail("no mesh in input")
    src = bpy.data.objects.get(args.object) if args.object else max(meshes, key=lambda o: len(o.data.vertices))
    if src is None:
        fail(f"object not found: {args.object}")
    scene = bpy.context.scene

    ref_col = bpy.data.collections.new("Reference")
    scene.collection.children.link(ref_col)
    for c in list(src.users_collection):
        c.objects.unlink(src)
    ref_col.objects.link(src)
    src.hide_render = True
    src.hide_set(True)
    lod_col = bpy.data.collections.new("Body_LOD")
    scene.collection.children.link(lod_col)

    orig_co = np.array([v.co[:] for v in src.data.vertices])
    orig_bvh = BVHTree.FromObject(src, bpy.context.evaluated_depsgraph_get())
    src_tris = sum(len(p.vertices) - 2 for p in src.data.polygons)

    report = dict(input=os.path.basename(src_path), input_sha256=h0, source_object=src.name,
                  source_triangles=src_tris, lods=[])
    for target in sorted(args.targets, reverse=True):
        name = f"Body_LOD_{target}"
        log(f"{name}: copy + repair …")
        obj = src.copy()
        obj.data = src.data.copy()
        obj.data.name = name
        obj.name = name
        obj.hide_render = False
        lod_col.objects.link(obj)
        obj.hide_set(False)
        rep = repair(obj, symmetrize=not args.no_symmetrize)
        if obj.data.has_custom_normals:
            with bpy.context.temp_override(object=obj, active_object=obj, selected_objects=[obj]):
                bpy.ops.mesh.customdata_custom_splitnormals_clear()
        # regions are evaluated on the repaired full-resolution mesh; masks are re-derived
        # after every pass because vertex indices change
        region_log = {}
        for rname in ("body", "shoes", "hands", "head"):
            co = np.array([v.co[:] for v in obj.data.vertices])
            mask = region_masks(co)[rname]
            budget = int(round(target * REGION_BUDGET[rname]))
            before, _ = decimate_region(obj, mask, budget, not args.no_symmetrize)
            co = np.array([v.co[:] for v in obj.data.vertices])
            region_log[rname] = dict(budget=budget, before=before,
                                     after=region_tris(obj.data, region_masks(co)[rname]))
        # boundary triangles (spanning two regions) are left over; one global pass hits the total
        if tri_count(obj.data) > target * 1.02:
            decimate_region(obj, np.ones(len(obj.data.vertices), bool), target, not args.no_symmetrize)
        for p in obj.data.polygons:
            p.use_smooth = False
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        # NOTE: an edge-flip "beautify" pass was tested and rejected: it rounds off the
        # facet ridges (mean deviation 0.42 -> 2.0 mm at 3000 tris). Few slivers remain on
        # the mirror seam; they are reported below and are harmless for flat shading.
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        slivers_after = count_slivers(bm)
        nonman = sum(not e.is_manifold for e in bm.edges)
        bm.to_mesh(obj.data)
        bm.free()
        lco = np.array([v.co[:] for v in obj.data.vertices])
        sym_mean, sym_max = symmetry_error(lco)
        entry = dict(object=name, target_tris=target, regions=region_log,
                     sliver_triangles=slivers_after,
                     triangles=sum(len(p.vertices) - 2 for p in obj.data.polygons),
                     vertices=len(obj.data.vertices), repair=rep,
                     nonmanifold_edges=nonman,
                     symmetry_error_mean_mm=round(sym_mean, 3), symmetry_error_max_mm=round(sym_max, 3),
                     bbox_min=[round(float(v), 4) for v in lco.min(0)],
                     bbox_max=[round(float(v), 4) for v in lco.max(0)],
                     **deviation(orig_bvh, orig_co, obj))
        log(f"{name}: {entry['triangles']} tris, mean dev {entry['orig_to_low_mean_mm']} mm, "
            f"max {entry['hausdorff_approx_mm']} mm, non-manifold edges {nonman}")
        report["lods"].append(entry)

    bpy.ops.wm.save_as_mainfile(filepath=out_path, copy=False, compress=True)
    if sha256(src_path) != h0:
        fail("ORIGINAL FILE CHANGED – this must never happen")
    report["output"] = os.path.relpath(out_path)
    report["input_unchanged_verified"] = True
    if args.report:
        os.makedirs(os.path.dirname(os.path.abspath(args.report)), exist_ok=True)
        with open(args.report, "w") as f:
            json.dump(report, f, indent=2)
    log(f"written {out_path}")


if __name__ == "__main__":
    main()
