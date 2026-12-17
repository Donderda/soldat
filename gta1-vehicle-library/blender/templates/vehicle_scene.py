"""Leere Szene mit einheitlichen Einstellungen für alle Fahrzeugdateien."""
import bpy  # noqa: I001  (bpy zuerst: stellt addon_utils bereit)
import addon_utils


def reset_scene(vid):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for mod in ("io_scene_gltf2", "io_scene_fbx"):
        addon_utils.enable(mod, default_set=True)
    prefs = bpy.context.preferences.addons["io_scene_gltf2"].preferences
    prefs.KHR_materials_variants_ui = True
    sc = bpy.context.scene
    sc.name = vid
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    root = bpy.data.collections.new(f"VEH_{vid}")
    sc.collection.children.link(root)
    return root


def level_collection(root, vid, level):
    col = bpy.data.collections.new(f"{vid}__DMG{level}")
    root.children.link(col)
    return col
