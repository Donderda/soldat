#!/usr/bin/env python3
"""Lädt GTA-1-Draufsichtsreferenzen (Fahrzeug-Sprites) lokal nach references/.

Die Bilder sind urheberrechtlich geschützt (© DMA Design / Rockstar Games) und werden
nur als lokale Modellierreferenz verwendet; references/.gitignore verhindert das Einchecken.

Quelle: Spiegel der japanischen Fanseite "Area GTA" (gta-rdy) im öffentlichen
GitHub-Repository bramus/gta-js-resources, Pfad data/gta-rdy-jp/gta1/.
"""
from __future__ import annotations

import json
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://raw.githubusercontent.com/bramus/gta-js-resources/HEAD/data/gta-rdy-jp/gta1/"
CITY_DIR = {"c1": "liberty-city", "c2": "san-andreas", "c3": "vice-city", "cs": "special"}


def sprite_names() -> list[str]:
    catalog = json.loads((ROOT / "data" / "vehicles.json").read_text(encoding="utf-8"))
    names: set[str] = set()
    for v in catalog["vehicles"]:
        names.update(v.get("top_view_refs", []))
    return sorted(names)


FXT_URL = ("https://raw.githubusercontent.com/bramus/gta-js-resources/HEAD/"
           "data/daniel-marschall/files/GTADATA/ENGLISH_FXT.TXT")


def main() -> int:
    failed = []
    fxt = ROOT / "references" / "ENGLISH_FXT.TXT"  # für tests/test_catalog.py
    if not fxt.exists():
        with urllib.request.urlopen(FXT_URL, timeout=30) as r:
            fxt.write_bytes(r.read())
    for name in sprite_names():
        prefix = name.split("_", 1)[0]
        target = ROOT / "references" / CITY_DIR[prefix] / f"{name}.png"
        if target.exists():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            with urllib.request.urlopen(BASE + name + ".png", timeout=30) as r:
                target.write_bytes(r.read())
            print("ok  ", target.relative_to(ROOT))
        except Exception as exc:  # noqa: BLE001 - report and continue
            failed.append(name)
            print("FAIL", name, exc, file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
