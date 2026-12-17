# Train (`train`)

* **Kategorie:** Schienenfahrzeug (elektrischer Triebzug, U-/Hochbahn) · **Städte (GTA 1):** Liberty City T, Vice City T
* **Reales Vorbild:** NYC-Subway- bzw. Miami-Metrorail-artiger Triebwagen (Q6 nennt EMD F40PH – passt nicht zum Sprite) (*umstritten*)
* **Draufsicht-Referenz:** c1_m11, c3_m11, c1_train_0, c1_train_1, c1_train_2, c1_train_3, c1_train_4 (Original-Stildatei, nur lokal, nicht im Repository)
* **Polygonbudget (Katalog):** 1.000–2.500 (Triebwagen) / 500–1.500 (Wagen)

Zug aus Triebwagen (lead) und Mittelwagen (middle). Wagen einzeln exportierbar und über compose_train.py zu Verbänden kombinierbar.

## Dateien

* Blender: `train.blend` (Collections `VEH_train` → je Einheit `<einheit>__DMG0 … DMG2`)
* Spec (Quelle aller Maße, Zonen und Farben): `spec.json`
* GLB `train_lead`: `exports/glb/train/train_lead.glb`, `exports/glb/train/train_lead_dmg1.glb`, `exports/glb/train/train_lead_dmg2.glb`; FBX: `exports/fbx/train/train_lead.fbx`
* GLB `train_middle`: `exports/glb/train/train_middle.glb`, `exports/glb/train/train_middle_dmg1.glb`, `exports/glb/train/train_middle_dmg2.glb`; FBX: `exports/fbx/train/train_middle.fbx`

## Kennzahlen

| Einheit | Stufe | Objekte | Dreiecke gesamt | ohne Räder/Fahrwerk | Draufsicht IoU | ΔE (Mittel) |
|---|---|---|---|---|---|---|
| train_lead | DMG0 | 23 | 2006 | 1278 | 0.9918 | 8.43 |
| train_lead | DMG1 | 23 | 2006 | 1278 |  |  |
| train_lead | DMG2 | 19 | 1934 | 1206 |  |  |
| train_middle | DMG0 | 26 | 2086 | 1358 | 0.9992 | 8.68 |
| train_middle | DMG1 | 26 | 2086 | 1358 |  |  |
| train_middle | DMG2 | 24 | 2038 | 1310 |  |  |

QS-Grenzen: IoU ≥ 0.92, ΔE-Mittel ≤ 15.0 (Raster 16×8, Flat-Licht, Sprite-Maßstab 1:1).

## Varianten

Farbvarianten als `KHR_materials_variants` in jeder GLB-Datei:

* `paint_original`
* `livery_vice_city`
* `lights_on` (Leuchten mit Emission)
* `all_lights_on` (Leuchten mit Emission)

`paint_<stadt>_rNN` = Original-Umfärbung NN aus der Stildatei der Stadt (HLS-Verschiebung); `livery_<stadt>` = abweichende Stadtlackierung, an deren Sprite gemessen.

## Objekte (DMG0)

**train_lead:** `body` (974), `part_ac_1` (12), `part_ac_2` (12), `part_vent` (12), `part_gangway_R` (12), `door_L1` (24), `door_R1` (24), `door_L2` (24), `door_R2` (24), `door_L3` (24), `door_R3` (24), `light_head_L` (12), `light_head_R` (12), `light_tail_L` (12), `light_tail_R` (12), `coupler_F` (32), `coupler_R` (32), `bogie_F` (84), `wheelset_F1` (140), `wheelset_F2` (140), `bogie_R` (84), `wheelset_R1` (140), `wheelset_R2` (140)

**train_middle:** `body` (1018), `part_ac_1` (12), `part_ac_2` (12), `part_ac_3` (12), `part_rib_1a` (12), `part_rib_1b` (12), `part_rib_1c` (12), `part_rib_2a` (12), `part_rib_2b` (12), `part_rib_2c` (12), `part_gangway_R` (12), `part_gangway_F` (12), `door_L1` (24), `door_R1` (24), `door_L2` (24), `door_R2` (24), `door_L3` (24), `door_R3` (24), `coupler_F` (32), `coupler_R` (32), `bogie_F` (84), `wheelset_F1` (140), `wheelset_F2` (140), `bogie_R` (84), `wheelset_R1` (140), `wheelset_R2` (140)

## Vorschau

![train_lead Schadensstufen](../../../exports/previews/train/train_lead/overview_damage.png)

![train_lead Farbvarianten](../../../exports/previews/train/train_lead/overview_colors.png)

![train_middle Schadensstufen](../../../exports/previews/train/train_middle/overview_damage.png)

![train_middle Farbvarianten](../../../exports/previews/train/train_middle/overview_colors.png)

![Zugverband LMML](../../../exports/previews/train/consist_LMML_iso.png)

## Herkunft

Eigenständige Rekonstruktion: Geometrie, Zonen und Farben sind im Spec von Hand festgelegt und mit `blender/` erzeugt. Aus dem Original-Sprite werden nur Umriss (Breite je Spalte) und mittlere Zonenfarben gemessen; keine Pixel, Texturen oder Modelle des Spiels werden übernommen (siehe `docs/LICENSES.md`).
