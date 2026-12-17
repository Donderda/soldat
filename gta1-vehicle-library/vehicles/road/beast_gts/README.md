# Beast GTS (`beast_gts`)

* **Kategorie:** Sportwagen · **Städte (GTA 1):** Liberty City T, San Andreas T
* **Reales Vorbild:** Dodge Viper GTS (*wahrscheinlich*)
* **Draufsicht-Referenz:** c1_m0, c2_m53 (Original-Stildatei, nur lokal, nicht im Repository)
* **Polygonbudget (Katalog):** 500–1.200

Langgestreckte Haube mit Hutze, Doppel-Rennstreifen über die ganze Länge, kurzes Fließheck mit großer Heckscheibe.

## Dateien

* Blender: `beast_gts.blend` (Collections `VEH_beast_gts` → je Einheit `<einheit>__DMG0 … DMG3`)
* Spec (Quelle aller Maße, Zonen und Farben): `spec.json`
* GLB `beast_gts`: `exports/glb/beast_gts/beast_gts.glb`, `exports/glb/beast_gts/beast_gts_dmg1.glb`, `exports/glb/beast_gts/beast_gts_dmg2.glb`, `exports/glb/beast_gts/beast_gts_dmg3.glb`; FBX: `exports/fbx/beast_gts/beast_gts.fbx`

## Kennzahlen

| Einheit | Stufe | Objekte | Dreiecke gesamt | ohne Räder/Fahrwerk | Draufsicht IoU | ΔE (Mittel) |
|---|---|---|---|---|---|---|
| beast_gts | DMG0 | 22 | 1236 | 996 | 0.9905 | 13.6 |
| beast_gts | DMG1 | 22 | 1236 | 996 |  |  |
| beast_gts | DMG2 | 21 | 1224 | 984 |  |  |
| beast_gts | DMG3 | 13 | 1128 | 888 |  |  |

QS-Grenzen: IoU ≥ 0.92, ΔE-Mittel ≤ 15.0 (Raster 16×8, Flat-Licht, Sprite-Maßstab 1:1).

## Varianten

Farbvarianten als `KHR_materials_variants` in jeder GLB-Datei:

* `paint_original`
* `livery_san_andreas`
* `paint_liberty_city_r00`
* `paint_liberty_city_r01`
* `paint_liberty_city_r02`
* `paint_liberty_city_r03`
* `paint_liberty_city_r04`
* `paint_liberty_city_r06`
* `paint_liberty_city_r07`
* `paint_liberty_city_r08`
* `paint_liberty_city_r09`
* `paint_liberty_city_r10`
* `paint_san_andreas_r00`
* `paint_san_andreas_r01`
* `paint_san_andreas_r02`
* `paint_san_andreas_r03`
* `paint_san_andreas_r04`
* `paint_san_andreas_r05`
* `paint_san_andreas_r06`
* `paint_san_andreas_r07`
* `paint_san_andreas_r08`
* `paint_san_andreas_r09`
* `paint_san_andreas_r10`
* `paint_san_andreas_r11`
* `lights_on` (Leuchten mit Emission)
* `all_lights_on` (Leuchten mit Emission)

`paint_<stadt>_rNN` = Original-Umfärbung NN aus der Stildatei der Stadt (HLS-Verschiebung); `livery_<stadt>` = abweichende Stadtlackierung, an deren Sprite gemessen.

## Objekte (DMG0)

**beast_gts:** `body` (792), `part_bumper_F` (12), `part_bumper_R` (12), `part_scoop` (12), `part_mirror_L` (12), `part_mirror_R` (12), `light_head_L` (12), `light_head_R` (12), `light_ind_F_L` (12), `light_ind_F_R` (12), `light_tail_L` (12), `light_tail_R` (12), `light_brake_L` (12), `light_brake_R` (12), `light_ind_R_L` (12), `light_ind_R_R` (12), `light_reverse_L` (12), `light_reverse_R` (12), `wheel_FL` (60), `wheel_FR` (60), `wheel_RL` (60), `wheel_RR` (60)

## Vorschau

![beast_gts Schadensstufen](../../../exports/previews/beast_gts/overview_damage.png)

![beast_gts Farbvarianten](../../../exports/previews/beast_gts/overview_colors.png)

## Herkunft

Eigenständige Rekonstruktion: Geometrie, Zonen und Farben sind im Spec von Hand festgelegt und mit `blender/` erzeugt. Aus dem Original-Sprite werden nur Umriss (Breite je Spalte) und mittlere Zonenfarben gemessen; keine Pixel, Texturen oder Modelle des Spiels werden übernommen (siehe `docs/LICENSES.md`).
