# Lizenzen und Rechtliches

## Eigene Inhalte

Alle 3D-Modelle, Texturen, Skripte und Dokumente dieses Projekts sind **eigenständige Neuerstellungen**.
Die Lizenz des Projekts ist noch festzulegen (Vorschlag: Code MIT, Modelle CC BY 4.0).

Hinweis zu Blender: Skripte, die `bpy` importieren, gelten nach Auffassung der Blender Foundation als
GPL-gebunden, sobald sie weitergegeben werden. Die **erzeugten** Modelle und Bilder sind davon nicht betroffen.

## Originalspiel (Referenz, nicht im Repository)

| Material | Rechteinhaber | Verwendung hier |
|---|---|---|
| Fahrzeug-Sprites (Draufsichten) aus GTA 1 | © 1997 DMA Design / Rockstar Games (Take-Two) | **nur lokale Referenz**, per `tools/fetch_references.py` heruntergeladen, durch `references/.gitignore` vom Einchecken ausgeschlossen |
| Spieltexte (`ENGLISH.FXT`) | © DMA Design / Rockstar Games | nur Fahrzeugnamen und Typ-IDs als Fakten zitiert |
| Fahrzeugnamen (Beast GTS, Counthash …) | Rockstar Games | als Bezeichner und zur Zuordnung |

GTA 1 wurde 2002 von Rockstar kostenlos zum Download angeboten. Daraus folgt **kein** Recht, Grafiken oder
Modelle weiterzugeben. Deshalb werden keine Originalpixel in Texturen übernommen, und Vergleichsbilder
mit Originalsprites (`exports/previews/compare/`) bleiben lokal.

## Reale Fahrzeuge

Die Modelle zeigen keine Herstellerlogos, Markennamen oder geschützten Embleme. Reale Vorbilder werden nur
textlich genannt (`REAL_VEHICLE_REFERENCES.md`). Referenzfotos werden verlinkt, nicht abgelegt.

## Externe Quellen und Werkzeuge

| Quelle / Werkzeug | Lizenz / Status | Nutzung |
|---|---|---|
| bramus/gta-js-resources (GitHub) | Sammlung von Fan-Dokumenten, keine Lizenzangabe | Lesen von FXT-Dump, Community-Referenz 1997 und Area-GTA-Seite; Download der Draufsichten nur lokal |
| VBGAMER45/gta1-webedition (GitHub) | siehe Repository | nur Fakten (Fahrzeugtypen je Stadtstil) |
| IGCD.net, GTA Wiki (Fandom), GTAForums | jeweilige Nutzungsbedingungen | nur Fakten (Vorbildzuordnungen), verlinkt |
| Blender / bpy | GPL-2.0-or-later | Modellierung, Export, Rendering |
| Pillow | MIT-CMU (HPND) | Sprite-Vermessung, Vergleichsblätter |

Jedes weitere externe Asset wird vor der Verwendung hier eingetragen.
