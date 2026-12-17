"""Kleine Geometrie-Helfer (bmesh) für kantige Low-Poly-Teile."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector


def new_object(name, bm, collection, materials, origin=(0, 0, 0)):
    """bmesh -> Objekt. Vertices werden um origin verschoben (Ursprung = origin)."""
    ox, oy, oz = origin
    if any(origin):
        bmesh.ops.translate(bm, verts=bm.verts, vec=(-ox, -oy, -oz))
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in materials:
        me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = False
    ob = bpy.data.objects.new(name, me)
    ob.location = origin
    collection.objects.link(ob)
    return ob


def add_box(bm, x0, x1, y0, y1, z0, z1, mat_index=0, taper_top=0.0):
    """Quader in Weltkoordinaten (X: x0..x1, Y: y0..y1). taper_top verkleinert die Oberseite."""
    t = taper_top
    pts = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
           (x0 + t, y0 + t, z1), (x1 - t, y0 + t, z1), (x1 - t, y1 - t, z1), (x0 + t, y1 - t, z1)]
    v = [bm.verts.new(p) for p in pts]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    out = []
    for f in faces:
        face = bm.faces.new([v[i] for i in f])
        face.material_index = mat_index
        out.append(face)
    return out


def wheel_bmesh(radius, width, sides=8, tyre_index=0, rim_index=1, rim_radius=None):
    """Rad mit Drehachse X, Mitte im Ursprung. Lauffläche + Flankenring = Reifen, innere Kappe = Felge."""
    bm = bmesh.new()
    hw = width / 2.0

    def ring(x, r):
        out = []
        for i in range(sides):
            a = 2 * math.pi * (i + 0.5) / sides
            out.append(bm.verts.new((x, math.cos(a) * r, math.sin(a) * r)))
        return out

    outer = [ring(-hw, radius), ring(hw, radius)]
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((outer[0][i], outer[0][j], outer[1][j], outer[1][i])).material_index = tyre_index
    for k, xs in enumerate((-hw, hw)):
        o = outer[k]
        if rim_radius:
            inner = ring(xs * 0.92, rim_radius)
            for i in range(sides):
                j = (i + 1) % sides
                q = (o[i], o[j], inner[j], inner[i])
                bm.faces.new(q if k else tuple(reversed(q))).material_index = tyre_index
            cap = inner
        else:
            cap = o
        bm.faces.new(cap if k else list(reversed(cap))).material_index = rim_index
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def cylinder_bmesh(bm, p0, p1, radius, sides=6, mat_index=0):
    """Zylinder zwischen p0 und p1 (z. B. Achse, Puffer)."""
    p0, p1 = Vector(p0), Vector(p1)
    axis = (p1 - p0)
    rot = axis.to_track_quat("Z", "Y").to_matrix()
    rings = []
    for p in (p0, p1):
        ring = []
        for i in range(sides):
            a = 2 * math.pi * (i + 0.5) / sides
            ring.append(bm.verts.new(p + rot @ Vector((math.cos(a) * radius, math.sin(a) * radius, 0))))
        rings.append(ring)
    faces = []
    for i in range(sides):
        j = (i + 1) % sides
        faces.append(bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i])))
    faces.append(bm.faces.new(list(reversed(rings[0]))))
    faces.append(bm.faces.new(rings[1]))
    for f in faces:
        f.material_index = mat_index
    return faces


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)
