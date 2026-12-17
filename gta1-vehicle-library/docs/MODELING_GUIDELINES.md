# Modellierungsrichtlinien

## Stil

* GTA-1/früher PS1-Look: kantig, wenige große Flächen, **Flat Shading** (keine Smooth-Normalen, kein Auto Smooth, keine Subdivision, keine Bevel-Modifier).
* Rundungen werden mit Fasen angedeutet: höchstens 1–2 Segmente pro Rundung, Räder 6–8 Seiten (Zweiräder 8, Lkw-Zwillingsreifen 6).
* Silhouette vor Detail: Was von oben oder schräg oben nicht sichtbar ist, wird weggelassen.
* Materialien: nur Base Color (Palette oder kleine handgemalte Detailtextur) und optional Emission für Lichter. Keine PBR-Maps, kein Metallic, Roughness = 1.
* Texturen: höchstens 128×128 px pro Fahrzeug-Atlas, Filterung `Closest` (pixelig). Eigene Gestaltung, keine Originalpixel.

## Maßstab und Proportionen

* Einheit: Meter. **1 Sprite-Pixel = 0,075 m.** Ein 64-px-Pkw ist damit 4,80 m lang.
* Länge und Breite kommen **aus dem Sprite** (`data/sprite_metrics.json`), nicht aus dem realen Vorbild.
* Höhen kommen aus dem realen Vorbild, skaliert mit dem **Längenfaktor** `k = Spritelänge_m / reale Länge_m` (begrenzt auf 0,8 ≤ k ≤ 1,25). So bleibt das Seitenprofil proportional; die in GTA 1 übertriebene Breite fließt nicht in die Höhe ein, weil die Fahrzeuge sonst hochbeinig wirken.
* Raddurchmesser und Radstand werden ebenfalls am Sprite abgelesen; Radhäuser sind in der Draufsicht oft als dunkle Ecken erkennbar.

## Ausrichtung und Ursprung (Blender)

| Eigenschaft | Konvention |
|---|---|
| Hochachse | +Z |
| Fahrtrichtung (Front) | **−Y** in Blender (wird im glTF zu +Z) |
| Rechts (Fahrersicht) | **−X** (links = +X); entspricht glTF: rechts = −X |
| Ursprung | Mitte des Grundrisses auf Bodenhöhe (z = 0 = Reifenaufstandsfläche) |
| Räder | Ursprung in der Nabe, Drehachse lokal X |
| Lenkbare Teile | Ursprung auf der Lenkachse (Vorderräder, Motorradgabel) |
| Schienenfahrzeuge | Ursprung Wagenmitte auf Schienenoberkante; Kupplungs-Empties `COUPLER_F` / `COUPLER_R` |
| Transformationen | angewendet (Scale = 1, Rotation = 0) |

## Lichter

Jede Leuchte ist ein **eigenes Objekt** mit Emissionsmaterial. Engines können sie so einzeln schalten (Abblendlicht, Bremse, Blinker links/rechts). Der Ursprung liegt in der Leuchtenmitte, die lokale −Y-Achse zeigt in Abstrahlrichtung.

| Objekt | Material | Farbe | Fahrzeuge |
|---|---|---|---|
| `<id>__light_head_L/R` | `M_light_head` | warmweiß | alle Straßenfahrzeuge, Boote |
| `<id>__light_ind_FL/FR/RL/RR` | `M_light_indicator` | orange | Pkw, Transporter, Lkw, Busse, Motorräder |
| `<id>__light_tail_L/R` | `M_light_tail` | dunkelrot | alle Straßenfahrzeuge |
| `<id>__light_brake_L/R` | `M_light_brake` | hellrot | alle Straßenfahrzeuge |
| `<id>__light_reverse_L/R` | `M_light_reverse` | weiß | Pkw, Transporter |
| `<id>__light_beacon_<n>` | `M_light_beacon_blue` / `_red` / `_amber` | Blau, Rot, Gelb | Polizei, Feuerwehr, Krankenwagen, Abschleppwagen |
| `<id>__light_marker_<n>` | `M_light_marker` | orange | Lkw, Busse (Umrissleuchten) |
| `<id>__light_head_F` / `__light_tail_R` | wie oben | weiß / rot | Züge und Tram (Spitzen- und Schlusslicht an beiden Enden) |
| `<id>__light_nav_L/R`, `__light_strobe` | `M_light_nav_red/green`, `M_light_strobe` | rot, grün, weiß | Hubschrauber, Boote |

