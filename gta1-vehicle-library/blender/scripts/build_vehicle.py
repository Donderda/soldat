"""Baut ein Fahrzeug komplett: .blend, GLB je Schadensstufe (mit Farb-/Lichtvarianten),
FBX (intakt), Vorschauen, Draufsicht-QS, Statistik und Modell-README.

    python3 blender/scripts/build_vehicle.py beast_gts [weitere IDs …]
"""
import json
import math
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import bpy  # noqa: E402

import specio  # noqa: E402
from blender.generators import damage as dmg  # noqa: E402
from blender.generators.assemble import build_road_vehicle  # noqa: E402
from blender.generators.frame import Frame  # noqa: E402
from blender.generators.rail import build_rail_car  # noqa: E402
from blender.generators.meshutil import tri_count  # noqa: E402
from blender.materials import variants as var  # noqa: E402
from blender.materials.library import Palette  # noqa: E402
from blender.scripts import model_doc, previews, qa  # noqa: E402
from blender.templates.vehicle_scene import level_collection, reset_scene  # noqa: E402

LEVEL_NAMES = {0: "intakt", 1: "leicht beschädigt", 2: "stark beschädigt", 3: "Wrack"}
LEVEL_NAMES_3 = {0: "intakt", 1: "beschädigt", 2: "ausgebrannt"}


def find_spec(vid):
    hits = list((ROOT / "vehicles").glob(f"*/{vid}/spec.json"))
    if not hits:
        raise SystemExit(f"Kein Spec für {vid}")
    return hits[0]


def catalog_entry(vid):
    data = json.loads((ROOT / "data/vehicles.json").read_text())
    vs = data["vehicles"] if isinstance(data, dict) else data
    return next(v for v in vs if v["id"] == vid)


def metrics(ref):
    return json.loads((ROOT / "data/sprite_metrics.json").read_text())["sprites"][ref]


def add_root(name, objs, collection):
    root = bpy.data.objects.new(name, None)
    root.empty_display_type = "PLAIN_AXES"
    collection.objects.link(root)
    # Wurzel liegt im Ursprung: Weltmatrix = matrix_basis der direkten Kinder.
    # Kinder von Teilen (z. B. Radsatz -> Drehgestell) bekommen eine echte lokale Matrix
    # ohne Parent-Inverse, damit Kopien und Exporte stabil bleiben.
    from mathutils import Matrix
    for o in objs.values():
        pk = o.get("parent_key")
        par = objs.get(pk) if pk else None
        mw = o.matrix_basis.copy()
        o.parent = par or root
        o.matrix_parent_inverse = Matrix.Identity(4)
        o.matrix_basis = (par.matrix_basis.inverted() @ mw) if par else mw
    return root


def add_anchors(uid, level, objs, collection):
    """Empties: Lichtquellen (LIGHTSRC_*) an jeder Leuchte, Kupplungspunkte (COUPLER_F/R)."""
    sfx = f"__DMG{level}" if level else ""
    bpy.context.view_layer.update()
    for k, o in list(objs.items()):
        if k.startswith("light_"):
            e = bpy.data.objects.new(f"{uid}__LIGHTSRC_{k[6:]}{sfx}", None)
            e.empty_display_type = "SINGLE_ARROW"
            e.empty_display_size = 0.2
            collection.objects.link(e)
            e.parent = o
            # Abstrahlrichtung: vordere Leuchten −Y, hintere +Y (lokale −Y-Achse des Empties)
            e.rotation_euler = (0, 0, math.pi if o.location.y > 0 else 0)
        if o.get("coupler"):
            e = bpy.data.objects.new(f"{uid}__COUPLER_{o['coupler']}{sfx}", None)
            e.empty_display_type = "SPHERE"
            e.empty_display_size = 0.1
            collection.objects.link(e)
            e.parent = o
            e.location = (0, -0.08 if o["coupler"] == "F" else 0.08, 0)


def level_objects(collection):
    return [o for o in collection.all_objects]


def export_level(vid, level, collection, path_glb, path_fbx=None):
    """Exportiert eine Stufe; die Objekte tragen dabei die Basisnamen ohne __DMG-Suffix."""
    suffix = f"__DMG{level}"
    renamed = []
    if level:
        base_objs = [o for o in bpy.data.objects if "__DMG" not in o.name]
        for o in base_objs:
            o.name = o.name + "__tmp"
            renamed.append(o)
        for o in collection.all_objects:
            o.name = o.name.replace(suffix, "")
    bpy.ops.object.select_all(action="DESELECT")
    for o in collection.all_objects:
        o.select_set(True)
    path_glb.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(path_glb), export_format="GLB", use_selection=True,
                              export_yup=True, export_apply=True, export_animations=False,
                              export_morph=False, export_extras=True)
    if path_fbx:
        path_fbx.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.fbx(filepath=str(path_fbx), use_selection=True, object_types={"MESH", "EMPTY"},
                                 axis_forward="-Z", axis_up="Y", apply_unit_scale=True, use_mesh_modifiers=True)
    if level:
        for o in collection.all_objects:
            o.name = o.name + suffix
        for o in renamed:
            o.name = o.name[: -len("__tmp")]


def unit_specs(spec):
    """Ein Spec beschreibt ein Fahrzeug oder (Schiene) mehrere Wagen ("cars")."""
    if "cars" not in spec:
        return {spec["id"]: spec}
    shared = {k: v for k, v in spec.items() if k not in ("cars", "id")}
    out = {}
    for key, car in spec["cars"].items():
        u = json.loads(json.dumps(shared))
        u.update(car)
        u["id"] = f"{spec['id']}_{key}"
        u["palette"] = {**shared.get("palette", {}), **car.get("palette", {})}
        out[u["id"]] = u
    return out


