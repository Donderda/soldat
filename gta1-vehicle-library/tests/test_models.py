"""Prüft gebaute Modelle ohne Blender: Dateien, GLB-Struktur, Varianten, Budgets und Draufsicht-QS."""
import json
import re
import struct
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPECS = sorted(ROOT.glob("vehicles/*/*/spec.json"))
QA_IOU = 0.92
QA_DE = 15.0


def catalog():
    d = json.loads((ROOT / "data/vehicles.json").read_text())
    return {v["id"]: v for v in (d["vehicles"] if isinstance(d, dict) else d)}


def glb_json(path):
    b = path.read_bytes()
    assert b[:4] == b"glTF", path
    n, kind = struct.unpack("<II", b[12:20])
    assert kind == 0x4E4F534A
    return json.loads(b[20:20 + n])


def budget_max(text):
    nums = [int(x.replace(".", "")) for x in re.findall(r"\d[\d.]*", str(text))]
    return max(nums) if nums else None


def units(spec):
    return [f"{spec['id']}_{k}" for k in spec["cars"]] if "cars" in spec else [spec["id"]]


@pytest.fixture(scope="module")
def cat():
    return catalog()


@pytest.mark.parametrize("spec_path", SPECS, ids=lambda p: p.parent.name)
def test_files_present(spec_path, cat):
    spec = json.loads(spec_path.read_text())
    vid = spec["id"]
    d = spec_path.parent
    for f in (f"{vid}.blend", "stats.json", "README.md"):
        assert (d / f).exists(), f
    levels = int(cat[vid]["damage_levels"])
    for u in units(spec):
        for lv in range(levels):
            assert (ROOT / "exports/glb" / vid / (f"{u}.glb" if lv == 0 else f"{u}_dmg{lv}.glb")).exists()
        assert (ROOT / "exports/fbx" / vid / f"{u}.fbx").exists()
        prev = ROOT / "exports/previews" / vid / ("" if u == vid else u)
        for v in ("front", "side", "rear", "top", "iso"):
            assert (prev / f"dmg0_{v}.png").exists(), v
        assert (prev / "overview_damage.png").exists()
        assert (prev / "overview_colors.png").exists()


@pytest.mark.parametrize("spec_path", SPECS, ids=lambda p: p.parent.name)
def test_glb_structure(spec_path, cat):
    spec = json.loads(spec_path.read_text())
    vid = spec["id"]
    for u in units(spec):
        j = glb_json(ROOT / "exports/glb" / vid / f"{u}.glb")
        roots = [j["nodes"][i]["name"] for i in j["scenes"][0]["nodes"]]
        assert roots == [u]
        names = {n["name"] for n in j["nodes"]}
        assert f"{u}__body" in names
        assert "KHR_materials_variants" in j.get("extensionsUsed", [])
        variants = [v["name"] for v in j["extensions"]["KHR_materials_variants"]["variants"]]
        assert "paint_original" in variants
        if spec["category"] == "rail":
            for n in ("coupler_F", "coupler_R", "bogie_F", "bogie_R", "wheelset_F1", "wheelset_R2",
                      "COUPLER_F", "COUPLER_R", "door_L1", "door_R1"):
                assert f"{u}__{n}" in names, n
        else:
            for n in ("wheel_FL", "wheel_FR", "wheel_RL", "wheel_RR", "light_head_L", "light_head_R",
                      "light_tail_L", "light_brake_R", "light_ind_F_L", "light_ind_R_R"):
                assert f"{u}__{n}" in names, n
        # Front zeigt in glTF nach +Z: die vorderen Scheinwerfer/Kupplung liegen bei z > 0
        front = [n for n in j["nodes"] if n["name"] in (f"{u}__light_head_L", f"{u}__coupler_F")]
        assert front and all(n.get("translation", [0, 0, 0])[2] > 0 for n in front)


@pytest.mark.parametrize("spec_path", SPECS, ids=lambda p: p.parent.name)
def test_budget_and_top_view(spec_path, cat):
    spec = json.loads(spec_path.read_text())
    stats = json.loads((spec_path.parent / "stats.json").read_text())
    vid = spec["id"]
    budget = cat[vid]["tri_budget"]
    for u, st in stats["units"].items():
        tris = st["levels"]["DMG0"]["tris_without_wheels"]
        if "cars" in spec:
            # "1.000–2.500 (Triebwagen) / 500–1.500 (Wagen)"
            parts = str(budget).split("/")
            b = budget_max(parts[0] if u.endswith("lead") else parts[-1])
        else:
            b = budget_max(budget)
        assert tris <= b or spec.get("budget_note"), f"{u}: {tris} > {b}"
        tv = st.get("top_view")
        assert tv, f"{u}: keine Draufsicht-QS"
        assert tv["iou"] >= QA_IOU, tv
        assert tv["delta_e_mean"] <= QA_DE, tv


@pytest.mark.parametrize("spec_path", SPECS, ids=lambda p: p.parent.name)
def test_damage_levels_differ(spec_path):
    stats = json.loads((spec_path.parent / "stats.json").read_text())
    for u, st in stats["units"].items():
        lv = st["levels"]
        last = lv[f"DMG{len(lv) - 1}"]
        assert last["objects"] < lv["DMG0"]["objects"], "Wrack/ausgebrannt sollte Teile verlieren"
