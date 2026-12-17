"""Deterministische Schadensstufen (DMG1..DMG3) aus der intakten Stufe.

Jede Stufe ist eine eigene Collection mit Kopien der DMG0-Objekte. Geometrie
wird über Zonen (Ecken FL/FR/RL/RR, Windschutzscheibe, Dach) verformt, Flächen
wechseln über ihre Materialrolle das Material (Lack -> verkratzt/Ruß/ausgebrannt,
Glas -> gesprungen/fehlt, Leuchte -> zerbrochen/aus). Gleicher Seed = gleiches Ergebnis.
"""
import math
import random

from mathutils import Euler, Vector

from ..materials.library import REMAPPABLE

PAINT_ROLES = set(REMAPPABLE) | {"stripe"}
GLASS_ROLES = {"glass", "glass_light"}


def role_of(mat):
    return mat.get("role", mat.name[2:]) if mat else ""


def set_face_role(ob, poly, role, palette):
    mats = ob.data.materials
    target = palette.mat(role)
    idx = next((i for i, m in enumerate(mats) if m == target), None)
    if idx is None:
        mats.append(target)
        idx = len(mats) - 1
    poly.material_index = idx


def copy_objects(objs0, collection, level):
    out = {}
    for key, ob in objs0.items():
        c = ob.copy()
        if ob.data:
            c.data = ob.data.copy()
        c.name = f"{ob.name}__DMG{level}"
        c.parent = None
        collection.objects.link(c)
        out[key] = c
    return out


class Damager:
    def __init__(self, spec, frame, palette, level):
        self.spec = spec
        self.fr = frame
        self.pal = palette
        self.level = level
        self.rng = random.Random(spec.get("seed", 1) * 10 + level)
        L, W = frame.L, frame.W
        hw = W / 2 * frame.s
        self.corners = {
            "FL": Vector((hw, frame.Y(L), 0)), "FR": Vector((-hw, frame.Y(L), 0)),
            "RL": Vector((hw, frame.Y(0), 0)), "RR": Vector((-hw, frame.Y(0), 0)),
        }
        z = spec.get("zones", {})
        self.ws = z.get("windscreen")
        self.cabin = z.get("cabin")

    # --- Geometrie -------------------------------------------------------
    def dent(self, ob, zone, depth, radius):
        c = self.corners[zone]
        for v in ob.data.vertices:
            p = ob.matrix_world @ v.co
            d = math.hypot(p.x - c.x, p.y - c.y)
            if d >= radius:
                continue
            f = (1 - d / radius) ** 2 * depth
            inward = Vector((-p.x, -p.y * 0.4, 0))
            if inward.length:
                inward.normalize()
            v.co += inward * f + Vector((0, 0, -0.35 * f if p.z > 0.3 else 0))

    def crush(self, ob, end, amount, span):
        """Front (F) bzw. Heck (R) in Längsrichtung stauchen."""
        yF, yR = self.fr.Y(self.fr.L), self.fr.Y(0)
        for v in ob.data.vertices:
            if end == "F" and v.co.y < yF + span:
                t = 1 - (v.co.y - yF) / span
                v.co.y += amount * t
                v.co.z -= 0.15 * amount * t if v.co.z > 0.5 else 0
            if end == "R" and v.co.y > yR - span:
                t = 1 - (yR - v.co.y) / span
                v.co.y -= amount * t

    def lower_roof(self, ob, factor):
        if not self.cabin:
            return
        y0, y1 = sorted((self.fr.Y(self.cabin[0]), self.fr.Y(self.cabin[1])))
        zmax = max(v.co.z for v in ob.data.vertices)
        zs = self.spec.get("zones", {}).get("roof_base", zmax * 0.7)
        for v in ob.data.vertices:
            if y0 - 0.3 <= v.co.y <= y1 + 0.3 and v.co.z > zs:
                v.co.z -= (v.co.z - zs) * factor

    def jitter(self, ob, amount):
        for v in ob.data.vertices:
            v.co += Vector((self.rng.uniform(-1, 1), self.rng.uniform(-1, 1), self.rng.uniform(-1, 1))) * amount

    # --- Material --------------------------------------------------------
    def faces_near(self, ob, zone, radius):
        c = self.corners[zone]
        for p in ob.data.polygons:
            w = ob.matrix_world @ p.center
            if math.hypot(w.x - c.x, w.y - c.y) < radius:
                yield p

    def in_x(self, ob, p, rng):
        x = self.fr.x_of((ob.matrix_world @ p.center).y)
        return rng and rng[0] <= x <= rng[1]

    def swap(self, ob, polys, roles_from, role_to, prob=1.0):
        mats = ob.data.materials
        for p in list(polys):
            if role_of(mats[p.material_index]) in roles_from and self.rng.random() < prob:
                set_face_role(ob, p, role_to, self.pal)


def side_of(key):
    return "L" if key.endswith("_L") or key.endswith("L") and key.startswith("wheel") else "R"


