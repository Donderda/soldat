"""Extract GTA 1 pedestrian sprites from STYLE00x.G24 for LOCAL motion reference,
and identify the frames of a user-provided sprite sheet by exact pixel match.

Original game material: output goes to a git-ignored folder
(assets/reference_private/). Only derived numbers (sprite indices, sizes,
frame mapping) may be committed.

Re-uses the G24 parser `Style` of gta1-vehicle-library/tools/g24_extract.py
(branch claude/gta1-vehicle-library-rrlp3s); pass its folder via --parser-dir.

    python3 tools/reference/extract_gta1_peds.py \
        --gtadata path/to/GTADATA --parser-dir path/to/gta1-vehicle-library/tools \
        --out assets/reference_private/gta1_peds \
        [--sheet assets/reference_private/gta1_ped_sheet.png] \
        --index docs/character/reference/gta1_ped_sprite_index.json
"""

import argparse
import json
import pathlib
import sys

import numpy as np
from PIL import Image


def fail(m):
    print(f"[extract_gta1_peds] ERROR: {m}", file=sys.stderr)
    sys.exit(1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--gtadata", required=True)
    p.add_argument("--parser-dir", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--sheet")
    p.add_argument("--index", required=True)
    a = p.parse_args()
    out = pathlib.Path(a.out)
    if "reference_private" not in out.parts:
        fail("output must be inside a reference_private/ folder (git-ignored)")
    sys.path.insert(0, str(pathlib.Path(a.parser_dir).resolve()))
    try:
        from g24_extract import Style
    except ImportError as e:
        fail(f"cannot import g24_extract from {a.parser_dir}: {e}")
    index = {"source": "GTA 1 (PC, DMA Design 1997), GTADATA/STYLE00x.G24, sprite group 'ped'",
             "note": "sprites face DOWN (+image y) in the original data", "styles": {}}
    frames = {}
    for n in (1, 2, 3):
        f = pathlib.Path(a.gtadata) / f"STYLE00{n}.G24"
        if not f.exists():
            fail(f"missing {f}")
        st = Style(f)
        start, cnt = st.groups["ped"]
        d = out / f"style00{n}"
        d.mkdir(parents=True, exist_ok=True)
        entries = []
        for i in range(cnt):
            im = st.sprite_image(start + i)
            im.save(d / f"ped_{i:03d}.png")
            entries.append({"ped_index": i, "sprite": start + i, "w": im.width, "h": im.height,
                            "clut": st.sprites[start + i]["clut"]})
            frames[(n, i)] = im
        index["styles"][f"STYLE00{n}"] = {"ped_first_sprite": start, "ped_count": cnt, "sprites": entries}
        # contact sheet (local only), 16 per row, 2x scale, index labels via grid order
        cols, cell = 16, 26
        rows = (cnt + cols - 1) // cols
        sheet = Image.new("RGBA", (cols * cell, rows * cell), (0, 0, 0, 255))
        for i in range(cnt):
            im = frames[(n, i)]
            sheet.alpha_composite(im, ((i % cols) * cell + (cell - im.width) // 2,
                                       (i // cols) * cell + (cell - im.height) // 2))
        sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(out / f"style00{n}_peds_sheet.png")
        print(f"[extract_gta1_peds] STYLE00{n}: ped sprites {start}..{start + cnt - 1} ({cnt}) -> {d}")

    if a.sheet:
        sh = np.array(Image.open(a.sheet).convert("RGB")).astype(int)
        blue = (sh[:, :, 2] > 150) & (sh[:, :, 0] < 120)
        lines = [i for i in range(sh.shape[0]) if blue[i].mean() > 0.5]
        cand = {}
        for (n, i), im in frames.items():
            arr = np.array(im)
            rgb, alpha = arr[:, :, :3].astype(int), arr[:, :, 3] > 0
            for rot in range(4):  # sheet may be rotated relative to the data
                cand.setdefault((n, i, rot), (np.rot90(rgb, rot), np.rot90(alpha, rot)))
        mapping = []
        for r in range(len(lines) - 1):
            for c in range(len(lines) - 1):
                cellpx = sh[lines[r] + 1:lines[r + 1], lines[c] + 1:lines[c + 1]]
                occ = cellpx.sum(2) > 20
                if not occ.any():
                    continue
                ys, xs = np.nonzero(occ)
                crop = cellpx[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
                cocc = occ[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
                best = None
                for (n, i, rot), (rgb, al) in cand.items():
                    if not al.any():
                        continue
                    yy, xx = np.nonzero(al)
                    s_rgb = rgb[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
                    s_al = al[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
                    if s_rgb.shape[:2] != crop.shape[:2]:
                        continue
                    shape_err = (s_al != cocc).mean()
                    col_err = np.abs(s_rgb - crop)[s_al & cocc].mean() if (s_al & cocc).any() else 255
                    score = shape_err * 100 + col_err
                    if best is None or score < best[0]:
                        best = (score, n, i, rot, shape_err, col_err)
                entry = {"sheet_row": r, "sheet_col": c}
                if best:
                    entry.update(style=f"STYLE00{best[1]}", ped_index=best[2], rot90=best[3],
                                 shape_mismatch=round(float(best[4]), 4), mean_color_diff=round(float(best[5]), 2),
                                 exact=bool(best[4] == 0 and best[5] < 1))
                mapping.append(entry)
        index["user_sheet_mapping"] = mapping
        ex = sum(m.get("exact", False) for m in mapping)
        print(f"[extract_gta1_peds] user sheet: {ex}/{len(mapping)} frames matched exactly")
    pathlib.Path(a.index).parent.mkdir(parents=True, exist_ok=True)
    with open(a.index, "w") as fh:
        json.dump(index, fh, indent=1)
    print(f"[extract_gta1_peds] index -> {a.index}")


if __name__ == "__main__":
    main()
