"""Schienenfahrzeuge: Wagenkasten (Loft mit Dachprofil und Fensterband), Türen,
Dachaufbauten, Kupplungen, Drehgestelle mit einzeln exportierbaren Radsätzen.

Ursprung: Wagenmitte auf Schienenoberkante (z = 0). Front −Y.
"""
import math

import bmesh

from .assemble import bm_to_object, box_bmesh, expand_mirror
from .body import ROLE_LAYER, build_body_bmesh
from .frame import Frame
from .meshutil import add_box, cylinder_bmesh, new_object, wheel_bmesh


def _role_faces(bm, faces, role):
    layer = bm.faces.layers.string.get(ROLE_LAYER) or bm.faces.layers.string.new(ROLE_LAYER)
    for f in faces:
        f[layer] = role.encode()


def door_bmesh(fr, door, side_sign, w_half_m):
    """Schiebetür als flacher Kasten außen am Wagenkasten, oben mit Fenster."""
    bm = bmesh.new()
    bm.faces.layers.string.new(ROLE_LAYER)  # Layer vor den Flächen anlegen
    x0, x1 = door["x"]
    z0, z1 = door["z"]
    zg = door.get("glass_from", z0 + (z1 - z0) * 0.5)
    t = door.get("thickness", 0.04)
    Y0, Y1 = sorted((fr.Y(x0), fr.Y(x1)))
    X0, X1 = (w_half_m - 0.01, w_half_m + t) if side_sign > 0 else (-w_half_m - t, -w_half_m + 0.01)
    lower = add_box(bm, X0, X1, Y0, Y1, z0, zg)
    upper = add_box(bm, X0, X1, Y0, Y1, zg, z1)
    _role_faces(bm, lower, door.get("mat", "paint_light"))
    _role_faces(bm, upper, "door_frame")
    # Außenfläche des oberen Kastens = Glas
    outer = max(upper, key=lambda f: side_sign * f.calc_center_median().x)
    _role_faces(bm, [outer], "glass")
    origin = ((X0 + X1) / 2, (Y0 + Y1) / 2, z0)
    return bm, origin


def wheelset_bmesh(gauge, radius, axle_r=0.07, width=0.14, sides=8):
    """Radsatz: Achse + zwei Räder (Drehachse X), Ursprung Achsmitte."""
    bm = bmesh.new()
    layer = bm.faces.layers.string.new(ROLE_LAYER)
    for sx in (-1, 1):
        wb = wheel_bmesh(radius, width, sides, 0, 1, rim_radius=radius * 0.7)
        bmesh.ops.translate(wb, verts=wb.verts, vec=(sx * gauge / 2, 0, 0))
        tmp = bmesh.new()
        me_faces = []
        # Kopieren in Ziel-bmesh
        vmap = {}
        for v in wb.verts:
            vmap[v] = bm.verts.new(v.co)
        for f in wb.faces:
            nf = bm.faces.new([vmap[v] for v in f.verts])
            nf[layer] = (b"wheel_steel" if f.material_index == 0 else b"rim")
            me_faces.append(nf)
        wb.free()
        tmp.free()
    faces = cylinder_bmesh(bm, (-gauge / 2, 0, 0), (gauge / 2, 0, 0), axle_r, 6)
    for f in faces:
        f[layer] = b"underbody"
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bogie_objects(vid, key, bspec, Y, collection, palette):
    """Drehgestell (Rahmen) + Radsätze. Gibt dict key->Objekt (Radsätze mit parent_key)."""
    out = {}
    bm = bmesh.new()
    layer = bm.faces.layers.string.new(ROLE_LAYER)
    g = bspec["gauge"]
    wb = bspec["wheelbase"]
    r = bspec["wheel_radius"]
    fl = bspec["frame_length"]
    fz0, fz1 = bspec["frame_z"]
    sf = bspec.get("sideframe_width", 0.16)
    # Seitenrahmen außen an den Rädern
    for sx in (-1, 1):
        xc = sx * (g / 2 + 0.12)
        f = add_box(bm, xc - sf / 2, xc + sf / 2, -fl / 2, fl / 2, r * 0.55, fz1 - 0.05)
        for ff in f:
            ff[layer] = b"bogie"
        # Achslagerkästen
        for ay in (-wb / 2, wb / 2):
            f = add_box(bm, xc - sf / 2 - 0.03, xc + sf / 2 + 0.03, ay - 0.14, ay + 0.14, r - 0.14, r + 0.14)
            for ff in f:
                ff[layer] = b"bogie_dark"
    # Querträger (Wiege)
    bw = bspec.get("bolster_width", 0.5)
    f = add_box(bm, -g / 2 - 0.12, g / 2 + 0.12, -bw / 2, bw / 2, fz0, fz1)
    for ff in f:
        ff[layer] = b"bogie_dark"
    ob = bm_to_object(f"{vid}__bogie_{key}", bm, collection, palette)
    ob.location.y = Y
    ob["pivot"] = True
    out[f"bogie_{key}"] = ob
    for i, ay in enumerate((-wb / 2, wb / 2)):
        wbm = wheelset_bmesh(g, r, width=bspec.get("wheel_width", 0.14), sides=bspec.get("wheel_sides", 8))
        name = f"wheelset_{key}{i + 1}"
        w = bm_to_object(f"{vid}__{name}", wbm, collection, palette)
        w.location = (0, Y + ay, r)
        w["parent_key"] = f"bogie_{key}"
        out[name] = w
    return out


