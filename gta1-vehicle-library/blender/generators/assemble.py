"""Baut ein Straßenfahrzeug (DMG0) aus einem Spec: Karosserie, Teile, Leuchten, Räder."""
import bmesh

from .body import ROLE_LAYER, build_body_bmesh
from .frame import Frame
from .meshutil import add_box, new_object, wheel_bmesh


def bm_to_object(name, bm, collection, palette, origin=(0, 0, 0)):
    """bmesh mit Rollen-Layer -> Objekt mit Materialslots."""
    layer = bm.faces.layers.string.get(ROLE_LAYER)
    roles = []
    for f in bm.faces:
        r = f[layer].decode() if layer else "paint"
        if r not in roles:
            roles.append(r)
        f.material_index = roles.index(r)
    return new_object(name, bm, collection, [palette.mat(r) for r in roles], origin)


def box_bmesh(fr, part, role_default="trim"):
    """Teil-Quader aus Grundriss-Pixeln (x, y) und Höhe z (m)."""
    bm = bmesh.new()
    layer = bm.faces.layers.string.new(ROLE_LAYER)
    x0, x1 = part["x"]
    y0, y1 = part["y"]
    z0, z1 = part["z"]
    X0, X1 = sorted((fr.X(y0), fr.X(y1)))
    Y0, Y1 = sorted((fr.Y(x0), fr.Y(x1)))
    faces = add_box(bm, X0, X1, Y0, Y1, z0, z1, taper_top=part.get("taper", 0.0))
    role = part.get("mat", role_default)
    top_role = part.get("top_mat", role)
    for i, f in enumerate(faces):
        f[layer] = (top_role if i == 1 else role).encode()
    return bm, ((X0 + X1) / 2, (Y0 + Y1) / 2, z0)


def expand_mirror(items, W):
    """Einträge mit "mirror": true werden für die Gegenseite gespiegelt (Suffix _L/_R)."""
    out = []
    for it in items:
        if not it.get("mirror"):
            out.append(it)
            continue
        a = dict(it)
        b = dict(it)
        b["y"] = [W - it["y"][1], W - it["y"][0]]
        left_first = (it["y"][0] + it["y"][1]) / 2 < W / 2
        a["name"] = it["name"] + ("_L" if left_first else "_R")
        b["name"] = it["name"] + ("_R" if left_first else "_L")
        out += [a, b]
    return out


def build_road_vehicle(spec, outline, L, W, collection, palette):
    """Gibt dict name -> Objekt zurück (DMG0)."""
    vid = spec["id"]
    fr = Frame(L, W)
    objs = {}

    bm = build_body_bmesh(spec, outline, L, W)
    objs["body"] = bm_to_object(f"{vid}__body", bm, collection, palette)

    for part in expand_mirror(spec.get("parts", []), W):
        bm, origin = box_bmesh(fr, part)
        objs["part_" + part["name"]] = bm_to_object(f"{vid}__part_{part['name']}", bm, collection, palette, origin)

    for light in expand_mirror(spec.get("lights", []), W):
        part = dict(light)
        part.setdefault("mat", "light_" + light["kind"])
        bm, origin = box_bmesh(fr, part)
        # Ursprung in die Leuchtenmitte
        origin = (origin[0], origin[1], (light["z"][0] + light["z"][1]) / 2)
        ob = bm_to_object(f"{vid}__light_{light['name']}", bm, collection, palette, origin)
        ob["light_kind"] = light["kind"]
        objs["light_" + light["name"]] = ob

    wh = spec.get("wheels")
    if wh:
        for axle, xpx in zip(("F", "R"), (wh["front_x"], wh["rear_x"])):
            for side in ("L", "R"):
                ypx = wh["y_inset"] + wh["width"] / fr.s / 2
                if side == "R":
                    ypx = W - ypx
                bm = wheel_bmesh(wh["radius"], wh["width"], wh.get("sides", 8), 0, 1,
                                 rim_radius=wh["radius"] * wh.get("rim", 0.6))
                name = f"{vid}__wheel_{axle}{side}"
                ob = new_object(name, bm, collection, [palette.mat("tyre"), palette.mat("rim")])
                ob.location = (fr.X(ypx), fr.Y(xpx), wh["radius"])
                ob["steerable"] = axle == "F"
                objs[f"wheel_{axle}{side}"] = ob
    return objs
