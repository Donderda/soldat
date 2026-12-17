# Schadenssystem

## Stufen

| Stufe | Name | Geometrie | Material |
|---|---|---|---|
| DMG0 | Intakt | Grundmodell | Lack, Glas, Lichter intakt |
| DMG1 | Leicht beschädigt | flache Dellen in 1–2 Zonen, Stoßfänger verschoben | Kratzer und Lackabplatzer (Vertex-Color-Maske), ein Scheinwerfer zerbrochen |
| DMG2 | Stark beschädigt | tiefe Dellen in 3–4 Zonen, Front oder Heck gestaucht, Stoßfänger hängend oder fehlend, Motorhaube verbogen | Windschutzscheibe gesprungen, Seitenscheiben fehlen teilweise, Ruß an Front und Motorhaube |
| DMG3 | Wrack | Dach eingedrückt, Karosserie verzogen, Türen/Haube/Stoßfänger fehlen, Räder als Felgen oder schief | ausgebrannt: einheitliches Ruß- und Rostmaterial, keine Scheiben, Lichter dunkel |

## Schadenszonen

Angelehnt an das Original, das Schäden als Sprite-Deltas an festen Stellen zeigt (lokale Vorlage: `references/<stadt>/c<n>_m<typ>_alldeltas.png`):

`FL` vorne links · `FR` vorne rechts · `RL` hinten links · `RR` hinten rechts · `WS` Windschutzscheibe · `ROOF` Dach (nur DMG3)

Jede Zone ist im Spec-File als Bereich im Grundriss definiert. Der Generator verformt nur die Vertices dieser Zone.

## Technische Umsetzung

* **Separate Geometrievarianten** je Stufe in eigenen Collections (`<id>__DMG0..3`). In der `.blend` tragen Objekte der Stufen 1–3 das Suffix `__DMG<n>`; im GLB heißen sie wieder wie in DMG0. Die Stufen DMG1–DMG3 werden **deterministisch** aus DMG0 erzeugt: fester Seed pro Fahrzeug, reproduzierbar.
  * Dellen: Vertex-Verschiebung nach innen mit Abfall zum Zonenrand; zusätzliche Schnitte nur dort, wo nötig, um das Budget zu halten.
  * Stauchung: Front- oder Heckstationen werden in Längsrichtung zusammengeschoben.
  * Lose Teile (Stoßfänger, Haube, Türen) sind eigene Objekte. Sie werden verschoben, gekippt oder entfernt.
* **Shape Keys** werden nicht verwendet: Vorschaubilder und Engines brauchen fertige Stufen, und Morph Targets vergrößern jedes GLB.
* **Materialien**: Schäden sind **Materialwechsel pro Fläche** über die Materialrolle: Lack → `paint_scratched` (Kratzer), `soot` (Ruß), `burnt`/`rust` (ausgebrannt); Glas → `glass_cracked` / `glass_hole`; Leuchte → `light_broken` / `light_off`. So sehen Schäden in jedem Renderer gleich aus (auch Workbench und Engines ohne Vertex-Color-Unterstützung). Lackabhängige Schadensmaterialien (`paint_scratched`) werden mit den Farbvarianten mitgeführt; Ruß, Rost und Brand sind farbunabhängig.
* **Umsetzung im Code:** `blender/generators/damage.py` – `damage_road()` (4 Stufen) und `damage_rail()` (3 Stufen). Zonen: Ecken FL/FR/RL/RR aus dem Grundriss, Windschutzscheibe und Kabine aus `spec.json` (`zones`).
* **Export**: eine GLB-Datei pro Stufe (`<id>.glb`, `<id>_dmg1.glb` … `<id>_dmg3.glb`).

## Sonderfälle

| Fahrzeugart | Stufen | Besonderheiten |
|---|---|---|
| Pkw, Transporter, Lkw, Busse, Einsatzfahrzeuge | 4 | Standard |
| Sattelzug | 4 (Zugmaschine), 3 (Auflieger) | Auflieger: Dellen, aufgerissene Plane bzw. Tank, ausgebrannt |
| Panzer | 4 | Ketten- und Turmschäden, ausgebrannte Wanne, Rohr verbogen |
| Motorräder | 4 | DMG1 Kratzer/Spiegel weg; DMG2 Lenker verbogen, Verkleidung gebrochen, Scheinwerfer fehlt; DMG3 Gabel verbogen, Vorderrad schief oder fehlend, ausgebrannt |
| Model Car | 2 | intakt und zerstört |
| Zug, Tram | 3 (intakt, beschädigt, ausgebrannt) | Wagen einzeln; Fenster zersplittert, Türen eingedrückt, Ruß |
| Boot | 3 | Rumpfdellen, Windschutz fehlt, ausgebrannt |
| Hubschrauber | 3 | Rotorblätter abgebrochen, Heckausleger geknickt, ausgebrannt |
