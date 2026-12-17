"""Phase 3 – build the game rig for the prepared Meshy character and skin Body_LOD_3000.

Input : the prepared stage file written by prepare_character.py
Output: assets/character/work/Character_LowPoly_v002.blend (new file; input untouched)

Joint positions are MEASURED on the mesh (cross-section centres of arm/leg/torso at
landmark heights from prepare_character.landmarks), not taken from a template.
Left bones (.L, +X – Blender convention for a character looking along -Y) are built and
mirrored exactly to .R. Every limb bone has its local X axis as main bend axis
(knee/elbow bend = rotation about local X), local Y along the bone, local Z pointing
forward (-Y) for vertical bones.

Skinning: Blender heat weights as a starting point, then deterministic clean-up:
  * strict left/right separation (thighs and arms touch the torso in the rest pose)
  * rigid zones: head above chin -> Head, fists -> Hand, shoe soles -> Foot/Toe
  * max 4 influences, weights < 0.02 dropped, normalised
  * left side computed, right side mirrored (mesh is exactly symmetric)

    python tools/blender/create_rig.py \
        --input assets/character/work/stages/v002_stage1_prepared.blend \
        --output assets/character/work/Character_LowPoly_v002.blend \
        --report docs/character/phase23/rig_report.json
"""

import argparse
import hashlib
import json
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prepare_character import landmarks  # noqa: E402  single source for landmarks

MAX_INFLUENCES = 4
MIN_WEIGHT = 0.02
DEFORM_BONES = ["Pelvis", "Spine", "Chest", "Neck", "Head",
                "Shoulder.L", "UpperArm.L", "LowerArm.L", "Hand.L",
                "UpperLeg.L", "LowerLeg.L", "Foot.L", "Toe.L"]


def log(m):
    print(f"[create_rig] {m}")


def fail(m):
    print(f"[create_rig] ERROR: {m}", file=sys.stderr)
    sys.exit(1)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def surface_samples(obj, n=400_000, seed=1):
    me = obj.data
    me.calc_loop_triangles()
    tri = np.array([t.vertices[:] for t in me.loop_triangles])
    co = np.array([v.co[:] for v in me.vertices])
    A, B, C = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    w = 0.5 * np.linalg.norm(np.cross(B - A, C - A), axis=1)
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(w), n, p=w / w.sum())
    r1, r2 = rng.random(n), rng.random(n)
    s = np.sqrt(r1)
    return A[idx] * (1 - s)[:, None] + B[idx] * (s * (1 - r2))[:, None] + C[idx] * (s * r2)[:, None]


def section(S, z, xlo, xhi, dz=0.012):
    """Centre (bbox mid) of the surface slice at height z within xlo..xhi."""
    m = (np.abs(S[:, 2] - z) < dz) & (S[:, 0] >= xlo) & (S[:, 0] <= xhi)
    if m.sum() < 20:
        fail(f"no surface found at z={z:.3f} x=[{xlo:.2f},{xhi:.2f}]")
    P = S[m]
    return Vector(((P[:, 0].min() + P[:, 0].max()) / 2, (P[:, 1].min() + P[:, 1].max()) / 2, z)), \
        float(P[:, 0].max() - P[:, 0].min())


