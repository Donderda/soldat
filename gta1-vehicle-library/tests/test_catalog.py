"""Konsistenzprüfungen für data/vehicles.json und den generierten Katalog."""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "data/vehicles.json").read_text(encoding="utf-8"))
VEHICLES = DATA["vehicles"]
GROUPS = {"road", "commercial", "emergency", "rail", "water", "air"}
STATUS = {"gesichert", "wahrscheinlich", "vermutet", "umstritten", "offen"}


def fxt_car_ids():
    """Alle [carN]-IDs mit Namen aus dem FXT-Dump (falls lokal vorhanden)."""
    p = ROOT / "references" / "ENGLISH_FXT.TXT"
    if not p.exists():
        return None
    return set(re.findall(r"^\[(car\d+)\]", p.read_text(errors="replace"), re.M))


def test_ids_unique_and_snake_case():
    ids = [v["id"] for v in VEHICLES]
    assert len(ids) == len(set(ids))
    assert all(re.fullmatch(r"[a-z][a-z0-9_]*", i) for i in ids)


def test_fields_valid():
    for v in VEHICLES:
        assert v["group"] in GROUPS, v["id"]
        assert v["real_vehicle"]["status"].split(" ")[0] in STATUS, v["id"]
        assert set(v["cities"].values()) <= {"T", "M", "S", "D", "?", ""}, v["id"]
        for s in v["real_vehicle"]["sources"] + v["city_sources"]:
            assert s in DATA["sources"], (v["id"], s)


def test_every_fxt_vehicle_is_catalogued():
    """Jede Fahrzeug-ID aus ENGLISH.FXT (Q1) muss genau einer Modelleinheit zugeordnet sein."""
    known = [f for v in VEHICLES for f in v["fxt"]]
    assert len(known) == len(set(known))
    q1 = {f"car{n}" for n in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 17, 18, 19, 21, 22, 25, 26, 27,
                              28, 29, 31, 33, 34, 35, 36, 37, 41, 42, 43, 44, 45, 46, 47, 50, 51, 53, 54, 55,
                              58, 61, 62, 63, 64, 65, 66, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82,
                              83, 86, 87)}
    local = fxt_car_ids()
    if local is not None:
        assert local == q1
    assert q1 <= set(known)


def test_required_categories_present():
    groups = {v["group"] for v in VEHICLES}
    assert GROUPS <= groups
    names = {v["id"] for v in VEHICLES}
    assert {"train", "tram", "boat", "helicopter", "bike", "superbike", "tank"} <= names


def test_three_prototypes():
    assert sorted(v["id"] for v in VEHICLES if v["prototype"]) == ["beast_gts", "portsmouth", "train"]


def test_g24_cities_consistent():
    """Jede Stadt mit Vorkommen hat Fahrzeugdaten aus den Stildateien (Q8) und eine Draufsicht."""
    for v in VEHICLES:
        for city, flag in v["cities"].items():
            if flag in {"T", "M", "S"}:
                assert city in v["g24"], (v["id"], city)
                assert v["top_view_refs"], v["id"]


def test_sprite_metrics_cover_refs():
    metrics = json.loads((ROOT / "data/sprite_metrics.json").read_text())["sprites"]
    for v in VEHICLES:
        for r in v["top_view_refs"]:
            assert r in metrics, (v["id"], r)


def test_catalog_up_to_date():
    text = (ROOT / "docs/VEHICLE_CATALOG.md").read_text(encoding="utf-8")
    for v in VEHICLES:
        assert f"`{v['id']}`" in text, v["id"]
