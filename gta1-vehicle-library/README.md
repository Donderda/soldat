# GTA 1 – Low-Poly-Fahrzeugbibliothek

Eigenständige 3D-Rekonstruktion der gesamten Fahrzeugflotte des ursprünglichen *Grand Theft Auto* (DMA Design, 1997)
im GTA-1-/PS1-Low-Poly-Stil. Die Modelle werden per Blender-Python (`bpy`) erzeugt und als `.blend` und GLB exportiert.

**Oberstes Qualitätsziel:** Von oben sieht jedes Modell möglichst genau so aus wie das Original-Sprite.
Das wird automatisch gemessen (Silhouetten-IoU, Farbzonen-ΔE); siehe `docs/IMPLEMENTATION_PLAN.md`.

## Stand

| Phase | Status |
|---|---|
| 1–3 Recherche, Katalog, reale Vorbilder | ✅ 61 Modelleinheiten aus 67 Typ-IDs, alle drei Städte, abgeglichen mit den Original-Stildateien |
| 4 Blender-Grundsystem | ✅ `blender/` – Loft-Generator, Teile, Leuchten, Schiene, Schäden, Varianten, Export, Renderer, QS |
| 5 Prototypen | ✅ Beast GTS, Portsmouth, Train (Triebwagen + Mittelwagen, Zugverband) |
| 6 Abnahme der Prototypen | ⏳ wartet auf Freigabe |
| 7–10 Restflotte, Schäden, Export, QS | – |

## Dokumente

* [`docs/VEHICLE_CATALOG.md`](docs/VEHICLE_CATALOG.md) – vollständiger Fahrzeugkatalog (generiert)
* [`docs/REAL_VEHICLE_REFERENCES.md`](docs/REAL_VEHICLE_REFERENCES.md) – reale Vorbilder nach Belegstatus (generiert)
* [`docs/IMPLEMENTATION_PLAN.md`](docs/IMPLEMENTATION_PLAN.md) – Umsetzungsplan, Architektur, Phasen
* [`docs/BLENDER_SYSTEM.md`](docs/BLENDER_SYSTEM.md) – Generatoren, Spec-Format, Hierarchie, neues Fahrzeug anlegen
* [`docs/MODELING_GUIDELINES.md`](docs/MODELING_GUIDELINES.md) – Stil, Maßstab, Ausrichtung, Benennung, Budgets
* [`docs/DAMAGE_SYSTEM.md`](docs/DAMAGE_SYSTEM.md) – Schadensstufen und -zonen
* [`docs/EXPORT_GUIDE.md`](docs/EXPORT_GUIDE.md) – Export und Ablage
* [`docs/LICENSES.md`](docs/LICENSES.md) – Rechtliches, externe Quellen

## Prototypen

| Modell | Draufsicht IoU | ΔE | Dreiecke (DMG0, ohne Räder) | Stufen | Farbvarianten |
|---|---|---|---|---|---|
| [Beast GTS](vehicles/road/beast_gts/README.md) | 0,99 | 13,6 | 996 | 4 | 24 |
| [Portsmouth](vehicles/road/portsmouth/README.md) | 0,997 | 9,2 | 792 | 4 | 18 |
| [Train – Triebwagen](vehicles/rail/train/README.md) | 0,99 | 8,4 | 1.278 | 3 | 2 |
| [Train – Mittelwagen](vehicles/rail/train/README.md) | 0,999 | 8,7 | 1.358 | 3 | 2 |

![Beast GTS](exports/previews/beast_gts/overview_damage.png)

## Schnellstart

```bash
pip install bpy==5.3.1 pillow numpy pytest
python3 tools/fetch_gta1_data.py    # Original-Spieldaten von archive.org, nur lokal (nicht eingecheckt)
python3 tools/g24_extract.py        # Draufsichten und Fahrzeugtabellen -> references/<stadt>/
python3 tools/import_g24.py         # Abgleich -> data/vehicles.json
python3 tools/sprite_metrics.py     # Messwerte -> data/sprite_metrics.json
python3 tools/build_catalog.py      # Katalog und Vorbilder-Dokument neu erzeugen
python3 blender/scripts/build_vehicle.py beast_gts portsmouth train
python3 blender/scripts/compose_train.py L M M L
python3 -m pytest -q tests
```

## Struktur

```
data/          vehicles.json (Fahrzeugdatenbank), sprite_metrics.json (Messwerte)
docs/          Dokumentation
references/    lokale Referenzen (gitignored)
tools/         Recherche- und Messwerkzeuge
blender/       generators/, materials/, templates/, scripts/
vehicles/      road/, emergency/, commercial/, rail/, water/, air/ – je Fahrzeug eine .blend und README
exports/       glb/, fbx/, previews/
tests/         Katalog-, Datei-, GLB-, Budget- und Draufsichttests
```
