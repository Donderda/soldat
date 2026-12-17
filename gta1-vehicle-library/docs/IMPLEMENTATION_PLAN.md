# Umsetzungsplan

Stand: Phase 1–5 abgeschlossen. Die drei Prototypen sind gebaut und geprüft; Phase 6 (Abnahme) steht aus. Die Massenmodellierung beginnt erst nach der Abnahme.

## 1. Leitprinzip: Draufsicht-Treue

GTA 1 wird **ausschließlich von oben** gespielt. Ein Modell gilt deshalb erst als gelungen, wenn sein
orthografisches Rendering von oben dem Original-Sprite möglichst genau entspricht. Alle anderen Ansichten
(Seite, Front, Heck) ergänzen das, was die Draufsicht nicht zeigt, und folgen dem realen Vorbild.

Umsetzung in vier Schritten pro Fahrzeug:

Die Referenz ist das **Original-Sprite aus den Stildateien** (`STYLE00x.G24`), lokal ausgelesen mit
`tools/fetch_gta1_data.py` und `tools/g24_extract.py`. Für 60 der 61 Modelle liegt eine Draufsicht vor
(nur der Breakdown Truck hat keine Spieldaten).

1. **Grundriss aus dem Sprite.** `tools/sprite_metrics.py` misst Länge, Breite und das Breitenprofil
   (16 Abschnitte vom Heck zur Front). Der Generator baut daraus den Grundriss 1:1 im Projektmaßstab
   **0,075 m pro Sprite-Pixel**. Abgerundete Ecken des Sprites werden zu Fasen und nicht zu Rundungen.
2. **Aufbau-Stationen aus dem Sprite.** Für jedes Fahrzeug wird ein Spec-File angelegt
   (`blender/generators/specs/<id>.py`). Darin stehen die Längspositionen der markanten Kanten als
   Anteil der Fahrzeuglänge: Stoßfänger, Haubenkante, Windschutzscheibe, Dachvorder- und Dachhinterkante,
   Heckscheibe, Kofferraum, Ladefläche. Diese Stationen werden einmalig am Sprite abgelesen und dokumentiert.
3. **Eigene Farbflächen statt Sprite-Pixel.** Lackfarbe, Scheiben, Lichter, Streifen und Beschriftungen
   werden als eigene Flächen und Materialien nachgebaut, mit der gleichen Lage und Farbwirkung wie im
   Original. Es wird **kein** Pixel aus den Original-Sprites in Texturen übernommen (siehe `LICENSES.md`).
4. **Automatischer Draufsicht-Vergleich** (`tests/test_top_view.py`):
   * Orthografisches Rendering von oben, auf Sprite-Auflösung verkleinert (Front nach rechts).
   * **Silhouetten-IoU ≥ 0,92** gegenüber der Sprite-Maske.
   * **Farbzonenvergleich:** Beide Bilder werden auf 16×8 Zellen gemittelt, verglichen wird die mittlere
     Abweichung ΔE (CIELAB). Grenzwert ≤ 12 für die Hauptlackierung. Der Schwellenwert wird an den Prototypen kalibriert.
   * **Vergleichsblatt** `exports/previews/compare/<id>.png`: Original-Sprite (vergrößert, Nearest Neighbour)
     neben dem eigenen Rendering von oben und schräg. Das Blatt enthält Originalgrafik, bleibt deshalb lokal
     und wird nicht eingecheckt.

## 2. Blender-Architektur

| Baustein | Datei | Aufgabe |
|---|---|---|
| Spec-Format | `vehicles/<kat>/<id>/spec.json`, beschrieben in `docs/BLENDER_SYSTEM.md` | Höhenverlauf, Dachbreite, Farbzonen (topmap/sidemap/frontmap), Teile, Leuchten, Räder, Türen, Kupplungen, Drehgestelle, Palette |
| Koordinaten | `blender/generators/frame.py` | Sprite-Grundriss (px) ↔ Blender (m), 0,075 m/px |
| Karosserie | `blender/generators/body.py` | Loft über Stationen; Breite = pixelgenauer Sprite-Umriss; Zonenkanten als Teilungen; Materialrolle je Fläche |
| Teile, Leuchten, Räder | `blender/generators/assemble.py`, `meshutil.py` | Quader-Teile, gespiegelte Leuchten als Einzelobjekte, 8-seitige Räder mit Felge |
| Schiene | `blender/generators/rail.py` | Wagenkasten mit Dachprofil und Fensterband, Türen, Dachaufbauten, Kupplungen, Drehgestelle, Radsätze |
| Schäden | `blender/generators/damage.py` | deterministische Stufen für Straße und Schiene, siehe `DAMAGE_SYSTEM.md` |
| Materialien | `blender/materials/library.py` | gemeinsame Palette, nur Base Color (+ Emission für eingeschaltete Leuchten), Roughness 1 |
| Varianten | `blender/materials/variants.py` | Original-Umfärbungen je Stadt, Stadtlackierungen, Lichtzustände → `KHR_materials_variants` |
| Szene | `blender/templates/vehicle_scene.py` | Collections, Einheiten, Farbmanagement |
| Pipeline | `blender/scripts/build_vehicle.py` | Spec → `.blend` → GLB/FBX → Vorschauen → QS → Statistik → Modell-README |
| Rendering | `blender/scripts/render.py`, `previews.py` | Workbench: 5 Ansichten, Übersichtsblätter, Draufsicht im Sprite-Raster |
| QS | `blender/scripts/qa.py`, `tests/test_models.py` | IoU und ΔE gegen das Sprite, Datei-, GLB-, Budget- und Schadensprüfungen |
| Zugverband | `blender/scripts/compose_train.py` | Wagen über die Kupplungs-Empties zu einem Verband zusammensetzen |
| Palette messen | `tools/measure_palette.py` | mittlere Zonenfarben und Stadtlackierungen am lokalen Sprite messen → `spec.json` |

