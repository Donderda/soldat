"""Farb- und Lichtvarianten als glTF KHR_materials_variants.

* Lackvarianten: die 12 Original-Umfärbungen (remap24, HLS) je Stadt, ohne
  Duplikate und ohne Nullverschiebung, angewandt auf alle lackabhängigen Rollen.
* Lichtvarianten: lights_on / all_lights_on / beacons_on schalten die
  Emissionsmaterialien der jeweiligen Leuchten ein.
Die Default-Materialien (ohne Variante) sind: Originallack, Lichter aus.
"""
import bpy

from .library import EMISSION_ON, LIGHT_VARIANTS, REMAPPABLE, hls_shift


def paint_variants(remaps, liveries, palette, roles, home_city=None):
    """[(name, {rolle: hex})] – Original zuerst.

    * Stadtlackierung (livery_<stadt>): am Sprite der anderen Stadt gemessene Grundfarben.
    * paint_<stadt>_rNN: Original-Umfärbung NN der Stadt, angewandt auf die Grundfarben
      genau dieser Stadt (Heimatstadt = Palette, sonst deren Stadtlackierung).
    Doppelte Farbsätze werden verworfen.
    """
    roles = [r for r in roles if r in REMAPPABLE]
    liveries = liveries or {}
    out = [("paint_original", {})]
    seen = set()

    def base(city):
        cols = {r: palette.hex(r) for r in roles}
        if city != home_city and city in liveries:
            cols.update({r: c for r, c in liveries[city].items() if r in roles})
        return cols

    def add(name, cols):
        key = tuple(sorted(cols.items()))
        if cols and key not in seen:
            seen.add(key)
            out.append((name, cols))

    seen.add(tuple(sorted(base(home_city).items())))
    for city, cols in liveries.items():
        add(f"livery_{city}", base(city))
    for city, lst in remaps:
        b = base(city)
        for i, hls in enumerate(lst):
            if not any(hls):
                continue
            add(f"paint_{city}_r{i:02d}", {r: hls_shift(c, *hls) for r, c in b.items()})
    return out


def register_variants(names):
    sc = bpy.context.scene
    coll = sc.gltf2_KHR_materials_variants_variants
    coll.clear()
    for i, n in enumerate(names):
        v = coll.add()
        v.variant_idx = i  # vor dem Namen setzen (Namens-Callback prüft Eindeutigkeit per Index)
        v.name = n
    return {n: i for i, n in enumerate(names)}


def _map(mesh, slot, mat, vidx):
    e = mesh.gltf2_variant_mesh_data.add()
    e.material_slot_index = slot
    e.material = mat
    v = e.variants.add()
    v.variant.variant_idx = vidx


def apply_variants(objects, palette, pvars, index):
    """Trägt für alle Objekte die Variantenzuordnungen ein."""
    for ob in objects:
        if ob.type != "MESH":
            continue
        me = ob.data
        me.gltf2_variant_mesh_data.clear()
        me.gltf2_variant_default_materials.clear()
        for slot, mat in enumerate(me.materials):
            if mat is None:
                continue
            d = me.gltf2_variant_default_materials.add()
            d.material_slot_index = slot
            d.default_material = mat
            role = mat.get("role", "")
            if role in REMAPPABLE and "paint_original" in index:
                # Original explizit zuordnen, damit die Variante im GLB auswählbar bleibt
                _map(me, slot, mat, index["paint_original"])
            for name, cols in pvars:
                if role in cols:
                    _map(me, slot, palette.variant_material(role, name, cols[role]), index[name])
            if role in EMISSION_ON:
                for vname, roles in LIGHT_VARIANTS.items():
                    if role in roles and vname in index:
                        _map(me, slot, palette.emissive(role), index[vname])


def used_light_variants(objects):
    roles = {m.get("role", "") for o in objects if o.type == "MESH" for m in o.data.materials if m}
    return [v for v, rs in LIGHT_VARIANTS.items() if roles & set(rs)]
