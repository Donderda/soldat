"""Vorschauen: 5 Ansichten je Schadensstufe, Übersichtsblätter, Farbvarianten,
Draufsicht im Sprite-Raster (QS) und – nur lokal – Vergleich mit der GTA-1-Referenz."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from blender.scripts import render

VIEW_ORDER = ["front", "side", "rear", "top", "iso"]
VIEW_DE = {"front": "Front", "side": "Seite", "rear": "Heck", "top": "Draufsicht", "iso": "Schräg"}
BG = (58, 60, 64)
FG = (230, 230, 230)


def font(size=14):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _paste(sheet, path, xy):
    im = Image.open(path).convert("RGBA")
    sheet.paste(im, xy, im)


def save_small(im, path):
    """Übersichtsblätter mit 256-Farben-Palette speichern (deutlich kleiner, verlustarm)."""
    im.convert("RGB").quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)


def swap_variant(objs, vidx):
    """Setzt die Materialien einer Variante; gibt Restore-Liste zurück."""
    restore = []
    for o in objs:
        if o.type != "MESH":
            continue
        for e in o.data.gltf2_variant_mesh_data:
            if any(v.variant.variant_idx == vidx for v in e.variants):
                restore.append((o.data, e.material_slot_index, o.data.materials[e.material_slot_index]))
                o.data.materials[e.material_slot_index] = e.material
    return restore


def restore_variant(restore):
    for me, slot, m in reversed(restore):
        me.materials[slot] = m


def render_all(vid, spec, cols, objsets, pal, pvars, L, W, outdir, level_names, size=320):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    res = {"views": {}, "sheets": {}}
    for lv, col in cols.items():
        objs = [o for o in col.all_objects if o.type == "MESH"]
        for v in VIEW_ORDER:
            p = outdir / f"dmg{lv}_{v}.png"
            render.render_view(objs, v, p, size=size)
            res["views"][(lv, v)] = p
    objs0 = [o for o in cols[0].all_objects if o.type == "MESH"]
    top = outdir / "top_sprite.png"
    render.render_top_sprite(objs0, L, W, top)
    res["top_sprite"] = top

    # Übersicht: Zeilen = Stufen, Spalten = Ansichten
    f, fs = font(16), font(13)
    pad, head = 8, 28
    sw = 120 + len(VIEW_ORDER) * (size + pad)
    sh = head + len(cols) * (size + pad) + 30
    sheet = Image.new("RGB", (sw, sh), BG)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 6), f"{vid} – Schadensstufen", fill=FG, font=f)
    for i, v in enumerate(VIEW_ORDER):
        d.text((120 + i * (size + pad) + 4, head - 2), VIEW_DE[v], fill=FG, font=fs)
    for r, lv in enumerate(sorted(cols)):
        y = head + 16 + r * (size + pad)
        d.text((pad, y + size // 2), f"DMG{lv}\n{level_names[lv]}", fill=FG, font=fs)
        for i, v in enumerate(VIEW_ORDER):
            _paste(sheet, res["views"][(lv, v)], (120 + i * (size + pad), y))
    p = outdir / "overview_damage.png"
    save_small(sheet, p)
    # Einzelansichten nur für DMG0 behalten (die Stufen stehen im Übersichtsblatt)
    for (lv, v), path in list(res["views"].items()):
        if lv:
            Path(path).unlink()
            del res["views"][(lv, v)]
    res["sheets"]["damage"] = p

    # Farbvarianten (Schrägansicht + Draufsicht, DMG0)
    tiles = []
    sc = bpy_scene()
    idx = {v.name: v.variant_idx for v in sc.gltf2_KHR_materials_variants_variants}
    names = [n for n, _ in pvars]
    vsize = 200
    for n in names:
        rs = swap_variant(objs0, idx[n])
        pi = outdir / f"_var_{n}_iso.png"
        pt = outdir / f"_var_{n}_top.png"
        render.render_view(objs0, "iso", pi, size=vsize)
        render.render_view(objs0, "top", pt, size=vsize)
        restore_variant(rs)
        tiles.append((n, pi, pt))
    cols_n = 6
    rows = (len(tiles) + cols_n - 1) // cols_n
    sheet = Image.new("RGB", (cols_n * (vsize + pad) + pad, 34 + rows * (2 * vsize + 24)), BG)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 6), f"{vid} – Farbvarianten (Original-Umfärbungen aus den Stildateien)", fill=FG, font=f)
    for k, (n, pi, pt) in enumerate(tiles):
        x = pad + (k % cols_n) * (vsize + pad)
        y = 34 + (k // cols_n) * (2 * vsize + 24)
        d.text((x, y), n.replace("paint_", ""), fill=FG, font=fs)
        _paste(sheet, pi, (x, y + 16))
        _paste(sheet, pt, (x, y + 16 + vsize))
        Path(pi).unlink()
        Path(pt).unlink()
    p = outdir / "overview_colors.png"
    save_small(sheet, p)
    res["sheets"]["colors"] = p

    # Lichtvarianten (EEVEE wäre nötig für Leuchten; Workbench zeigt die Grundfarbe)
    return res


def bpy_scene():
    import bpy
    return bpy.context.scene


def compare_sheet(vid, ref, res, path):
    """Lokales Vergleichsblatt (nicht im Repository): Referenz | Modell-Draufsicht | Schrägansicht."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    k = max(2, 360 // max(ref.width, 1))
    top = Image.open(res["top_sprite"]).convert("RGBA")
    a = ref.resize((ref.width * k, ref.height * k), Image.NEAREST)
    b = top.resize((top.width * k, top.height * k), Image.NEAREST)
    iso = Image.open(res["views"][(0, "iso")]).convert("RGBA")
    f = font(15)
    w = a.width + b.width + iso.width + 40
    h = max(a.height, iso.height) + 30
    sh = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(sh)
    d.text((10, 4), "GTA 1 (Referenz)", fill=FG, font=f)
    d.text((a.width + 20, 4), "Modell (Draufsicht)", fill=FG, font=f)
    d.text((a.width + b.width + 30, 4), "Modell (schräg)", fill=FG, font=f)
    sh.paste(a, (10, 26), a)
    sh.paste(b, (a.width + 20, 26), b)
    sh.paste(iso, (a.width + b.width + 30, 26), iso)
    sh.save(path)
    return path