def damage_road(objs, spec, frame, palette, level):
    """Verändert die Objektkopien (dict key->Objekt) für eine Schadensstufe in-place.

    Gibt die Schlüssel entfernter Teile zurück (die Objekte werden gelöscht).
    """
    import bpy

    dm = Damager(spec, frame, palette, level)
    body = objs["body"]
    removed = []
    rng = dm.rng
    front = [k for k in ("FL", "FR")]
    side = rng.choice(["L", "R"])
    other = "R" if side == "L" else "L"

    def parts(prefix):
        return {k: o for k, o in objs.items() if k.startswith(prefix)}

    def remove(key):
        ob = objs.pop(key)
        bpy.data.objects.remove(ob, do_unlink=True)
        removed.append(key)

    def light_keys(kind, sd=None):
        return [k for k, o in objs.items() if k.startswith("light_") and o.get("light_kind") == kind
                and (sd is None or k.endswith("_" + sd))]

    if level == 1:
        zone = "F" + side
        dm.dent(body, zone, 0.07, 0.75)
        dm.swap(body, dm.faces_near(body, zone, 0.9), PAINT_ROLES, "paint_scratched", 0.7)
        for k in light_keys("head", side):
            for p in objs[k].data.polygons:
                set_face_role(objs[k], p, "light_broken", palette)
        b = objs.get("part_bumper_F")
        if b:
            b.rotation_euler = Euler((0, 0, math.radians(4 if side == "L" else -4)))
            b.location.y += 0.03

    elif level == 2:
        dm.crush(body, "F", 0.22, 1.2)
        for z in front + ["R" + other]:
            dm.dent(body, z, 0.13, 0.85)
        for z in front:
            dm.swap(body, dm.faces_near(body, z, 1.2), PAINT_ROLES, "soot", 0.45)
        dm.swap(body, dm.faces_near(body, "R" + other, 0.9), PAINT_ROLES, "paint_scratched", 0.7)
        ws = [p for p in body.data.polygons if dm.in_x(body, p, dm.ws)]
        dm.swap(body, ws, GLASS_ROLES, "glass_cracked")
        cab = [p for p in body.data.polygons if dm.in_x(body, p, dm.cabin)]
        dm.swap(body, cab, GLASS_ROLES, "glass_hole", 0.5)
        for k in light_keys("head") + light_keys("indicator", None):
            if k in objs and (objs[k].location.y < 0):
                for p in objs[k].data.polygons:
                    set_face_role(objs[k], p, "light_broken", palette)
        b = objs.get("part_bumper_F")
        if b:
            b.rotation_euler = Euler((math.radians(-16), 0, math.radians(9 if side == "L" else -9)))
            b.location += Vector((0, 0.2, -0.08))
        b = objs.get("part_bumper_R")
        if b:
            b.rotation_euler = Euler((0, 0, math.radians(5)))
        for k in [k for k in objs if k.startswith("part_mirror") and k.endswith(side)]:
            remove(k)
        w = objs.get("wheel_F" + side)
        if w:
            w.rotation_euler = Euler((0, math.radians(7 if side == "L" else -7), math.radians(10)))

    elif level == 3:
        dm.crush(body, "F", 0.35, 1.4)
        dm.crush(body, "R", 0.15, 0.8)
        for z in dm.corners:
            dm.dent(body, z, 0.15, 0.9)
        dm.lower_roof(body, 0.35)
        dm.jitter(body, 0.022)
        dm.swap(body, body.data.polygons, PAINT_ROLES, "burnt")
        dm.swap(body, body.data.polygons, {"burnt"}, "rust", 0.25)
        dm.swap(body, body.data.polygons, {"burnt"}, "soot", 0.2)
        dm.swap(body, body.data.polygons, GLASS_ROLES, "glass_hole")
        for k in list(objs):
            o = objs[k]
            if k.startswith("part_"):
                dm.swap(o, o.data.polygons, PAINT_ROLES | {"trim", "chrome"}, "burnt")
            if k.startswith("light_"):
                if o.get("light_kind") == "head" or k.startswith("light_ind"):
                    remove(k)
                else:
                    for p in o.data.polygons:
                        set_face_role(o, p, "light_off", palette)
        if "part_bumper_F" in objs:
            remove("part_bumper_F")
        for k in [k for k in objs if k.startswith("part_mirror")]:
            remove(k)
        b = objs.get("part_bumper_R")
        if b:
            b.rotation_euler = Euler((math.radians(6), math.radians(8), 0))
            b.location += Vector((0, 0.06, -0.05))
        drop = 0.06
        for k in [k for k in objs if k.startswith("wheel_")]:
            w = objs[k]
            dm.swap(w, w.data.polygons, {"tyre", "rim"}, "rim_bare")
            w.scale = (1.0, 0.8, 0.8)
            w.location.z *= 0.8
        w = objs.get("wheel_F" + side)
        if w:
            w.rotation_euler = Euler((0, math.radians(14 if side == "L" else -14), math.radians(-12)))
        for k, o in objs.items():
            if not k.startswith("wheel_"):
                o.location.z -= drop
    return removed


