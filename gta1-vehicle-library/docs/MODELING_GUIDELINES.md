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

## Benennung

```
Collection  VEH_<id>                     z. B. VEH_beast_gts
  Collection  <id>__DMG0 .. <id>__DMG3   Schadensstufen (0 = intakt)
    Objekt    <id>__body                 Karosserie
    Objekt    <id>__glass                Scheiben
    Objekt    <id>__lights               Lichtflächen
    Objekt    <id>__wheel_FL|FR|RL|RR    Räder (Bikes: wheel_F, wheel_R)
    Objekt    <id>__part_<name>          lose Teile (bumper_F, door_L, ladder, turret …)
  Empties     <id>__COUPLER_F|R, <id>__SEAT, <id>__EXHAUST …
Material    M_<name>                     gemeinsame Bibliothek, z. B. M_paint_primary, M_glass
```

IDs sind `snake_case` und entsprechen `data/vehicles.json`.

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

Richtwerte, keine Grenzen: Wiedererkennbarkeit geht vor. Überschreitungen werden in der Modelldokumentation begründet.

## Qualitätskriterien

1. Draufsicht-IoU ≥ 0,92 gegenüber dem Sprite (sofern vorhanden).
2. Farbzonen-ΔE ≤ 12 (wird an den Prototypen kalibriert).
3. Keine nicht-mannigfaltigen Kanten in geschlossenen Karosserieteilen, keine doppelten Vertices, Normalen nach außen.
4. Alle Objekte mit Flat Shading, ohne Modifier im Export.
5. GLB lädt fehlerfrei (glTF-Validator) und hat die richtige Ausrichtung.
