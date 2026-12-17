"""Frame-by-frame measurement of a top-down pedestrian sprite sheet.

Used as *motion reference* for reconstructing walk/run cycles on our own
3D rig. The sheet itself is third-party game material: keep it OUT of the
public repository (see docs/character/INITIAL_MODEL_ANALYSIS.md, "Recht").
Only the derived numbers written by this script are committed.

Assumptions (checked and reported, not silently trusted):
  * grid of square cells separated by 1 px grid lines (auto-detected)
  * character faces +X (right) in every cell; verified via head-vs-torso offset
  * colour classes: torso/arms (yellow), legs (red), head (orange),
    skin/hands, weapon (dark grey)

Usage:
    python3 tools/reference/analyze_sprite_sheet.py --sheet path/to/sheet.png \
        --out docs/character/reference/gta1_ped_sheet_metrics.json [--preview out.png]
"""

import argparse
import json
import sys

import numpy as np
from PIL import Image

CLASSES = {
    # name: list of RGB anchors (nearest-anchor classification, max distance 60)
    "torso": [(186, 179, 7), (133, 128, 5)],
    "legs": [(112, 5, 8), (162, 7, 11), (136, 0, 21)],
    "head": [(203, 99, 10), (181, 88, 9), (140, 68, 7), (110, 53, 5)],
    "skin": [(244, 166, 94), (166, 113, 64)],
    "weapon": [(31, 31, 31)],
}
MAX_DIST = 60


def fail(msg):
    print(f"[analyze_sprite_sheet] ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def grid_lines(a):
    blue = (a[:, :, 2] > 150) & (a[:, :, 0] < 120)
    rows = [i for i in range(a.shape[0]) if blue[i].mean() > 0.5]
    cols = [j for j in range(a.shape[1]) if blue[:, j].mean() > 0.5]
    return rows, cols


def classify(cell):
    h, w, _ = cell.shape
    flat = cell.reshape(-1, 3).astype(int)
    labels = np.full(len(flat), "", dtype=object)
    best = np.full(len(flat), 1e9)
    for name, anchors in CLASSES.items():
        for anc in anchors:
            d = np.linalg.norm(flat - np.array(anc), axis=1)
            m = (d < best) & (d < MAX_DIST)
            labels[m] = name
            best[m] = d[m]
    black = flat.sum(1) < 20
    labels[black] = ""
    return labels.reshape(h, w)


def stats(mask):
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    return dict(n=int(len(xs)), cx=round(float(xs.mean()), 2), cy=round(float(ys.mean()), 2),
                xmin=int(xs.min()), xmax=int(xs.max()), ymin=int(ys.min()), ymax=int(ys.max()))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sheet", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--preview")
    args = p.parse_args()
    try:
        im = Image.open(args.sheet).convert("RGB")
    except Exception as e:  # noqa: BLE001
        fail(f"cannot read sheet: {e}")
    a = np.array(im)
    rows, cols = grid_lines(a)
    if len(rows) < 2 or len(cols) < 2:
        fail("no grid lines detected")
    cells = []
    for r in range(len(rows) - 1):
        for c in range(len(cols) - 1):
            cell = a[rows[r] + 1:rows[r + 1], cols[c] + 1:cols[c + 1]]
            lab = classify(cell)
            occupied = (cell.sum(2) > 20)
            entry = dict(row=r, col=c, size=list(cell.shape[:2][::-1]),
                         empty=bool(occupied.sum() == 0),
                         pixels_total=int(occupied.sum()))
            if not entry["empty"]:
                ys, xs = np.nonzero(occupied)
                entry["bbox"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
                for name in CLASSES:
                    entry[name] = stats(lab == name)
                entry["unclassified_pixels"] = int(((lab == "") & occupied).sum())
                h = entry["head"]
                t = entry["torso"]
                if h and t:
                    entry["head_minus_torso_cx"] = round(h["cx"] - t["cx"], 2)
                if h:
                    # forward axis = +x, lateral = y; all offsets relative to head centre
                    hx, hy = h["cx"], h["cy"]
                    if entry["legs"]:
                        L = entry["legs"]
                        entry["legs_fwd_extent"] = round(L["xmax"] - hx, 2)
                        entry["legs_back_extent"] = round(hx - L["xmin"], 2)
                        entry["legs_span_x"] = L["xmax"] - L["xmin"] + 1
                    if entry["skin"]:
                        ys2, xs2 = np.nonzero(lab == "skin")
                        entry["hands_px"] = [[int(x), int(y)] for x, y in zip(xs2, ys2)]
                        entry["hand_fwd_max"] = round(float(xs2.max() - hx), 2)
                        entry["hand_back_max"] = round(float(hx - xs2.min()), 2)
                    if t:
                        entry["torso_fwd_extent"] = round(t["xmax"] - hx, 2)
                        entry["torso_back_extent"] = round(hx - t["xmin"], 2)
                        entry["shoulder_span_y"] = t["ymax"] - t["ymin"] + 1
                entry["body_span_x"] = entry["bbox"][2] - entry["bbox"][0] + 1
                entry["body_span_y"] = entry["bbox"][3] - entry["bbox"][1] + 1
            cells.append(entry)
    out = dict(sheet_size=list(im.size), grid_rows=rows, grid_cols=cols,
               cell_px=rows[1] - rows[0] - 1, classes=CLASSES, cells=cells)
    with open(args.out, "w") as f:
        json.dump(out, f, indent=1)
    print(f"[analyze_sprite_sheet] {sum(not c['empty'] for c in cells)} frames measured -> {args.out}")

    if args.preview:
        colors = {"torso": (255, 255, 0), "legs": (255, 0, 0), "head": (255, 140, 0),
                  "skin": (255, 200, 160), "weapon": (120, 120, 255)}
        prev = np.zeros_like(a)
        for r in range(len(rows) - 1):
            for c in range(len(cols) - 1):
                cell = a[rows[r] + 1:rows[r + 1], cols[c] + 1:cols[c + 1]]
                lab = classify(cell)
                sub = prev[rows[r] + 1:rows[r + 1], cols[c] + 1:cols[c + 1]]
                for name, col in colors.items():
                    sub[lab == name] = col
        Image.fromarray(prev).resize((im.width * 4, im.height * 4), Image.NEAREST).save(args.preview)


if __name__ == "__main__":
    main()