def measure_joints(body):
    S = surface_samples(body)
    co = np.array([v.co[:] for v in body.data.vertices])
    L = landmarks(co)
    ax = L["arm_inner_x"]
    J = {}
    # torso centre line (y from the torso slice, x = 0 by symmetry)
    def torso(z):
        c, _ = section(S, z, -ax + 0.01, ax - 0.01)
        return Vector((0.0, c.y, z))
    hip_z = L["crotch"] + 0.085
    J["pelvis"] = torso(hip_z)
    J["spine"] = torso(L["belt_top"] + 0.02)
    J["chest"] = torso(L["belt_top"] + 0.20)
    J["neck"] = torso(L["collar"] - 0.01)
    neck_top_z = L["chin"] + 0.01
    J["head"] = Vector((0.0, section(S, neck_top_z, -0.08, 0.08)[0].y, neck_top_z))
    J["head_top"] = Vector((0.0, J["head"].y, L["head_top"]))
    # arm (left = +X): centres of arm sections
    def arm(z):
        return section(S, z, ax, 0.5)[0]
    J["wrist"] = arm(L["wrist"])
    J["elbow"] = arm(L["elbow"])
    up = arm(L["sleeve_hem"] + 0.03)            # upper arm just above sleeve hem
    d = (up - J["elbow"]).normalized()
    sh_z = L["shoulder_top"] - 0.09              # glenohumeral centre ~9 cm under shoulder top
    t = (sh_z - J["elbow"].z) / d.z
    J["shoulder"] = J["elbow"] + d * t
    J["clavicle"] = Vector((0.03, J["neck"].y + 0.01, L["collar"] - 0.05))
    J["fist"] = arm(L["fist_bottom"] + 0.04)
    J["elbow"].y += 0.012                       # tiny backward offset: defines bend direction
    # leg (left = +X)
    def leg(z):
        return section(S, z, 0.005, ax)[0]
    hip = leg(L["crotch"] - 0.06)
    J["hip"] = Vector((hip.x, J["pelvis"].y, hip_z))
    J["knee"] = leg(L["knee"])
    J["knee"].y -= 0.012                        # tiny forward offset: knee bends forward
    shin = leg(L["shoe_top"] + 0.06)
    ankle_z = L["shoe_top"] - 0.015
    J["ankle"] = Vector((shin.x, shin.y + 0.01, ankle_z))
    foot = S[(S[:, 2] < 0.04) & (S[:, 0] > 0.0)]
    toe_tip_y = float(foot[:, 1].min())
    heel_y = float(foot[:, 1].max())
    J["ball"] = Vector((J["ankle"].x, heel_y + 0.72 * (toe_tip_y - heel_y), 0.035))
    J["toe_tip"] = Vector((J["ankle"].x, toe_tip_y + 0.01, 0.03))
    return J, L


def build_armature(J, col):
    arm_data = bpy.data.armatures.new("Armature")
    arm = bpy.data.objects.new("Armature", arm_data)
    col.objects.link(arm)
    arm_data.display_type = "OCTAHEDRAL"
    arm.show_in_front = True
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    fwd = Vector((0, -1, 0))

    def bone(name, head, tail, parent=None, connect=False, roll_to=fwd, deform=True):
        b = eb.new(name)
        b.head, b.tail = head, tail
        b.align_roll(roll_to)
        if parent:
            b.parent = eb[parent]
            b.use_connect = connect
        b.use_deform = deform
        return b

    up = Vector((0, 0, 1))
    bone("Root", Vector((0, 0, 0)), Vector((0, -0.3, 0)), roll_to=up, deform=False)
    bone("Pelvis", J["pelvis"], J["spine"], "Root")
    bone("Spine", J["spine"], J["chest"], "Pelvis", True)
    bone("Chest", J["chest"], J["neck"], "Spine", True)
    bone("Neck", J["neck"], J["head"], "Chest", True)
    bone("Head", J["head"], J["head_top"], "Neck", True)
    # left arm – for near-vertical limb bones Z points forward, X sideways
    bone("Shoulder.L", J["clavicle"], J["shoulder"], "Chest", roll_to=up)
    bone("UpperArm.L", J["shoulder"], J["elbow"], "Shoulder.L", True)
    bone("LowerArm.L", J["elbow"], J["wrist"], "UpperArm.L", True)
    bone("Hand.L", J["wrist"], J["fist"], "LowerArm.L", True)
    # left leg
    bone("UpperLeg.L", J["hip"], J["knee"], "Pelvis")
    bone("LowerLeg.L", J["knee"], J["ankle"], "UpperLeg.L", True)
    bone("Foot.L", J["ankle"], J["ball"], "LowerLeg.L", True, roll_to=up)
    bone("Toe.L", J["ball"], J["toe_tip"], "Foot.L", True, roll_to=up)
    # exact mirror -> .R (Blender's symmetrize keeps mirrored rolls)
    for b in eb:
        b.select = b.select_head = b.select_tail = b.name.endswith(".L")
    bpy.ops.armature.symmetrize(direction="NEGATIVE_X")
    bpy.ops.object.mode_set(mode="OBJECT")
    names = sorted(b.name for b in arm_data.bones)
    expected = sorted(["Root", "Pelvis", "Spine", "Chest", "Neck", "Head"] +
                      [f"{n}.{s}" for n in ("Shoulder", "UpperArm", "LowerArm", "Hand",
                                            "UpperLeg", "LowerLeg", "Foot", "Toe") for s in "LR"])
    if names != expected:
        fail(f"bone set mismatch: {set(names) ^ set(expected)}")
    return arm


# ----------------------------------------------------------------- joint loops

