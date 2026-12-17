#!/usr/bin/env python3
"""Gleicht data/vehicles.json mit den Fahrzeugtabellen (car_info) der Original-Stildateien ab.

Voraussetzung: python3 tools/g24_extract.py (erzeugt references/g24_summary.json, lokal).
Übernimmt pro Fahrzeug und Stadt: Vorkommen, Fahrzeugklasse (vtype), Kollisionsmaße, Spritemaß,
Anzahl Schadens-/Zustands-Deltas, Cabrio-Flag – sowie die Draufsicht-Referenzen c<stadt>_m<modell>.
"""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
CITIES = [("liberty-city", "liberty_city", 1), ("san-andreas", "san_andreas", 2), ("vice-city", "vice_city", 3)]
# im Stil vorhanden, aber laut Q2/Q3 kein normaler Straßenverkehr
MISSION_ONLY = {"monster_bug", "love_wagon", "model_car", "boat"}
STYLE_ONLY = {"helicopter"}  # im Stil vorhanden, im regulären Spiel ungenutzt (Q2)
EXTRA_REFS = {"train": ["c1_train_0", "c1_train_1", "c1_train_2", "c1_train_3", "c1_train_4"],
              "tram": ["c2_tram_0"], "tank": ["c1_tank_0", "c1_tank_1"], "apc": ["c1_tank_1"]}


def main() -> None:
    summary = json.loads((ROOT / "references/g24_summary.json").read_text())
    path = ROOT / "data/vehicles.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["sources"]["Q8"] = {
        "title": "STYLE001–003.G24 – Original-Stildateien von GTA 1 (car_info, Sprites), lokal ausgelesen",
        "url": "https://archive.org/details/gta1_cd",
        "kind": "Primärquelle (Spieldaten); Format nach DMA 'GTA Data Formats' (cds.doc)"}
    data["city_legend"]["S"] = "im Stil enthalten, im regulären Spiel ungenutzt"
    for v in data["vehicles"]:
        models = [int(f[3:]) for f in v["fxt"]]
        g24, refs = {}, []
        for city, key, n in CITIES:
            hits = [c for c in summary[city]["cars"] if c["model"] in models]
            if hits:
                v["cities"][key] = "S" if v["id"] in STYLE_ONLY else "M" if v["id"] in MISSION_ONLY else "T"
                g24[key] = [{k: c[k] for k in ("model", "record", "vtype", "vtype_name", "width", "height", "depth",
                                                "sprite_w", "sprite_h", "ndeltas", "convertible", "doors", "remap24_hls")}
                            for c in hits]
                refs += [f"c{n}_m{c['model']}" for c in hits]
            else:
                v["cities"][key] = ""
        if not g24:
            v["cities"] = {k: "D" for _, k, _ in CITIES}
        v["g24"] = g24
        v["top_view_refs"] = refs + EXTRA_REFS.get(v["id"], [])
        if "Q8" not in v["city_sources"]:
            v["city_sources"] = ["Q8"] + [s for s in v["city_sources"] if s != "Q4"]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for v in data["vehicles"]:
        print(f"{v['id']:20s} {''.join(v['cities'][k] or '-' for _, k, _ in CITIES)}  {v['top_view_refs']}")


if __name__ == "__main__":
    main()
