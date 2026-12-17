"""Phase 3 – automated rig validation (read-only; never saves the .blend).

Checks the rig structure and deforms Body_LOD_3000 into every test pose of
rig_test_poses.POSES, measuring per pose:
  * volume ratio of the closed mesh (rest = 1.0)
  * edge stretch/compression extremes (deformed / rest length), with location
  * folded triangles: face normal turned > 90° against the rigidly transformed
    normal of its dominant bone (= mesh collapsing at a joint)
  * NEW self-intersections compared with the rest pose, grouped by nearest bone
Each pose gets PASS / WARN / FAIL against documented thresholds.

    python tools/blender/validate_rig.py --input assets/character/work/Character_LowPoly_v002.blend \
        --report docs/character/phase23/rig_validation.json
"""

import argparse
import hashlib
import json
import os
import sys

import bpy
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig_test_poses import POSES, apply_pose, reset  # noqa: E402

EXPECTED_BONES = ["Root", "Pelvis", "Spine", "Chest", "Neck", "Head"] + \
    [f"{n}.{s}" for n in ("Shoulder", "UpperArm", "LowerArm", "Hand",
                          "UpperLeg", "LowerLeg", "Foot", "Toe") for s in "LR"]
THRESH = dict(volume_warn=0.06, volume_fail=0.15, stretch_warn=1.6, stretch_fail=2.5,
              compress_warn=0.45, compress_fail=0.2, folded_warn=4, folded_fail=20,
              new_isect_warn=6, new_isect_fail=40,
              short_edge_growth_warn_m=0.03, short_edge_growth_fail_m=0.06)


def log(m):
    print(f"[validate_rig] {m}")


def fail(m):
    print(f"[validate_rig] ERROR: {m}", file=sys.stderr)
    sys.exit(1)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def evaluated(body):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    ev = body.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.array([v.co[:] for v in me.vertices])
    ev.to_mesh_clear()
    return co


def isect_pairs(co, tris):
    bvh = BVHTree.FromPolygons([tuple(map(float, c)) for c in co], [tuple(map(int, t)) for t in tris])
    out = set()
    for a, b in bvh.overlap(bvh):
        if a < b and not (set(tris[a]) & set(tris[b])):
            out.add((a, b))
    return out


