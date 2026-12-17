"""Misst die Zonenfarben eines Specs am Referenz-Sprite und schreibt sie als 'palette'.

Gemessen wird der Median der Sprite-Pixel je Materialrolle (nur Farbwerte, keine
Pixel werden übernommen). Ohne lokale Referenz bleibt die Palette unverändert.

    python3 tools/measure_palette.py vehicles/road/beast_gts/spec.json
"""
import json
import sys
from pathlib import Path

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import specio  # noqa: E402
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def lookup(rects, a, b, default):
    m = default
    for r in rects:
        if r[0] <= a <= r[1] and r[2] <= b <= r[3]:
            m = r[4]
    return m


def ref_image(spec):
    p = ROOT / "references" / spec["ref_city"] / f"{spec['ref']}.png"
    im = Image.open(p).convert("RGBA")
    return im.crop(im.getchannel("A").getbbox())


def measure_unit(spec, ref=None):
    """Median je Rolle; ref = (stadt, sprite) für alternative Referenz (z. B. Stadtlackierung)."""
    if ref:
        spec = dict(spec, ref_city=ref[0], ref=ref[1])
    im = np.array(ref_image(spec))
    # Von oben sichtbare Dachaufbauten (Teile mit top_mat) zählen ebenfalls als Zonen
    rects = list(spec["topmap"]) + [[*p["x"], *p["y"], p["top_mat"]] for p in spec.get("parts", []) if "top_mat" in p]
    H, Wd = im.shape[:2]
    groups = {}
    for y in range(H):
        for x in range(Wd):
            if im[y, x, 3] == 0:
                continue
            role = lookup(rects, x + 0.5, y + 0.5, spec.get("defaults", {}).get("top", "paint"))
            groups.setdefault(role, []).append(im[y, x, :3])
    return {role: "#" + "".join(f"{v:02x}" for v in np.median(np.array(px), axis=0).astype(int))
            for role, px in sorted(groups.items())}


CITIES = {"c1": ("liberty_city", "liberty-city"), "c2": ("san_andreas", "san-andreas"),
          "c3": ("vice_city", "vice-city")}


def catalog_refs(vid):
    data = json.loads((ROOT / "data/vehicles.json").read_text())
    vs = data["vehicles"] if isinstance(data, dict) else data
    return next((v.get("top_view_refs", []) for v in vs if v["id"] == vid), [])


def other_city_refs(ref, refs):
    """Gleiches Sprite in den anderen Städten: gleicher Name (Zug) oder Katalog-Referenz (Pkw-Modellnummer)."""
    out = {}
    for pre, (name, folder) in CITIES.items():
        if pre == ref[:2]:
            continue
        same = pre + ref[2:]
        if (ROOT / "references" / folder / f"{same}.png").exists() and not ref[3:].startswith("m"):
            out[name] = (folder, same)
            continue
        cand = [r for r in refs if r.startswith(pre + "_m")]
        if ref[3:].startswith("m") and cand:
            out[name] = (folder, cand[0])
    return out


def measure(spec_path):
    """Misst die Palette je Einheit und die Stadtlackierungen der anderen Städte (liveries)."""
    spec = specio.load(spec_path)
    units = spec["cars"].values() if "cars" in spec else [spec]
    refs = catalog_refs(spec["id"])
    for u in units:
        full = dict(spec, **u)
        u["palette"] = {**u.get("palette", {}), **measure_unit(full)}
        for name, alt in other_city_refs(full["ref"], refs).items():
            try:
                u.setdefault("liveries", {})[name] = measure_unit(full, alt)
            except FileNotFoundError:
                pass
    specio.save(spec_path, spec)
    return [u["palette"] for u in units]


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p, measure(p))