Technik: `bpy` als Python-Modul (PyPI `bpy` 5.x, headless, ohne GUI). Alle Modelle werden
**vollständig per Skript erzeugt** und sind damit reproduzierbar. Manuelle Nacharbeit in Blender ist
erlaubt, muss aber im Spec-File oder als Patch-Skript festgehalten werden.

## 3. Phasen

| Phase | Inhalt | Ergebnis | Status |
|---|---|---|---|
| 1 | Recherche GTA-1-Fahrzeuge | Quellen Q1–Q8 inkl. Original-Stildateien, Typ-IDs, Stadtzuordnung | ✅ |
| 2 | Fahrzeugkatalog | `VEHICLE_CATALOG.md`, `data/vehicles.json` (61 Modelleinheiten) | ✅ |
| 3 | Reale Vorbilder | `REAL_VEHICLE_REFERENCES.md` mit Statusstufen | ✅ |
| 4 | Blender-Grundsystem | Generatoren, Material-Bibliothek, Export, Renderer, Draufsicht-Test | ✅ |
| 5 | 3 Prototypen | **Beast GTS** (Sportwagen), **Portsmouth** (Limousine), **Train** (Triebwagen + Mittelwagen) – je mit allen Schadensstufen und Farbvarianten | ✅ |
| 6 | Visuelle QS | Vergleichsblätter, IoU/ΔE-Werte, 5 Ansichten → **Abnahme durch dich** | ⏳ wartet auf Abnahme |
| 7 | Stilüberarbeitung | Anpassung von Generatoren und Grenzwerten nach Feedback | |
| 8 | Restliche Flotte | in Paketen: (a) Pkw mit Draufsicht, (b) Nutzfahrzeuge und Busse, (c) Einsatz- und Militärfahrzeuge, (d) Zweiräder, (e) Tram, Boot, Hubschrauber | |
| 9 | Schadensvarianten | für alle geeigneten Modelle | |
| 10 | Batch-Export und QS | alle GLB, Vorschauen, Statistik, Flottenbild, Testlauf | |

**Freigabepunkt:** Die Massenmodellierung (Phase 8) startet erst nach deiner Abnahme der Prototypen in Phase 6.

## 4. Lieferumfang je Modell

* `vehicles/<gruppe>/<id>/<id>.blend` – eine Datei je Fahrzeug, alle Schadensstufen als Collections
* `exports/glb/<id>/<id>.glb` (intakt, mit Farbvarianten) und `<id>_dmg1..3.glb`; optional `exports/fbx/`
* `exports/previews/<id>/{front,side,rear,top,iso}.png` sowie `<id>_sheet.png` (alle Ansichten, Schadensstufen, Farben)
* `vehicles/<gruppe>/<id>/README.md` – technische Dokumentation: gewähltes Vorbild, Maße, Stationen,
  Polygonstatistik je Objekt und Stufe, Farbvarianten, Abweichungen vom Original, IoU/ΔE-Werte
* Zusätzlich: `exports/previews/fleet.png` als Gesamtbild der Flotte, maßstabsgetreu nebeneinander

## 5. Zug und Straßenbahn

* Gemeinsamer Baukasten `rail.py`: Wagenkasten, Drehgestell (Rahmen, 2 Radsätze, Federn als Blöcke),
  Radsatz, Scharfenberg-artige Kupplung, Schiebetüren (separat, animierbar), Fensterband, Dachlüfter,
  Stromabnehmerschuh, Front- und Rücklichter, Zielanzeige.
* **Train:** Führungstriebwagen und Mittelwagen als eigene Objekte und eigene GLBs. Kupplungspunkte
  liegen als Empties (`COUPLER_F`, `COUPLER_R`) exakt auf der Wagenlängsachse. Ein Hilfsskript
  `compose_train.py` setzt beliebige Zugverbände zusammen (z. B. T + M + M + T, gespiegelt).
* Länge und Breite pro Wagen nach Sprite: ca. 125×40 px ≈ 9,4×3,0 m. Die Stildaten liefern zwei Wagenkästen und drei Drehgestell-/Fahrwerks-Sprites als Vorlage. Die Höhe folgt dem Vorbild, skaliert mit
  dem Breitenfaktor des Sprites (siehe `MODELING_GUIDELINES.md`).
* **Tram:** eigenständiges Modell mit denselben Bausteinen (eigene Drehgestelle, Stromabnehmer), nach dem San-Andreas-Sprite.

## 6. Risiken und offene Punkte

| Punkt | Auswirkung | Vorschlag |
|---|---|---|
| Breakdown Truck ohne Spieldaten, APC ohne Fahrzeugdaten | Draufsicht-Treue nicht prüfbar | Breakdown Truck nach Fahrzeugtyp im Stil der Flotte; APC an der zweiten Panzerwanne (`tank_1`) orientieren, Zuordnung als Annahme dokumentiert |
| Sprite-Proportionen sind breiter als reale Fahrzeuge (z. B. Bug 2,17 m statt 1,54 m) | Modelle wirken in Seitenansicht gedrungen | Bewusst so belassen, denn die Draufsicht hat Vorrang; Höhen werden mit dem Breitenfaktor skaliert. Alternative auf Wunsch: Exportoption „realistische Breite“. |
| GTA-1-Schäden im Original nur als Sprite-Deltas | keine 3D-Vorlage | Lage der Original-Deltas (`*_alldeltas.png`) bestimmt die Schadenszonen |
| `bpy`-Wheel 5.x | Renderer nur CPU (Workbench/EEVEE ohne GPU) | Workbench reicht für den Flat-Shading-Look und für Vorschauen |