def build(vid):
    t0 = time.time()
    spec_path = find_spec(vid)
    spec = specio.load(spec_path)
    cat = catalog_entry(vid)
    vdir = spec_path.parent
    levels = int(cat.get("damage_levels", 4))
    rail = spec.get("category") == "rail"
    root_col = reset_scene(vid)
    pal = Palette(vid, spec.get("palette"))
    units = unit_specs(spec)

    built = {}
    for uid, us in units.items():
        sm = metrics(us["ref"])
        L, W = sm["length_px"], sm["width_px"]
        fr = Frame(L, W)
        upal = Palette(uid if len(units) > 1 else vid, us.get("palette"))
        upal.vid = vid if len(units) == 1 else uid
        ucol = root_col if len(units) == 1 else bpy.data.collections.new(f"UNIT_{uid}")
        if len(units) > 1:
            root_col.children.link(ucol)
        cols, objsets = {}, {}
        cols[0] = level_collection(ucol, uid, 0)
        builder = build_rail_car if rail else build_road_vehicle
        objsets[0] = builder(us, sm["outline"], L, W, cols[0], upal)
        for lv in range(1, levels):
            cols[lv] = level_collection(ucol, uid, lv)
            objsets[lv] = dmg.copy_objects(objsets[0], cols[lv], lv)
            if rail:
                dmg.damage_rail(objsets[lv], us, fr, upal, lv, levels)
            else:
                dmg.damage_road(objsets[lv], us, fr, upal, lv)
        for lv in range(levels):
            add_anchors(uid, lv, objsets[lv], cols[lv])
            add_root(uid if lv == 0 else f"{uid}__DMG{lv}", objsets[lv], cols[lv])
        built[uid] = dict(spec=us, sm=sm, L=L, W=W, cols=cols, objsets=objsets, pal=upal)

    # Varianten (szenenweit registriert, je Einheit zugeordnet)
    remaps = [(city, g["remap24_hls"]) for city, lst in cat.get("g24", {}).items() for g in lst[:1]
              if any(any(x) for x in g.get("remap24_hls", []))]
    all_mesh = [o for b in built.values() for c in b["cols"].values() for o in c.all_objects if o.type == "MESH"]
    lvars = var.used_light_variants(all_mesh)
    pv_by_unit = {}
    names = []
    for uid, b in built.items():
        roles = {m.get("role", "") for c in b["cols"].values() for o in c.all_objects if o.type == "MESH"
                 for m in o.data.materials if m}
        home = {"liberty-city": "liberty_city", "san-andreas": "san_andreas",
                "vice-city": "vice_city"}.get(b["spec"].get("ref_city"))
        pv = var.paint_variants(remaps, b["spec"].get("liveries"), b["pal"], roles, home)
        pv_by_unit[uid] = pv
        names += [n for n, _ in pv if n not in names]
    index = var.register_variants(names + lvars)
    for uid, b in built.items():
        meshes = [o for c in b["cols"].values() for o in c.all_objects if o.type == "MESH"]
        var.apply_variants(meshes, b["pal"], pv_by_unit[uid], index)

    exp = ROOT / "exports"
    old = json.loads((vdir / "stats.json").read_text()) if (vdir / "stats.json").exists() else {}
    stats = {"id": vid, "units": {}, "variants": {"paint": names, "lights": lvars}}
    for uid, b in built.items():
        st = {"levels": {}}
        for lv, objs in b["objsets"].items():
            per = {k: tri_count(o) for k, o in objs.items()}
            st["levels"][f"DMG{lv}"] = {
                "objects": len(objs),
                "tris_total": sum(per.values()),
                "tris_without_wheels": sum(v for k, v in per.items() if not k.startswith(("wheel", "wheelset_", "bogie_"))),
                "per_object": per,
            }
        for lv, col in b["cols"].items():
            glb = exp / "glb" / vid / (f"{uid}.glb" if lv == 0 else f"{uid}_dmg{lv}.glb")
            fbx = exp / "fbx" / vid / f"{uid}.fbx" if lv == 0 else None
            export_level(uid, lv, col, glb, fbx)
        prev = exp / "previews" / (uid if uid == vid else f"{vid}/{uid}")
        res = previews.render_all(uid, b["spec"], b["cols"], b["objsets"], b["pal"], pv_by_unit[uid],
                                  b["L"], b["W"], prev,
                                  level_names=LEVEL_NAMES if levels == 4 else LEVEL_NAMES_3)
        ref = None
        try:
            from measure_palette import ref_image
            ref = ref_image(b["spec"])
        except FileNotFoundError:
            pass
        if ref is not None:
            st["top_view"] = qa.compare(res["top_sprite"], ref)
            previews.compare_sheet(uid, ref, res, exp / "previews" / "compare" / f"{uid}_compare.png")
        else:
            st["top_view"] = old.get("units", {}).get(uid, {}).get("top_view")
        stats["units"][uid] = st

    bpy.context.scene.camera = None
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    bpy.ops.wm.save_as_mainfile(filepath=str(vdir / f"{vid}.blend"), compress=True)
    stats["build_seconds"] = round(time.time() - t0, 1)
    (vdir / "stats.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False) + "\n")
    model_doc.write(vid, spec, cat, stats, vdir)
    for uid, st in stats["units"].items():
        print(json.dumps({"unit": uid, "top_view": st.get("top_view"),
                          "tris": {k: v["tris_without_wheels"] for k, v in st["levels"].items()}}))
    return stats


if __name__ == "__main__":
    for vid in sys.argv[1:]:
        build(vid)
