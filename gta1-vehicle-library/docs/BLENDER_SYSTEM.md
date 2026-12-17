# Blender-Grundsystem

Alle Modelle entstehen vollständig per Skript aus einem **Spec** (`vehicles/<kategorie>/<id>/spec.json`).
Der Spec beschreibt, *was* gebaut wird; die Generatoren unter `blender/` bestimmen, *wie*. Manuelle Nacharbeit
in Blender wird nicht gespeichert, sondern als Änderung am Spec oder am Generator festgehalten.

## Ablauf eines Builds

```
spec.json ─┬─ body.py        Loft über Stationen, Umriss aus data/sprite_metrics.json
           ├─ assemble.py    Teile, Leuchten (Einzelobjekte), Räder           (Straße)
           ├─ rail.py        Türen, Kupplungen, Drehgestelle, Radsätze         (Schiene)
           ├─ damage.py      DMG1…DMG3 als Kopien mit Verformung + Materialwechsel
           ├─ variants.py    Original-Umfärbungen, Stadtlackierungen, Lichtzustände
           └─ build_vehicle.py → .blend · GLB je Stufe · FBX · Vorschauen · QS · stats.json · README.md
```

## Koordinaten

Der Spec arbeitet im **Sprite-Grundriss** des Referenzbilds (Front rechts): `x` = 0 (Heck) … L (Front),
`y` = 0 (linke Fahrzeugseite) … W (rechte Seite), jeweils in Sprite-Pixeln (Pixelkanten). Höhen `z` sind
Meter über Fahrbahn bzw. Schienenoberkante. 1 px = 0,075 m. Blender: Front −Y, links +X, oben +Z.

## Spec-Felder

| Feld | Bedeutung |
|---|---|
| `id`, `category`, `class` | Katalog-ID, Ablageordner, Fahrzeugklasse |
| `ref`, `ref_city` | Referenz-Sprite (z. B. `c1_m0`, `liberty-city`) für Umriss, Farbmessung und Draufsicht-QS |
| `real` | reales Vorbild und Maße (Höhenbezug) |
| `seed` | Startwert der Schadensgenerierung |
| `body.zt`, `zs`, `zb` | Höhe der Dachlinie, der Schulter und der Unterkante als Stützpunkte `[[x, z], …]` |
| `body.wt` | Breite der Oberseite relativ zur Karosseriebreite (Kabine schmaler als Haube) |
| `body.upper` | alternativ: festes Dachprofil `[[Anteil von w, z], …]` (Schiene) |
| `body.upper_dz` | Absenkung des Dachprofils entlang x (z. B. Führerstandsfront) |
| `body.side_breaks_z` | zusätzliche Höhenteilungen der Seitenwand (Fensterbänder) |
| `body.outline_fix` | Spalten des Umrisses ersetzen (z. B. Spiegel, die im Sprite die Breite vergrößern) |
| `body.max_gap`, `outline_tol`, `extra_stations`, `extra_breaks_px`, `bottom_inset` | Feinsteuerung der Stationen und Teilungen |
| `defaults` | Rolle für Oberseite, Seite, Front, Heck, Boden, wenn keine Zone greift |
| `topmap` | Farbzonen von oben: `[x0, x1, y0, y1, rolle]`, spätere Einträge überschreiben frühere |
| `sidemap` | Seitenzonen: `[x0, x1, z0, z1, rolle]` (Fenster, Zierstreifen) |
| `frontmap`, `rearmap` | Zonen auf Front-/Heckflächen: `[y0, y1, z0, z1, rolle]` |
| `parts` | Quader-Teile `{name, x, y, z, mat, top_mat, taper, mirror}` – Stoßfänger, Hutze, Spiegel, Dachaufbauten |
| `lights` | Leuchten `{name, kind, x, y, z, mirror}`; `kind` ∈ head, tail, brake, indicator, reverse, marker, beacon_* |
| `wheels` | `{front_x, rear_x, radius, width, y_inset, sides, rim}` |
| `zones` | Schadenszonen: `windscreen`, `cabin` (x-Bereiche), `roof_base` (Höhe) |
| `doors`, `couplers`, `bogies` | Schiene: Türen `{x, z, glass_from}`, Kupplungen `{end, x, z}`, Drehgestelle `{front_x, rear_x, gauge, wheelbase, wheel_radius, …}` |
| `cars` | Schiene: mehrere Wagen in einem Spec (z. B. `lead`, `middle`); gemeinsame Felder werden vererbt |
| `palette` | gemessene Zonenfarben je Rolle (sRGB-Hex) |
| `liveries` | gemessene Grundfarben in anderen Städten (z. B. `san_andreas`, `vice_city`) |

## Materialrollen

Jede Fläche trägt eine **Rolle** (z. B. `paint`, `stripe`, `glass`, `trim`, `light_head`). Rollen werden zu Materialen
`M_<rolle>` (Standardfarbe) bzw. `M_<id>_<rolle>` (fahrzeugspezifisch gemessen). Schäden und Varianten arbeiten über
die Rolle, nicht über Materialnamen. Standardfarben: `blender/materials/library.py`.

## Objekte und Hierarchie (GLB)

```
<einheit>                         Wurzel-Empty (Ursprung Bodenmitte)
├── <einheit>__body               Karosserie inkl. Scheibenzonen
├── <einheit>__part_<name>        lose Teile
├── <einheit>__light_<name>       Leuchten (Einzelobjekte) → <einheit>__LIGHTSRC_<name> (Empty, Abstrahlrichtung)
├── <einheit>__wheel_FL|FR|RL|RR  Räder, Ursprung Nabe, Custom Property steerable
├── <einheit>__door_L1 …          Türen (Schiene)
├── <einheit>__coupler_F|R        Kupplungen → <einheit>__COUPLER_F|R (Kupplungspunkt)
└── <einheit>__bogie_F|R          Drehgestelle, Ursprung Drehpunkt → <einheit>__wheelset_F1 … (Radsätze)
```

## Neues Fahrzeug anlegen

1. `vehicles/<kategorie>/<id>/spec.json` anlegen (Vorlage: ein Prototyp derselben Klasse).
2. Zonen am Sprite festlegen (Raster: `references/<stadt>/<ref>.png`, lokal).
3. `python3 tools/measure_palette.py vehicles/<kategorie>/<id>/spec.json` – misst Farben und Stadtlackierungen.
4. `python3 blender/scripts/build_vehicle.py <id>` – baut alles und schreibt die QS-Werte.
5. Vergleichsblatt `exports/previews/compare/<id>_compare.png` (lokal) prüfen, `python3 -m pytest -q tests`.