def add_joint_loops(body, J, L):
    """Horizontal cut rings exactly at knee and elbow height (limbs are near vertical).
    Adds vertices only; the surface shape is unchanged (points lie on existing faces).
    Cuts are made per side with mirrored regions, so the mesh stays mirror-exact."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(body.data)
    n0 = len(bm.verts)
    cuts = []
    for sgn in (1, -1):
        for name, z, region in (
                ("knee", J["knee"].z, lambda c: sgn * c.x > 0.004 and abs(c.z - J["knee"].z) < 0.12),
                ("elbow", J["elbow"].z, lambda c: sgn * c.x > L["arm_inner_x"] and abs(c.z - J["elbow"].z) < 0.12)):
            faces = [f for f in bm.faces if region(f.calc_center_median())]
            geom = faces + list({e for f in faces for e in f.edges}) + list({v for f in faces for v in f.verts})
            bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, 0, z), plane_no=(0, 0, 1))
            cuts.append(f"{name}{'.L' if sgn > 0 else '.R'}@z={z:.3f}")
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()
    return dict(cuts=cuts, vertices_added=len(body.data.vertices) - n0,
                triangles=sum(len(p.vertices) - 2 for p in body.data.polygons))


# ----------------------------------------------------------------- weights

def weight_matrix(obj, bones):
    nv = len(obj.data.vertices)
    W = np.zeros((nv, len(bones)))
    gi = {g.index: bones.index(g.name) for g in obj.vertex_groups if g.name in bones}
    for v in obj.data.vertices:
        for g in v.groups:
            if g.group in gi:
                W[v.index, gi[g.group]] = g.weight
    return W


def write_weights(obj, bones, W):
    for g in list(obj.vertex_groups):
        obj.vertex_groups.remove(g)
    groups = [obj.vertex_groups.new(name=b) for b in bones]
    for j, g in enumerate(groups):
        idx = np.nonzero(W[:, j] > 0)[0]
        for i in idx:
            g.add([int(i)], float(W[i, j]), "REPLACE")


def clean_weights(obj, J, L, bones):
    co = np.array([v.co[:] for v in obj.data.vertices])
    W = weight_matrix(obj, bones)
    bi = {b: i for i, b in enumerate(bones)}
    x, z = co[:, 0], co[:, 2]
    side_l = np.array([b.endswith(".L") for b in bones])
    side_r = np.array([b.endswith(".R") for b in bones])
    # 1) strict side separation (centre strip |x|<5 mm may keep both)
    W[x > 0.005][:, side_r] = 0  # (no-op form kept for clarity below)
    W[np.ix_(x > 0.005, side_r)] = 0
    W[np.ix_(x < -0.005, side_l)] = 0
    # 2) rigid zones
    def only(mask, weights):
        W[mask] = 0
        for b, w in weights.items():
            W[mask, bi[b]] = w
    for s, sgn in (("L", 1), ("R", -1)):
        sx = x * sgn
        # arm region is bounded below by the fist: the shoes also reach |x| > arm_inner_x
        arm = (sx > L["arm_inner_x"]) & (z > L["fist_bottom"] - 0.02)
        only(arm & (z < J["wrist"].z - 0.025), {f"Hand.{s}": 1.0})
        foot = (sx > 0.0) & (z < J["ankle"].z - 0.03)
        toe = foot & (co[:, 1] < J["ball"].y - 0.01)
        only(foot & ~toe, {f"Foot.{s}": 1.0})
        only(toe, {f"Toe.{s}": 1.0})
        # sleeve/upper arm: no torso influence below the armpit on the outer arm
        upper = arm & (z < J["shoulder"].z - 0.05) & (z > J["elbow"].z + 0.03)
        for b in ("Chest", "Spine", "Pelvis"):
            W[upper, bi[b]] = 0
        # thighs: keep Pelvis/Spine out of the lower thigh
        thigh = (sx > 0.005) & (z < L["crotch"] - 0.08) & (z > J["knee"].z + 0.05) & ~arm
        for b in ("Spine", "Chest"):
            W[thigh, bi[b]] = 0
    only(z > J["head"].z + 0.02, {"Head": 1.0})
    # crotch seam: centre strip mostly Pelvis so a raised thigh does not tear the seam
    crotch = (np.abs(x) < 0.045) & (z > L["crotch"] - 0.05) & (z < J["pelvis"].z)
    t = np.clip(np.abs(x[crotch]) / 0.045, 0, 1)          # 0 at the seam .. 1 at 4.5 cm
    for i, ti in zip(np.nonzero(crotch)[0], t):
        legw = W[i, bi["UpperLeg.L"]] + W[i, bi["UpperLeg.R"]]
        keep = 0.35 + 0.65 * ti                             # share the legs keep
        if legw > 0:
            W[i, bi["UpperLeg.L"]] *= keep
            W[i, bi["UpperLeg.R"]] *= keep
            W[i, bi["Pelvis"]] += legw * (1 - keep)
    # 3) prune + limit + normalise
    W[W < MIN_WEIGHT] = 0
    order = np.argsort(-W, axis=1)
    keep = np.zeros_like(W, bool)
    np.put_along_axis(keep, order[:, :MAX_INFLUENCES], True, axis=1)
    W[~keep] = 0
    s = W.sum(1)
    unweighted = np.nonzero(s == 0)[0]
    s[s == 0] = 1
    W = W / s[:, None]
    # 4) mirror left -> right exactly (mesh is mirror-exact)
    kd = KDTree(len(co))
    for i, v in enumerate(co):
        kd.insert(v, i)
    kd.balance()
    mirror = np.array([kd.find((-v[0], v[1], v[2]))[1] for v in co])
    flip = [bones.index(b.replace(".L", ".R")) if b.endswith(".L") else
            bones.index(b.replace(".R", ".L")) if b.endswith(".R") else bones.index(b) for b in bones]
    right = x < -0.0005
    W[right] = W[mirror[right]][:, flip]
    return W, dict(unweighted_vertices_before_fix=int(len(unweighted)))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--report", required=True)
    p.add_argument("--overwrite", action="store_true")
    a = p.parse_args(argv)
    inp, out = os.path.abspath(a.input), os.path.abspath(a.output)
    if inp == out:
        fail("output must differ from input")
    if os.path.exists(out) and not a.overwrite:
        fail(f"output exists, pass --overwrite to rebuild: {out}")
    h = sha256(inp)
    bpy.ops.wm.open_mainfile(filepath=inp, load_ui=False)
    if "RIG" not in bpy.data.collections or "Body_LOD_3000" not in bpy.data.objects:
        fail("input is not a prepared file (run prepare_character.py first)")
    if "Armature" in bpy.data.objects:
        fail("input already contains an Armature")
    body = bpy.data.objects["Body_LOD_3000"]
    body.hide_set(False)
    J, L = measure_joints(body)
    loops = add_joint_loops(body, J, L)
    log(f"joint loops: {loops}")
    log("joints: " + ", ".join(f"{k}=({v.x:.3f},{v.y:.3f},{v.z:.3f})" for k, v in J.items()))
    arm = build_armature(J, bpy.data.collections["RIG"])
    # bind with heat weights
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    body.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    bones = [b.name for b in arm.data.bones if b.use_deform]
    W, info = clean_weights(body, J, L, bones)
    write_weights(body, bones, W)
    mod = next(m for m in body.modifiers if m.type == "ARMATURE")
    mod.name = "Armature"
    mod.use_deform_preserve_volume = False   # linear blend = what game engines do
    body.parent = arm
    # the other LODs are kept unrigged for now (documented); weights transfer later
    nz = (W > 0).sum(1)
    rep = dict(blender=bpy.app.version_string, input=os.path.relpath(inp), input_sha256=h,
               output=os.path.relpath(out),
               joints={k: [round(c, 4) for c in v] for k, v in J.items()},
               bones=[dict(name=b.name, parent=b.parent.name if b.parent else None,
                           head=[round(c, 4) for c in b.head_local], tail=[round(c, 4) for c in b.tail_local],
                           length=round(b.length, 4), deform=b.use_deform,
                           x_axis=[round(c, 3) for c in b.matrix_local.col[0][:3]],
                           z_axis=[round(c, 3) for c in b.matrix_local.col[2][:3]])
                      for b in arm.data.bones],
               weights=dict(max_influences=int(nz.max()), mean_influences=round(float(nz.mean()), 2),
                            vertices_with_0_influences=int((nz == 0).sum()),
                            per_bone_vertices={b: int((W[:, i] > 0).sum()) for i, b in enumerate(bones)},
                            **info),
               joint_loops=loops,
               armature_modifier=dict(preserve_volume=False, note="linear blend skinning"))
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=False)
    if sha256(inp) != h:
        fail("INPUT CHANGED")
    os.makedirs(os.path.dirname(os.path.abspath(a.report)), exist_ok=True)
    with open(a.report, "w") as f:
        json.dump(rep, f, indent=2)
    log(f"written {out}; max influences {rep['weights']['max_influences']}, "
        f"unweighted verts {rep['weights']['vertices_with_0_influences']}")


if __name__ == "__main__":
    main()
