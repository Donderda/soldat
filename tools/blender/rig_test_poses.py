"""Shared test-pose definitions for validate_rig.py and render_rig_tests.py.

A pose is a list of operations applied in order (parents before children):
  ("aim", bone, (x, y, z))        bone's Y axis points along the WORLD direction
  ("rot", bone, axis, degrees)    extra local rotation (axis "X"/"Y"/"Z")
Directions are in armature space: +Z up, -Y = character's front, +X = character's left.
Using world directions keeps the tests independent of bone-roll sign conventions.
"""

import math

import bpy
from mathutils import Matrix, Vector


def _d(deg_from_down, forward=0.0, side=0.0):
    """Helper: direction from 'straight down' rotated forward (-Y) and sideways (+X)."""
    a = math.radians(deg_from_down)
    return Vector((math.sin(a) * side, -math.sin(a) * forward, -math.cos(a))).normalized()


def mirror(ops):
    out = []
    for op in ops:
        b = op[1].replace(".L", ".#").replace(".R", ".L").replace(".#", ".R")
        if op[0] == "aim":
            x, y, z = op[2]
            out.append(("aim", b, (-x, y, z)))
        else:  # mirrored local rotation: X keeps sign (bend), Y/Z flip
            out.append(("rot", b, op[2], op[3] if op[2] == "X" else -op[3]))
    return out


ARMS_SIDE_90 = [("aim", "UpperArm.L", (1, 0, 0)), ("aim", "LowerArm.L", (1, 0, 0)),
                ("aim", "Hand.L", (1, 0, -0.15))]
ARMS_FWD_90 = [("aim", "UpperArm.L", (0.08, -1, 0)), ("aim", "LowerArm.L", (0.05, -1, 0)),
               ("aim", "Hand.L", (0.05, -1, -0.15))]
ELBOW_90 = [("aim", "LowerArm.L", (0.02, -1, 0)), ("aim", "Hand.L", (0.02, -1, -0.1))]
ARMS_CROSSED = [("aim", "UpperArm.L", (0.15, -0.55, -0.82)), ("aim", "LowerArm.L", (-1, -0.35, 0.05)),
                ("aim", "Hand.L", (-1, -0.2, 0))]
KNEE_90 = [("aim", "LowerLeg.L", (0, 1, 0)), ("aim", "Foot.L", (0, 0.2, -1))]
THIGH_FWD = [("aim", "UpperLeg.L", (0, -1, -0.05)), ("aim", "LowerLeg.L", (0, -0.05, -1)),
             ("aim", "Foot.L", (0, -1, -0.25))]
ONE_LEG = [("aim", "UpperLeg.L", _d(55, forward=1)), ("aim", "LowerLeg.L", _d(35, forward=-1)),
           ("rot", "Pelvis", "Z", 0.0), ("aim", "Foot.L", (0, -1, -0.6))]
STRIDE = [("aim", "UpperLeg.L", _d(32, forward=1)), ("aim", "LowerLeg.L", _d(8, forward=1)),
          ("aim", "Foot.L", (0, -1, -0.05)),
          ("aim", "UpperLeg.R", _d(28, forward=-1)), ("aim", "LowerLeg.R", _d(55, forward=-1)),
          ("aim", "Foot.R", (0, -0.4, -1))]

POSES = {
    "00_rest": [],
    "01_arms_side_90": ARMS_SIDE_90 + mirror(ARMS_SIDE_90),
    "02_arms_forward_90": ARMS_FWD_90 + mirror(ARMS_FWD_90),
    "03_elbows_90": ELBOW_90 + mirror(ELBOW_90),
    "04_arms_crossed": ARMS_CROSSED + mirror(ARMS_CROSSED),
    "05_knee_90": KNEE_90,
    "06_thigh_forward_90": THIGH_FWD,
    "07_one_leg_stance": ONE_LEG,
    "08_stride": STRIDE,
    "09_lean_forward": [("rot", "Spine", "X", 12), ("rot", "Chest", "X", 10)],
    "10_lean_back": [("rot", "Spine", "X", -10), ("rot", "Chest", "X", -8)],
    "11_torso_twist": [("rot", "Spine", "Y", 15), ("rot", "Chest", "Y", 20), ("rot", "Neck", "Y", -10)],
    "12_run_asym": STRIDE + [
        ("rot", "Spine", "X", 8), ("rot", "Chest", "Y", -10),
        ("aim", "UpperArm.L", _d(40, forward=-1, side=0.15)), ("aim", "LowerArm.L", _d(65, forward=-0.6)),
        ("aim", "UpperArm.R", _d(45, forward=1, side=-0.15)), ("aim", "LowerArm.R", _d(95, forward=1)),
        ("aim", "Hand.R", _d(95, forward=1))],
}


def reset(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def apply_pose(arm, ops):
    reset(arm)
    for op in ops:
        pb = arm.pose.bones.get(op[1])
        if pb is None:
            raise KeyError(f"pose references unknown bone {op[1]}")
        if op[0] == "aim":
            M = pb.matrix.copy()
            cur = M.col[1].to_3d().normalized()
            q = cur.rotation_difference(Vector(op[2]).normalized())
            R = q.to_matrix() @ M.to_3x3()
            pb.matrix = Matrix.Translation(M.translation) @ R.to_4x4()
        elif op[0] == "rot":
            pb.rotation_quaternion = pb.rotation_quaternion @ \
                Matrix.Rotation(math.radians(op[3]), 4, op[2]).to_quaternion()
        bpy.context.view_layer.update()