def structure_checks(arm, body):
    issues = []
    names = [b.name for b in arm.data.bones]
    missing = sorted(set(EXPECTED_BONES) - set(names))
    extra = sorted(set(names) - set(EXPECTED_BONES))
    if missing:
        issues.append(f"missing bones {missing}")
    for b in arm.data.bones:
        if b.name.endswith(".L"):
            r = arm.data.bones.get(b.name[:-2] + ".R")
            if r is None:
                issues.append(f"no mirror for {b.name}")
                continue
            hl, hr = b.head_local, r.head_local
            if (hl.x + hr.x) ** 2 + (hl.y - hr.y) ** 2 + (hl.z - hr.z) ** 2 > 1e-8:
                issues.append(f"{b.name}/{r.name} not mirror-symmetric")
    vg = {g.name for g in body.vertex_groups}
    deform = {b.name for b in arm.data.bones if b.use_deform}
    if vg != deform:
        issues.append(f"vertex groups != deform bones: {sorted(vg ^ deform)}")
    mods = [m for m in body.modifiers if m.type == "ARMATURE"]
    if len(mods) != 1 or mods[0].object != arm:
        issues.append("Body_LOD_3000 needs exactly one Armature modifier pointing to 'Armature'")
    root = arm.data.bones["Root"]
    if root.parent is not None or root.head_local.length > 1e-6:
        issues.append("Root must be parentless at the origin")
    for o in (arm, body):
        if any(abs(v) > 1e-6 for v in (*o.location, *o.rotation_euler)) or any(abs(s - 1) > 1e-6 for s in o.scale):
            issues.append(f"{o.name} has non-identity transform")
    return dict(bones=len(names), extra_bones=extra, issues=issues)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--report", required=True)
    a = p.parse_args(argv)
    src = os.path.abspath(a.input)
    h = sha256(src)
    bpy.ops.wm.open_mainfile(filepath=src, load_ui=False)
    arm, body = bpy.data.objects.get("Armature"), bpy.data.objects.get("Body_LOD_3000")
    if not arm or not body:
        fail("Armature / Body_LOD_3000 not found")
    st = structure_checks(arm, body)
    for i in st["issues"]:
        log(f"STRUCTURE: {i}")
    me = body.data
    me.calc_loop_triangles()
    tris = np.array([t.vertices[:] for t in me.loop_triangles])
    edges = np.array([e.vertices[:] for e in me.edges])
    # dominant bone per vertex
    names = [g.name for g in body.vertex_groups]
    W = np.zeros((len(me.vertices), len(names)))
    for v in me.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    dom = W.argmax(1)
    reset(arm)
    rest = evaluated(body)
    rest_isect = isect_pairs(rest, tris)
    rest_len = np.linalg.norm(rest[edges[:, 0]] - rest[edges[:, 1]], axis=1)

    def volume(co):
        A, B, C = co[tris[:, 0]], co[tris[:, 1]], co[tris[:, 2]]
        return float(np.einsum("ij,ij->i", A, np.cross(B, C)).sum() / 6)

    def normals(co):
        A, B, C = co[tris[:, 0]], co[tris[:, 1]], co[tris[:, 2]]
        n = np.cross(B - A, C - A)
        return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]

    v_rest, n_rest = volume(rest), normals(rest)
    results = {}
    for name, ops in POSES.items():
        apply_pose(arm, ops)
        co = evaluated(body)
        vr = volume(co) / v_rest
        cur_len = np.linalg.norm(co[edges[:, 0]] - co[edges[:, 1]], axis=1)
        # relative strain only for edges >= 1 cm (mm-edges at seams give meaningless ratios);
        # short edges are judged by their absolute elongation instead
        long_e = rest_len >= 0.01
        ln = np.where(long_e, cur_len / np.maximum(rest_len, 1e-9), 1.0)
        abs_grow = float((cur_len - rest_len)[~long_e].max()) if (~long_e).any() else 0.0
        # rigid reference normal: rotate rest normal by the dominant bone of the face's first vertex
        n_def = normals(co)
        bone_rot = {}
        for j, bn in enumerate(names):
            pb = arm.pose.bones[bn]
            bone_rot[j] = (pb.matrix @ arm.data.bones[bn].matrix_local.inverted()).to_3x3()
        R = np.array([np.array(bone_rot[dom[t[0]]]) for t in tris])
        n_ref = np.einsum("fij,fj->fi", R, n_rest)
        folded = np.nonzero((n_def * n_ref).sum(1) < 0)[0]
        isect = isect_pairs(co, tris) - rest_isect
        loc = lambda vi: names[dom[vi]]  # noqa: E731
        by_bone = {}
        for fa, fb in isect:
            k = loc(tris[fa][0]) + " x " + loc(tris[fb][0])
            by_bone[k] = by_bone.get(k, 0) + 1
        imax, imin = int(ln.argmax()), int(ln.argmin())
        status = "PASS"
        def grade(val, warn, failv, higher_is_bad=True):
            nonlocal status
            bad_f = val >= failv if higher_is_bad else val <= failv
            bad_w = val >= warn if higher_is_bad else val <= warn
            if bad_f:
                status = "FAIL"
            elif bad_w and status == "PASS":
                status = "WARN"
        grade(abs(vr - 1), THRESH["volume_warn"], THRESH["volume_fail"])
        grade(float(ln.max()), THRESH["stretch_warn"], THRESH["stretch_fail"])
        grade(float(ln.min()), THRESH["compress_warn"], THRESH["compress_fail"], higher_is_bad=False)
        grade(len(folded), THRESH["folded_warn"], THRESH["folded_fail"])
        grade(abs_grow, THRESH["short_edge_growth_warn_m"], THRESH["short_edge_growth_fail_m"])
        grade(len(isect), THRESH["new_isect_warn"], THRESH["new_isect_fail"])
        results[name] = dict(
            status=status, volume_ratio=round(vr, 4),
            max_stretch=round(float(ln.max()), 3), max_stretch_at=loc(edges[imax][0]),
            min_compress=round(float(ln.min()), 3), min_compress_at=loc(edges[imin][0]),
            short_edge_max_growth_mm=round(abs_grow * 1000, 1),
            folded_triangles=int(len(folded)),
            folded_by_bone={b: int(c) for b, c in zip(*np.unique([loc(tris[f][0]) for f in folded],
                                                                return_counts=True))} if len(folded) else {},
            new_self_intersections=len(isect), new_self_intersections_by_bones=by_bone)
        log(f"{name:22s} {status:4s} vol {vr:.3f} stretch {ln.max():.2f}@{loc(edges[imax][0])} "
            f"compress {ln.min():.2f}@{loc(edges[imin][0])} folded {len(folded)} new-isect {len(isect)}")
    reset(arm)
    if sha256(src) != h:
        fail("INPUT CHANGED")
    rep = dict(blender=bpy.app.version_string, input=os.path.relpath(src), thresholds=THRESH,
               structure=st, rest_self_intersections=len(rest_isect), poses=results,
               summary={s: sum(r["status"] == s for r in results.values()) for s in ("PASS", "WARN", "FAIL")})
    os.makedirs(os.path.dirname(os.path.abspath(a.report)), exist_ok=True)
    with open(a.report, "w") as f:
        json.dump(rep, f, indent=2)
    log(f"summary {rep['summary']}; structure issues {len(st['issues'])}")
    sys.exit(1 if st["issues"] else 0)


if __name__ == "__main__":
    main()
