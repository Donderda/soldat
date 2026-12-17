#!/usr/bin/env python3
"""Vermisst die lokalen GTA-1-Draufsichten und schreibt reine Messwerte nach data/sprite_metrics.json.

Pro Sprite (Front zeigt im Sprite nach rechts = +X):
  * length_px / width_px      – Bounding-Box der deckenden Pixel
  * length_m / width_m        – mit dem Projektmaßstab (MODELING_GUIDELINES.md) umgerechnet
  * width_profile             – Breite der Silhouette in 16 Abschnitten vom Heck (0) zur Front (15),
                                normiert auf width_px. Grundlage für den Grundriss des Modells.
  * coverage                  – Anteil deckender Pixel in der Bounding-Box (Rundheit der Ecken)

Es werden keine Bilddaten gespeichert, nur Zahlen.
"""
from __future__ import annotations

import json
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
METERS_PER_PX = 0.075  # siehe docs/MODELING_GUIDELINES.md, Abschnitt "Maßstab"
SLICES = 16


def measure(path: pathlib.Path) -> dict:
    im = Image.open(path).convert("RGBA")
    alpha = im.getchannel("A")
    x0, y0, x1, y1 = alpha.getbbox()
    w, h = x1 - x0, y1 - y0
    px = alpha.load()
    cols = []
    for x in range(x0, x1):
        ys = [y for y in range(y0, y1) if px[x, y] > 0]
        cols.append((max(ys) - min(ys) + 1) if ys else 0)
    # Sprite: Front rechts. Profil vom Heck (links) zur Front (rechts).
    profile = []
    for i in range(SLICES):
        a, b = i * w // SLICES, max((i + 1) * w // SLICES, i * w // SLICES + 1)
        profile.append(round(max(cols[a:b]) / h, 3))
    filled = sum(1 for x in range(x0, x1) for y in range(y0, y1) if px[x, y] > 0)
    # Pixelgenauer Umriss: je Spalte (Heck -> Front) oberste und unterste deckende Zeile, relativ zur Bounding-Box.
    # Bildoben = linke Fahrzeugseite. Reine Zahlen, keine Farbinformation.
    outline = []
    for x in range(x0, x1):
        ys = [y - y0 for y in range(y0, y1) if px[x, y] > 0]
        outline.append([min(ys), max(ys)] if ys else [None, None])
    return {
        "length_px": w,
        "width_px": h,
        "length_m": round(w * METERS_PER_PX, 3),
        "width_m": round(h * METERS_PER_PX, 3),
        "width_profile": profile,
        "coverage": round(filled / (w * h), 3),
        "outline": outline,
    }


def main() -> None:
    out = {"meters_per_px": METERS_PER_PX, "orientation": "sprite front = +X (right)", "sprites": {}}
    for p in sorted((ROOT / "references").glob("*/c*.png")):
        if "alldeltas" not in p.stem:
            out["sprites"][p.stem] = measure(p)
    target = ROOT / "data" / "sprite_metrics.json"
    target.write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{len(out['sprites'])} Sprites vermessen -> {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
