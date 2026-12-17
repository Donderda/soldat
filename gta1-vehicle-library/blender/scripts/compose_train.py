"""Stellt aus den einzeln gebauten Wagen einen Zugverband zusammen und exportiert ihn als GLB.

    python3 blender/scripts/compose_train.py L M M L            # intakt
    python3 blender/scripts/compose_train.py L M L --level 1    # beschädigt
    python3 blender/scripts/compose_train.py L M --vehicle train

L = Triebwagen (lead), M = Mittelwagen (middle). Ein Triebwagen am Zugende wird
um 180° gedreht, damit sein Führerstand nach außen zeigt. Die Wagen werden über
die Kupplungs-Empties COUPLER_F/COUPLER_R aneinandergesetzt.
"""
import argparse
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT)]

import bpy  # noqa: E402
import addon_utils  # noqa: E402
from mathutils import Matrix  # noqa: E402

CODES = {"L": "lead", "M": "middle", "T": "lead"}


def descendants(ob):
    out = [ob]
    for c in ob.children:
        out += descendants(c)
    return out


def duplicate_tree(root, collection, prefix):
    mapping = {}
    for o in descendants(root):
        c = o.copy()
        c.name = f"{prefix}{o.name.split('__DMG')[0]}"
        collection.objects.link(c)
        mapping[o] = c
    for o, c in mapping.items():
        if o.parent in mapping:
            c.parent = mapping[o.parent]
    return mapping[root], mapping


def coupler_y(root, end, level):
    sfx = f"__DMG{level}" if level else ""
    for o in descendants(root):
        if o.name.split("__DMG")[0].endswith(f"__COUPLER_{end}") and (not level or o.name.endswith(sfx)):
            return (root.matrix_world.inverted() @ o.matrix_world.translation).y
    raise KeyError(f"COUPLER_{end} fehlt in {root.name}")


def compose(seq, vid="train", level=0, out=None):
    blend = next((ROOT / "vehicles").glob(f"*/{vid}/{vid}.blend"))
    bpy.ops.wm.open_mainfile(filepath=str(blend))
    addon_utils.enable("io_scene_gltf2", default_set=True)
    bpy.context.preferences.addons["io_scene_gltf2"].preferences.KHR_materials_variants_ui = True
    sc = bpy.context.scene
    col = bpy.data.collections.new(f"CONSIST_{seq}")
    sc.collection.children.link(col)
    top = bpy.data.objects.new(f"{vid}_consist_{seq}", None)
    col.objects.link(top)
    sfx = f"__DMG{level}" if level else ""
    y_next = 0.0  # Weltposition der Kupplungsspitze, an die der nächste Wagen anschließt
    for i, code in enumerate(seq):
        uid = f"{vid}_{CODES[code]}"
        src = bpy.data.objects[uid + sfx]
        reverse = code in "LT" and i == len(seq) - 1 and i > 0
        yF, yR = coupler_y(src, "F", level), coupler_y(src, "R", level)
        if reverse:
            yF, yR = -yR, -yF
        # erster Wagen: Ursprung bei 0; folgende: vordere Kupplung an die hintere des Vorgängers
        y0 = 0.0 if i == 0 else y_next - yF
        root, _ = duplicate_tree(src, col, f"car{i + 1}_")
        root.matrix_world = Matrix.Translation((0, y0, 0)) @ Matrix.Rotation(math.pi if reverse else 0, 4, "Z")
        root.parent = top
        y_next = y0 + yR
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for o in col.all_objects:
        o.select_set(True)
    out = Path(out or ROOT / "exports/glb" / vid / f"{vid}_consist_{seq}" f"{'_dmg' + str(level) if level else ''}.glb")
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_animations=False, export_extras=True)
    print(f"{out.relative_to(ROOT)}: {len(seq)} Wagen")
    from blender.scripts import render
    meshes = [o for o in col.all_objects if o.type == "MESH"]
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in meshes:
            o.hide_render = True
    pdir = ROOT / "exports/previews" / vid
    for v in ("iso", "side", "top"):
        render.render_view(meshes, v, pdir / f"consist_{seq}{'_dmg' + str(level) if level else ''}_{v}.png", size=900)
    return col


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cars", nargs="+", help="Folge aus L (Triebwagen) und M (Mittelwagen)")
    ap.add_argument("--vehicle", default="train")
    ap.add_argument("--level", type=int, default=0)
    ap.add_argument("--out")
    a = ap.parse_args()
    compose("".join(a.cars).upper(), a.vehicle, a.level, a.out)