def build_rail_car(spec, outline, L, W, collection, palette):
    vid = spec["id"]
    fr = Frame(L, W)
    objs = {}
    bm = build_body_bmesh(spec, outline, L, W)
    objs["body"] = bm_to_object(f"{vid}__body", bm, collection, palette)
    w_half = W / 2 * fr.s

    for part in expand_mirror(spec.get("parts", []), W):
        pbm, origin = box_bmesh(fr, part)
        objs["part_" + part["name"]] = bm_to_object(f"{vid}__part_{part['name']}", pbm, collection, palette, origin)

    for i, door in enumerate(spec.get("doors", [])):
        for side, sign in (("L", 1), ("R", -1)):
            dbm, origin = door_bmesh(fr, door, sign, w_half)
            name = f"door_{side}{i + 1}"
            ob = bm_to_object(f"{vid}__{name}", dbm, collection, palette, origin)
            objs[name] = ob

    for light in expand_mirror(spec.get("lights", []), W):
        part = dict(light)
        part.setdefault("mat", "light_" + light["kind"])
        lbm, origin = box_bmesh(fr, part)
        origin = (origin[0], origin[1], (light["z"][0] + light["z"][1]) / 2)
        ob = bm_to_object(f"{vid}__light_{light['name']}", lbm, collection, palette, origin)
        ob["light_kind"] = light["kind"]
        objs["light_" + light["name"]] = ob

    for c in spec.get("couplers", []):
        cbm = bmesh.new()
        layer = cbm.faces.layers.string.new(ROLE_LAYER)
        x0, x1 = c["x"]
        Y0, Y1 = sorted((fr.Y(x0), fr.Y(x1)))
        z = c["z"]
        faces = cylinder_bmesh(cbm, (0, Y0, z), (0, Y1, z), 0.06, 6)
        head = Y0 if c["end"] == "F" else Y1
        faces += add_box(cbm, -0.14, 0.14, head - 0.08, head + 0.08, z - 0.12, z + 0.12)
        for f in faces:
            f[layer] = b"coupler"
        ob = bm_to_object(f"{vid}__coupler_{c['end']}", cbm, collection, palette, (0, head, z))
        ob["coupler"] = c["end"]
        objs[f"coupler_{c['end']}"] = ob

    bs = spec["bogies"]
    for key, x in (("F", bs["front_x"]), ("R", bs["rear_x"])):
        objs.update(bogie_objects(vid, key, bs, fr.Y(x), collection, palette))
    return objs
