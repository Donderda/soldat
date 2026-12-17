"""Erzeugt die technische Modelldokumentation vehicles/<kat>/<id>/README.md aus Spec, Katalog und Statistik."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QA_IOU = 0.92
QA_DE = 15.0


def _budget(s):
    s = str(s).replace(".", "")
    nums = [int(x) for x in __import__("re").findall(r"\d+", s)]
    return (nums[0], nums[1]) if len(nums) >= 2 else None


def write(vid, spec, cat, stats, vdir):
    units = stats["units"]
    lines = [f"# {cat['name']} (`{vid}`)", ""]
    rv = cat.get("real_vehicle", {})
    lines += [
        f"* **Kategorie:** {cat.get('category')} · **Städte (GTA 1):** "
        + ", ".join(f"{k.replace('_', ' ').title()} {v}" for k, v in cat.get("cities", {}).items() if v),
        f"* **Reales Vorbild:** {rv.get('candidate', '–')} (*{rv.get('status', 'offen')}*)",
        f"* **Draufsicht-Referenz:** {', '.join(cat.get('top_view_refs', []))} (Original-Stildatei, nur lokal, nicht im Repository)",
        f"* **Polygonbudget (Katalog):** {cat.get('tri_budget')}",
        "",
        spec.get("notes", ""),
        "",
        "## Dateien",
        "",
        f"* Blender: `{vid}.blend` (Collections `VEH_{vid}` → je Einheit `<einheit>__DMG0 … DMG{len(next(iter(units.values()))['levels']) - 1}`)",
        f"* Spec (Quelle aller Maße, Zonen und Farben): `spec.json`",
    ]
    for uid in units:
        lv = list(units[uid]["levels"])
        glbs = ", ".join(f"`exports/glb/{vid}/{uid}{'' if i == 0 else f'_dmg{i}'}.glb`" for i in range(len(lv)))
        lines.append(f"* GLB `{uid}`: {glbs}; FBX: `exports/fbx/{vid}/{uid}.fbx`")
    lines += ["", "## Kennzahlen", "",
              "| Einheit | Stufe | Objekte | Dreiecke gesamt | ohne Räder/Fahrwerk | Draufsicht IoU | ΔE (Mittel) |",
              "|---|---|---|---|---|---|---|"]
    for uid, st in units.items():
        tv = st.get("top_view") or {}
        for i, (lvn, d) in enumerate(st["levels"].items()):
            q = (f"{tv.get('iou', '–')}", f"{tv.get('delta_e_mean', '–')}") if i == 0 else ("", "")
            lines.append(f"| {uid} | {lvn} | {d['objects']} | {d['tris_total']} | {d['tris_without_wheels']} | {q[0]} | {q[1]} |")
    lines += ["", f"QS-Grenzen: IoU ≥ {QA_IOU}, ΔE-Mittel ≤ {QA_DE} (Raster 16×8, Flat-Licht, Sprite-Maßstab 1:1).", ""]
    lines += ["## Varianten", "",
              "Farbvarianten als `KHR_materials_variants` in jeder GLB-Datei:", ""]
    for v in stats["variants"]["paint"]:
        lines.append(f"* `{v}`")
    for v in stats["variants"]["lights"]:
        lines.append(f"* `{v}` (Leuchten mit Emission)")
    lines += ["", "`paint_<stadt>_rNN` = Original-Umfärbung NN aus der Stildatei der Stadt (HLS-Verschiebung);"
              " `livery_<stadt>` = abweichende Stadtlackierung, an deren Sprite gemessen.", ""]
    lines += ["## Objekte (DMG0)", ""]
    for uid, st in units.items():
        objs = st["levels"]["DMG0"]["per_object"]
        lines.append(f"**{uid}:** " + ", ".join(f"`{k}` ({v})" for k, v in objs.items()))
        lines.append("")
    lines += ["## Vorschau", ""]
    for uid in units:
        p = f"exports/previews/{vid}" + ("" if uid == vid else f"/{uid}")
        lines += [f"![{uid} Schadensstufen](../../../{p}/overview_damage.png)", "",
                  f"![{uid} Farbvarianten](../../../{p}/overview_colors.png)", ""]
    for c in sorted((ROOT / f"exports/previews/{vid}").glob("consist_*_iso.png")):
        lines += [f"![Zugverband {c.stem.split('_')[1]}](../../../exports/previews/{vid}/{c.name})", ""]
    lines += ["## Herkunft", "",
              "Eigenständige Rekonstruktion: Geometrie, Zonen und Farben sind im Spec von Hand festgelegt "
              "und mit `blender/` erzeugt. Aus dem Original-Sprite werden nur Umriss (Breite je Spalte) und "
              "mittlere Zonenfarben gemessen; keine Pixel, Texturen oder Modelle des Spiels werden übernommen "
              "(siehe `docs/LICENSES.md`).", ""]
    (vdir / "README.md").write_text("\n".join(lines))