* **Position:** Lage und Größe der Scheinwerfer, Rückleuchten und Lichtbalken werden am Sprite abgelesen, sofern sie dort sichtbar sind. Blinker, Rückfahr- und Umrissleuchten gibt es im Original nicht. Sie werden klein und an der realen Vorbildposition ergänzt, damit sie die Draufsicht nicht verändern.
* **Zustände:** Standard ist „aus“ (nur Grundfarbe, wie im Sprite). Die eingeschalteten Materialien `M_<leuchte>_on` haben Emission. Im GLB stehen sie als Materialvarianten bereit: `lights_on` (Scheinwerfer, Rück- und Umrissleuchten), `all_lights_on` (zusätzlich Bremse, Blinker, Rückfahrlicht), `beacons_on` (Rundumleuchten). Einzelne Leuchten schaltet eine Engine direkt am jeweiligen Objekt.
* **Schaden:** DMG1 zerstört einen Scheinwerfer (`M_light_broken`). Ab DMG2 sind die Leuchten einer Seite zerstört. Bei DMG3 fehlen alle Leuchten oder sind dunkel.
* Zusätzlich setzt der Generator Empties `<id>__LIGHTSRC_<name>` als Ansatzpunkte für echte Lichtquellen in der Engine.

## Benennung

```
Collection  VEH_<id>                     z. B. VEH_beast_gts
  Collection  <id>__DMG0 .. <id>__DMG3   Schadensstufen (0 = intakt)
    Objekt    <id>__body                 Karosserie
    Objekt    <id>__light_<funktion>_<seite>  einzelne Leuchten (siehe „Lichter“)
    Objekt    <id>__wheel_FL|FR|RL|RR    Räder (Bikes: wheel_F, wheel_R)
    Objekt    <id>__part_<name>          lose Teile (bumper_F, door_L, ladder, turret …)
  Empties     <id>__COUPLER_F|R, <id>__SEAT, <id>__EXHAUST …
Material    M_<name>                     gemeinsame Bibliothek, z. B. M_paint_primary, M_glass
```

IDs sind `snake_case` und entsprechen `data/vehicles.json`.

## Scheiben

Scheiben sind **Farbzonen der Karosserie** (Rolle `glass`, `glass_light`), kein eigenes Objekt. Die Karosserie bleibt so ein geschlossenes Mesh, und die Scheiben liegen exakt dort, wo sie im Sprite sind. Bei Schienenfahrzeugen sitzen die Türscheiben im jeweiligen Türobjekt.

## Farben und Varianten

* Zonenfarben werden am Sprite gemessen (Median je Zone, `tools/measure_palette.py`) und im Spec gespeichert; die Original-Pixel selbst werden nicht übernommen.
* Farbvarianten stammen aus den Original-Stildateien: `remap24` = 12 HLS-Verschiebungen je Fahrzeug und Stadt. **Annahme:** Farbton in Grad, Helligkeit und Sättigung in Prozentpunkten (±100). Die Umfärbungen einer Stadt werden auf die Grundfarben **dieser** Stadt angewandt (z. B. Beast GTS: LC blau, SA weinrot).
* Lackabhängige Rollen (`paint*`, `roof*`) werden umgefärbt; Streifen, Glas, Chrom und Leuchten bleiben.

## Polygonbudget (Dreiecke, intakte Stufe, ohne Räder)

| Klasse | Richtwert |
|---|---|
| Kleinwagen | 300–800 |
| Sportwagen, Limousinen, Pickups, Geländewagen | 500–1.200 |
| Transporter, Kastenwagen | 500–1.500 |
| Lkw, Busse, Feuerwehr, Panzer | 700–1.800 |
| Triebwagen / Lok | 1.000–2.500 |
| Personenwagen | 500–1.500 |
| Straßenbahn | 700–1.800 |
| Boote | 300–1.000 |
| Hubschrauber | 500–1.500 |
| Motorräder | 300–800 |

Richtwerte, keine Grenzen: Wiedererkennbarkeit geht vor. Überschreitungen werden im Spec (`budget_note`) und in der Modelldokumentation begründet. Bei Schienenfahrzeugen zählen Drehgestelle und Radsätze wie Räder nicht zum Budget.

## Qualitätskriterien

1. Draufsicht-IoU ≥ 0,92 gegenüber dem Sprite (sofern vorhanden).
2. Farbzonen-ΔE (CIE76, Mittel über ein 16×8-Raster) ≤ 15. An den Prototypen kalibriert: Die Sprites enthalten eingebackene Schattierung, die flache Low-Poly-Farbflächen nicht nachbilden; 9–14 entsprechen sichtbar „gleich“.
3. Keine nicht-mannigfaltigen Kanten in geschlossenen Karosserieteilen, keine doppelten Vertices, Normalen nach außen.
4. Alle Objekte mit Flat Shading, ohne Modifier im Export.
5. GLB lädt fehlerfrei (glTF-Validator) und hat die richtige Ausrichtung.
