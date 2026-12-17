# Portsmouth (`portsmouth`)

* **Kategorie:** Limousine (Stufenheck) · **Städte (GTA 1):** Liberty City T, San Andreas T
* **Reales Vorbild:** Ford Crown Victoria (Q2); Name verweist auf Plymouth (*vermutet*)
* **Draufsicht-Referenz:** c1_m58, c2_m58 (Original-Stildatei, nur lokal, nicht im Repository)
* **Polygonbudget (Katalog):** 500–1.200

Klassische Stufenhecklimousine: langer Kofferraum, kurzes Dach mit heller Dachfläche, lange Haube mit Mittelfalz.

## Dateien

* Blender: `portsmouth.blend` (Collections `VEH_portsmouth` → je Einheit `<einheit>__DMG0 … DMG3`)
* Spec (Quelle aller Maße, Zonen und Farben): `spec.json`
* GLB `portsmouth`: `exports/glb/portsmouth/portsmouth.glb`, `exports/glb/portsmouth/portsmouth_dmg1.glb`, `exports/glb/portsmouth/portsmouth_dmg2.glb`, `exports/glb/portsmouth/portsmouth_dmg3.glb`; FBX: `exports/fbx/portsmouth/portsmouth.fbx`

## Kennzahlen

| Einheit | Stufe | Objekte | Dreiecke gesamt | ohne Räder/Fahrwerk | Draufsicht IoU | ΔE (Mittel) |
|---|---|---|---|---|---|---|
| portsmouth | DMG0 | 22 | 1032 | 792 | 0.997 | 9.23 |
| portsmouth | DMG1 | 22 | 1032 | 792 |  |  |
| portsmouth | DMG2 | 21 | 1020 | 780 |  |  |
| portsmouth | DMG3 | 13 | 924 | 684 |  |  |

QS-Grenzen: IoU ≥ 0.92, ΔE-Mittel ≤ 15.0 (Raster 16×8, Flat-Licht, Sprite-Maßstab 1:1).

## Varianten

Farbvarianten als `KHR_materials_variants` in jeder GLB-Datei:

* `paint_original`
* `livery_san_andreas`
* `paint_liberty_city_r00`
* `paint_liberty_city_r01`
* `paint_liberty_city_r02`
* `paint_liberty_city_r03`
* `paint_liberty_city_r05`
* `paint_liberty_city_r06`
* `paint_liberty_city_r07`
* `paint_liberty_city_r10`
* `paint_san_andreas_r00`
* `paint_san_andreas_r01`
* `paint_san_andreas_r02`
* `paint_san_andreas_r03`
* `paint_san_andreas_r05`
* `paint_san_andreas_r06`
* `paint_san_andreas_r07`
* `paint_san_andreas_r10`
* `lights_on` (Leuchten mit Emission)
* `all_lights_on` (Leuchten mit Emission)

`paint_<stadt>_rNN` = Original-Umfärbung NN aus der Stildatei der Stadt (HLS-Verschiebung); `livery_<stadt>` = abweichende Stadtlackierung, an deren Sprite gemessen.

## Objekte (DMG0)

**portsmouth:** `body` (588), `part_bumper_F` (12), `part_bumper_R` (12), `part_grille` (12), `part_mirror_L` (12), `part_mirror_R` (12), `light_head_L` (12), `light_head_R` (12), `light_ind_F_L` (12), `light_ind_F_R` (12), `light_tail_L` (12), `light_tail_R` (12), `light_brake_L` (12), `light_brake_R` (12), `light_ind_R_L` (12), `light_ind_R_R` (12), `light_reverse_L` (12), `light_reverse_R` (12), `wheel_FL` (60), `wheel_FR` (60), `wheel_RL` (60), `wheel_RR` (60)

## Vorschau

![portsmouth Schadensstufen](../../../exports/previews/portsmouth/overview_damage.png)

![portsmouth Farbvarianten](../../../exports/previews/portsmouth/overview_colors.png)

## Herkunft

Eigenständige Rekonstruktion: Geometrie, Zonen und Farben sind im Spec von Hand festgelegt und mit `blender/` erzeugt. Aus dem Original-Sprite werden nur Umriss (Breite je Spalte) und mittlere Zonenfarben gemessen; keine Pixel, Texturen oder Modelle des Spiels werden übernommen (siehe `docs/LICENSES.md`).