def dent_at(ob, X, Y, Z, depth, radius, direction):
    """Delle um einen Weltpunkt; direction = Verschiebungsrichtung (Vector)."""
    c = Vector((X, Y, Z))
    for v in ob.data.vertices:
        p = ob.matrix_world @ v.co
        d = (p - c).length
        if d < radius:
            v.co += direction * ((1 - d / radius) ** 2 * depth)


def damage_rail(objs, spec, frame, palette, level, levels=3):
    """Schienenfahrzeug: Stufe 1 = beschädigt, letzte Stufe = ausgebrannt."""
    import bpy

    dm = Damager(spec, frame, palette, level)
    rng = dm.rng
    body = objs["body"]
    removed = []
    hw = frame.W / 2 * frame.s
    burnt = level == levels - 1

    def remove(key):
        ob = objs.pop(key)
        bpy.data.objects.remove(ob, do_unlink=True)
        removed.append(key)

    glass = [p for p in body.data.polygons if role_of(body.data.materials[p.material_index]) in GLASS_ROLES]
    if not burnt:
        # Seitliche Dellen, Kratzer, einzelne Scheiben gesprungen/zerbrochen
        for _ in range(3):
            sx = rng.choice((-1, 1))
            Y = frame.Y(rng.uniform(0.15, 0.85) * frame.L)
            dent_at(body, sx * hw, Y, rng.uniform(1.3, 2.4), 0.10, 0.9, Vector((-sx, 0, 0)))
            near = [p for p in body.data.polygons if abs((body.matrix_world @ p.center).y - Y) < 0.8
                    and p.normal.x * sx > 0.5]
            dm.swap(body, near, PAINT_ROLES, "paint_scratched", 0.4)
            dm.swap(body, near, PAINT_ROLES, "soot", 0.15)
        dm.swap(body, glass, GLASS_ROLES, "glass_cracked", 0.35)
        dm.swap(body, glass, GLASS_ROLES, "glass_hole", 0.15)
        doors = sorted(k for k in objs if k.startswith("door_"))
        if doors:
            k = rng.choice(doors)
            d = objs[k]
            sign = 1 if "_L" in k else -1
            d.location.x -= sign * 0.06
            d.rotation_euler = Euler((0, 0, math.radians(3 * sign)))
            for p in d.data.polygons:
                if role_of(d.data.materials[p.material_index]) == "glass":
                    set_face_role(d, p, "glass_cracked", palette)
        heads = [k for k, o in objs.items() if o.get("light_kind") == "head"]
        if heads:
            o = objs[rng.choice(heads)]
            for p in o.data.polygons:
                set_face_role(o, p, "light_broken", palette)
    else:
        # Ausgebrannt: Lack weg, Scheiben weg, Dach durchgesackt, Türen fehlen teilweise
        zmax = max(v.co.z for v in body.data.vertices)
        Yc = frame.Y(frame.L * rng.uniform(0.4, 0.6))
        for v in body.data.vertices:
            if v.co.z > zmax - 0.5:
                t = max(0.0, 1 - abs(v.co.y - Yc) / (frame.L * frame.s * 0.5))
                v.co.z -= 0.22 * t
        dm.jitter(body, 0.02)
        dm.swap(body, body.data.polygons, PAINT_ROLES | {"trim"}, "burnt")
        dm.swap(body, body.data.polygons, {"burnt"}, "rust", 0.3)
        dm.swap(body, body.data.polygons, {"burnt"}, "soot", 0.3)
        dm.swap(body, body.data.polygons, GLASS_ROLES | {"glass_cracked"}, "glass_hole")
        doors = sorted(k for k in objs if k.startswith("door_"))
        for i, k in enumerate(doors):
            d = objs[k]
            dm.swap(d, d.data.polygons, PAINT_ROLES | {"door_frame"}, "burnt")
            dm.swap(d, d.data.polygons, GLASS_ROLES, "glass_hole")
            if i % 3 == 1:
                remove(k)
            elif i % 3 == 2:
                sign = 1 if "_L" in k else -1
                d.rotation_euler = Euler((math.radians(8 * sign), 0, 0))
                d.location.x += sign * 0.08
        for k in list(objs):
            o = objs[k]
            if k.startswith("part_") or k.startswith("bogie_") or k.startswith("coupler_"):
                dm.swap(o, o.data.polygons, PAINT_ROLES | {"trim", "chrome", "bogie",
                                                              "bogie_dark", "coupler", "door_frame"}, "rust", 0.6)
                dm.swap(o, o.data.polygons, PAINT_ROLES | {"trim", "chrome", "bogie",
                                                              "bogie_dark", "coupler", "door_frame"}, "burnt")
            if k.startswith("wheelset_"):
                dm.swap(o, o.data.polygons, {"wheel_steel", "rim"}, "rust")
            if k.startswith("light_"):
                if o.get("light_kind") == "head":
                    remove(k)
                else:
                    for p in o.data.polygons:
                        set_face_role(o, p, "light_off", palette)
    return removed
