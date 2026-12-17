"""Gemeinsame Materialbibliothek (nur Base Color + optional Emission, Roughness 1).

Farben werden als sRGB-Hex angegeben und linearisiert gespeichert, damit
Workbench (Ansicht "Standard") und glTF dieselbe Farbe zeigen.
"""
import colorsys

import bpy

# Standardpalette; Fahrzeug-Specs überschreiben einzelne Einträge ("palette").
DEFAULTS = {
    "paint": "#3a5a9a",
    "paint_dark": "#1c2440",
    "paint_scratched": "#6a6e74",
    "stripe": "#dcdfd0",
    "trim": "#2a2a2e",
    "chrome": "#9aa0a6",
    "underbody": "#141416",
    "glass": "#1a2030",
    "glass_light": "#8e9aa8",
    "glass_cracked": "#5e6672",
    "glass_hole": "#060608",
    "tyre": "#18181a",
    "wheel_steel": "#5a5c60",
    "bogie": "#26282c",
    "bogie_dark": "#18191c",
    "coupler": "#3a3c40",
    "door_frame": "#2c3036",
    "roof": "#6a7a90",
    "roof_dark": "#3a4250",
    "rim": "#7c8088",
    "rim_bare": "#4a4644",
    "soot": "#1e1b19",
    "burnt": "#3a2c24",
    "rust": "#5a3422",
    # Leuchten: Grundfarbe = ausgeschaltet; Emission nur in den *_on-Materialien.
    "light_head": "#d8d6c4",
    "light_tail": "#7a1414",
    "light_brake": "#a01818",
    "light_indicator": "#c0701c",
    "light_reverse": "#c8c8c8",
    "light_marker": "#b06418",
    "light_beacon_blue": "#1c3cb4",
    "light_beacon_red": "#b41c1c",
    "light_beacon_amber": "#c88c14",
    "light_broken": "#2a2a2c",
    "light_off": "#202022",
}

# Emissionsfarbe und -stärke im eingeschalteten Zustand.
EMISSION_ON = {
    "light_head": ("#fff6d8", 4.0),
    "light_tail": ("#ff2010", 2.0),
    "light_brake": ("#ff1a10", 5.0),
    "light_indicator": ("#ff8a10", 4.0),
    "light_reverse": ("#ffffff", 3.0),
    "light_marker": ("#ff8a10", 2.0),
    "light_beacon_blue": ("#2040ff", 6.0),
    "light_beacon_red": ("#ff2020", 6.0),
    "light_beacon_amber": ("#ffb020", 6.0),
}

# Welche Leuchten in welcher Lichtvariante leuchten.
LIGHT_VARIANTS = {
    "lights_on": ["light_head", "light_tail", "light_marker"],
    "all_lights_on": ["light_head", "light_tail", "light_marker", "light_brake",
                      "light_indicator", "light_reverse"],
    "beacons_on": ["light_beacon_blue", "light_beacon_red", "light_beacon_amber"],
}

# Lackabhängige Materialien: werden mit den Original-Umfärbungen (HLS) variiert.
REMAPPABLE = ("paint", "paint_dark", "paint_light", "paint_scratched", "paint2", "paint2_dark", "paint2_light",
              "roof", "roof_dark", "roof_light")


def hex_to_srgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def srgb_to_hex(c):
    return "#" + "".join(f"{max(0, min(255, round(v * 255))):02x}" for v in c)


def to_linear(c):
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def hls_shift(hexcol, dh, dl, ds):
    """Original-Umfärbung: Farbton in Grad, Helligkeit/Sättigung in Prozentpunkten.

    Annahme (dokumentiert in docs/MODELING_GUIDELINES.md): remap24 = (h, l, s) mit
    h in Grad und l, s in Prozent (±100).
    """
    r, g, b = hex_to_srgb(hexcol)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    h = (h + dh / 360.0) % 1.0
    l = min(1.0, max(0.0, l + dl / 100.0))
    s = min(1.0, max(0.0, s + ds / 100.0))
    return srgb_to_hex(colorsys.hls_to_rgb(h, l, s))


def make_material(name, hexcol, emission=None):
    """Erzeugt (oder ersetzt) ein Material M_<name>."""
    mname = name if name.startswith("M_") else f"M_{name}"
    mat = bpy.data.materials.get(mname) or bpy.data.materials.new(mname)
    lin = to_linear(hex_to_srgb(hexcol))
    mat.diffuse_color = (*lin, 1.0)
    mat.roughness = 1.0
    mat.metallic = 0.0
    mat.specular_intensity = 0.0
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*lin, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    if emission:
        ecol, strength = emission
        bsdf.inputs["Emission Color"].default_value = (*to_linear(hex_to_srgb(ecol)), 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mat["hex"] = hexcol
    return mat


class Palette:
    """Liefert Materialien nach Namen; legt sie bei Bedarf aus Defaults + Spec an."""

    def __init__(self, vid, overrides=None):
        self.vid = vid
        self.colors = dict(DEFAULTS)
        self.colors.update(overrides or {})
        self.cache = {}

    def hex(self, name):
        if name in self.colors:
            return self.colors[name]
        if name.endswith("_dark") and name[:-5] in self.colors:
            return hls_shift(self.colors[name[:-5]], 0, -15, 0)
        raise KeyError(f"Farbe '{name}' fehlt in Palette von {self.vid}")

    def mat(self, name):
        if name not in self.cache:
            # Fahrzeugspezifische Farben bekommen das Präfix der Fahrzeug-ID.
            specific = name in self.colors and self.colors[name] != DEFAULTS.get(name)
            mname = f"M_{self.vid}_{name}" if specific else f"M_{name}"
            m = make_material(mname, self.hex(name))
            m["role"] = name
            self.cache[name] = m
        return self.cache[name]

    def emissive(self, role):
        key = role + "_on"
        if key not in self.cache:
            ecol, strength = EMISSION_ON[role]
            m = make_material(f"M_{role}_on", self.hex(role), (ecol, strength))
            m["role"] = key
            self.cache[key] = m
        return self.cache[key]

    def variant_material(self, role, vname, hexcol):
        key = f"{role}__{vname}"
        if key not in self.cache:
            short = vname.replace("paint_", "").replace("livery_", "")
            m = make_material(f"M_{self.vid}_{role}__{short}", hexcol)
            m["role"] = role
            self.cache[key] = m
        return self.cache[key]
