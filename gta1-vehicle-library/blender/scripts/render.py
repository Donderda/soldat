"""Workbench-Renderings: Draufsicht im Sprite-Maßstab (QS) und Vorschauansichten."""
import math

import bpy
from mathutils import Vector

VIEWS = {
    # Richtung, aus der die Kamera schaut (Fahrzeug: Front −Y, links +X)
    "front": Vector((0, -1, 0.0)),
    "side": Vector((1, 0, 0.0)),
    "rear": Vector((0, 1, 0.0)),
    "top": Vector((0, 0, 1)),
    "iso": Vector((1, -1.15, 0.9)),
}


def _bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def _camera(name="CAM"):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        bpy.context.scene.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    bpy.context.scene.camera = cam
    return cam


def _setup(light, res_x, res_y, outline=False):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = light
    sh.color_type = "MATERIAL"
    sh.show_object_outline = outline
    sh.show_cavity = False
    sh.show_shadows = False
    sh.show_specular_highlight = False
    if light == "STUDIO":
        names = [x.name for x in bpy.context.preferences.studio_lights if x.type == "STUDIO"]
        sh.studio_light = "outdoor.sl" if "outdoor.sl" in names else sh.studio_light
    sc.display.render_aa = "OFF" if light == "FLAT" else "8"
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = res_x, res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"


def only_visible(objs):
    keep = set(o.name for o in objs)
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            o.hide_render = o.name not in keep


def render_top_sprite(objs, L, W, path, s=0.075, scale=1):
    """Draufsicht genau im Sprite-Raster: L×W px, Front rechts, Flat-Licht, kein AA."""
    only_visible(objs)
    _setup("FLAT", int(L * scale), int(W * scale))
    cam = _camera()
    cam.data.ortho_scale = max(L, W) * s
    cam.location = (0, 0, 50)
    cam.rotation_euler = (0, 0, -math.pi / 2)
    cam.data.clip_end = 200
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def render_view(objs, view, path, size=384, margin=1.08):
    only_visible(objs)
    _setup("STUDIO", size, size, outline=False)
    sh = bpy.context.scene.display.shading
    sh.show_cavity = False
    lo, hi = _bounds(objs)
    center = (lo + hi) / 2
    d = VIEWS[view].normalized()
    cam = _camera()
    cam.location = center + d * 40
    up = Vector((0, 0, 1)) if view != "top" else Vector((1, 0, 0))
    rot = (-d).to_track_quat("-Z", "Y")
    if view == "top":
        cam.rotation_euler = (0, 0, -math.pi / 2)
    else:
        cam.rotation_euler = rot.to_euler()
    # Ortho-Größe aus projizierten Ecken
    bpy.context.view_layer.update()
    mw = cam.matrix_world.inverted()
    corners = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    pc = [mw @ c for c in corners]
    ext = max(max(p.x for p in pc) - min(p.x for p in pc), max(p.y for p in pc) - min(p.y for p in pc))
    cam.data.ortho_scale = ext * margin
    cam.data.clip_end = 200
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
