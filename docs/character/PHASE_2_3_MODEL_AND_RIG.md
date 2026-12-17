# Phase 2 & 3 – Modellvorbereitung und Rigging

Stand: 2026-12-17 · Blender **4.5.4 LTS** (bpy-Modul, headless) · Basis ausschließlich das Meshy-Modell

## 1. Kurzfassung

| Punkt | Ergebnis |
|---|---|
| Arbeitsdatei | `assets/character/work/Character_LowPoly_v002.blend` (Header `BLENDER-v405`, unkomprimiert, **nicht in Git**) |
| Original | `assets/character/source/Meshy_Character_ORIGINAL.blend` unverändert, sha256 `a22ce7a3…814ed1` vor/nach jedem Lauf geprüft |
| Gerigter Körper | `Body_LOD_3000`, 3196 Tris (3000 + 98 Gelenk-Vertices an Knie/Ellbogen), 1580 Verts, geschlossen, manifold, exakt X-symmetrisch |
| Armature | `Armature`, 22 Bones inkl. `Root`, symmetrisch, Root im Ursprung |
| Skinning | max. 4 Einflüsse/Vertex (Ø 2,12), 0 ungewichtete Vertices, L→R gespiegelt |
| Testposen | 13 Posen automatisch: **4 PASS, 5 WARN, 4 FAIL**, 0 Strukturfehler |
| Bereit für GTA-Rekonstruktion? | **Ja für Gehen/Laufen** (Stride/Run-Posen WARN nur an der Hüftnaht). Nicht für extreme Posen ohne Nacharbeit (siehe 9.). |

## 2. Blender-Version

Die Meshy-Datei hat einen 4.4-Header, die Phase-1-Datei v001 wurde mit bpy 5.3 geschrieben (neuer `BLENDER17-01`-Header + zstd), die Blender 4.4 **nicht öffnen kann**. Deshalb wird v002 mit **Blender 4.5.4 LTS** erzeugt: klassischer `v405`-Header, ohne Kompression. Öffnen mit Blender ≥ 4.5 empfohlen; 4.4 lädt v405-Dateien mit Versionswarnung (nicht in jedem Fall verlustfrei, daher nicht garantiert).

## 3. Pipeline (reproduzierbar)

```bash
PY=<python mit bpy 4.5>   # z. B. pip install bpy==4.5.* numpy pillow  (Python 3.11)
$PY tools/blender/prepare_character.py --input assets/character/work/Character_LowPoly_v001.blend \
    --original assets/character/source/Meshy_Character_ORIGINAL.blend \
    --output assets/character/work/stages/v002_stage1_prepared.blend \
    --report docs/character/phase23/prepare_report.json
$PY tools/blender/create_rig.py --input assets/character/work/stages/v002_stage1_prepared.blend \
    --output assets/character/work/Character_LowPoly_v002.blend \
    --report docs/character/phase23/rig_report.json --overwrite
$PY tools/blender/validate_rig.py --input assets/character/work/Character_LowPoly_v002.blend \
    --report docs/character/phase23/rig_validation.json
$PY tools/blender/render_rig_tests.py --input assets/character/work/Character_LowPoly_v002.blend \
    --out docs/character/phase23/renders --validation docs/character/phase23/rig_validation.json
```

Alle Skripte überschreiben nichts ohne `--overwrite`, schreiben nie in `source/`, und `prepare_character.py` bricht ab, wenn sich der Hash des Originals oder von v001 ändert.

| Skript | Aufgabe |
|---|---|
| `tools/blender/prepare_character.py` | Collections/Namen, Ursprung auf Boden, sichere Reparaturen, Geometrieprüfung, Landmarken, Kleidungszonen |
| `tools/blender/create_rig.py` | Gelenke aus dem Mesh messen, Armature bauen, Gelenk-Loops, Auto-Weights + Bereinigung |
| `tools/blender/rig_test_poses.py` | Definition der 13 Testposen (gemeinsam für Validierung und Renderings) |
| `tools/blender/validate_rig.py` | Struktur- und Deformationsmetriken je Pose → JSON, Exit 1 bei Strukturfehlern |
| `tools/blender/render_rig_tests.py` | Front/Seite/GTA-Schräg/24-px-Top-Down je Pose, Gelenk-Nahaufnahmen, Kleidungszonen |
| `tools/reference/extract_gta1_peds.py` | GTA1-Ped-Sprites **lokal** nach `assets/reference_private/` extrahieren, nur abgeleitete Indizes ins Repo |

## 4. Dateistruktur v002

```
Scene (30 fps, Einheit m)
├─ REFERENCE   REF_Meshy_Original   (129 708 Verts, ausgeblendet, nur Referenz)
├─ CHARACTER   Body_LOD_3000        (gerigt, sichtbar)
│              Body_LOD_4000 / Body_LOD_1500 / Body_LOD_800  (ungerigt, ausgeblendet)
├─ RIG         Armature             (Body_LOD_3000 ist Kind, Modifier "Armature")
└─ TEST        CAM_GTA_Oblique, CAM_GTA_TopDown, CAM_Front, CAM_Side, LGT_Key, LGT_Fill
```

`Root` ist ein Bone (kein separates Objekt), damit Export-Pipelines die übliche Root-Motion-Konvention vorfinden. Zwischenstand: `assets/character/work/stages/v002_stage1_prepared.blend` (vor dem Rig).

## 5. Änderungen am Modell

Nur an den Arbeitskopien, nie am Original.

1. **Ursprung**: Mesh-Daten um (0, +0.0187, +0.9512) m verschoben → Ursprung am Boden zwischen den Füßen (Sohlen-Mitte in Y). Keine Skalierung, keine Rotation. Alle Objekt-Transforms sind Identität (wird geprüft).
2. **Sichere Reparaturen**: Doppelte Vertices (< 0,01 mm) zusammenführen, degenerierte Flächen auflösen, Normalen nach außen neu berechnen. Ergebnis: 0 Randkanten, 0 non-manifold, 0 Duplikate, Volumen positiv (0,1303 m³), Symmetriefehler 0,0 mm.
3. **Gelenk-Loops**: Je eine horizontale Schnittlinie an Knie (z = 0,472) und Ellbogen (z = 1,212), auf ±12 cm begrenzt (+98 Verts). Keine Subdivision, keine weitere Reduktion.
4. Flat Shading beibehalten (Low-Poly-Look).

**Bekannt, nicht verändert**: 8 Selbstüberschneidungs-Paare im Ruhezustand: hintere Achsel (±0,18; 0,11; 1,37) und Schuhspitze (±0,20; −0,05; 0,09). Sie stammen aus der Meshy-Geometrie und der Reduktion und sind optisch unsichtbar. Sie werden in der Validierung als Basis abgezogen.

## 6. Koordinatensystem

| Achse | Bedeutung |
|---|---|
| +Z | oben |
| −Y | vorne (Blickrichtung des Charakters) |
| +X | **links des Charakters = rechts aus Sicht des Betrachters in der Frontansicht** |
| Ursprung | Boden, zwischen den Füßen |
| Einheit | 1 BU = 1 m, Höhe 1,902 m |

⚠️ **Offene Entscheidung:** Die Vorgabe lautete „+X = rechts aus Sicht des Charakters“. Mit +Z oben und −Y vorne ist das geometrisch nicht möglich, ohne das Modell zu spiegeln. Die rechte Hand liegt bei −X (Standard in Blender, glTF und FBX-Export). Wir gehen davon aus, dass die Sicht des Betrachters gemeint war. `.L`-Bones liegen bei +X, `.R`-Bones bei −X.

## 7. Bone-Hierarchie

```
Root (0,0,0) – non-deform, zeigt nach vorne
└─ Pelvis
   ├─ Spine ─ Chest ─┬─ Neck ─ Head
   │                 ├─ Shoulder.L ─ UpperArm.L ─ LowerArm.L ─ Hand.L
   │                 └─ Shoulder.R ─ UpperArm.R ─ LowerArm.R ─ Hand.R
   ├─ UpperLeg.L ─ LowerLeg.L ─ Foot.L ─ Toe.L
   └─ UpperLeg.R ─ LowerLeg.R ─ Foot.R ─ Toe.R
```

Gemessene Gelenkpositionen (Boden-Frame, m, linke Seite):

| Gelenk | x | y | z |
|---|---|---|---|
| Pelvis | 0 | 0.038 | 0.987 |
| Spine / Chest | 0 | – | 1.157 / 1.337 |
| Neck / Head / Kopfspitze | 0 | 0.089 / 0.039 | 1.582 / 1.662 / 1.902 |
| Schlüsselbein (Shoulder-Kopf) | 0.030 | 0.099 | 1.542 |
| Schulter (UpperArm-Kopf) | 0.254 | 0.091 | 1.462 |
| Ellbogen | 0.289 | 0.102 | 1.212 |
| Handgelenk / Faust | 0.305 / 0.295 | 0.048 / 0.034 | 0.972 / 0.855 |
| Hüfte | 0.100 | 0.038 | 0.987 |
| Knie | 0.133 | 0.042 | 0.472 |
| Sprunggelenk | 0.141 | 0.085 | 0.087 |
| Ballen / Zehenspitze | 0.141 | −0.073 / −0.158 | 0.035 / 0.030 |

Die Gelenke stammen aus Querschnitten des Meshes an Landmarken aus Phase 1 (Kinn, Kragen, Ärmelsaum, Gürtel, Schritt, Knie, Schuhrand) und sind nicht frei gesetzt. Die Knie- und Ellbogen-Achsen liegen 12 mm nach hinten bzw. vorne versetzt, damit sie eine Beugerichtung vorgeben. Bone-Roll: Die Y-Achse jedes Bones zeigt entlang des Bones, Z nach vorne bzw. oben. Die rechte Seite entsteht durch `armature.symmetrize`.

## 8. Ruhepose

**Entscheidung: Die Originalhaltung ist die Ruhepose** (Arme ca. 6° abgespreizt, Beine leicht gespreizt). Begründung:

- Eine echte A-Pose als Rest Pose müsste die Geometrie in die neue Haltung umrechnen. Das backt LBS-Verformungen dauerhaft in das Mesh und widerspricht „keine destruktiven Änderungen“.
- Die Originalhaltung bleibt so jederzeit exakt reproduzierbar (Pose `00_rest` = Identität, gemessen 0 Abweichung).
- Für GTA-Top-Down-Animationen bewegen sich die Arme meist nahe am Körper. Die Ausgangshaltung liegt also nahe am Arbeitsbereich.

Eine A-Pose kann bei Bedarf als *Pose* (nicht als Rest Pose) hinzugefügt werden.

## 9. Gewichtungskonzept

1. Blender Auto-Weights (Heat) als Basis.
2. Seitentrennung: Vertices mit |x| > 5 mm verlieren alle Gegenseiten-Bones.
3. Starre Zonen: Faust → nur `Hand`. Schuh unterhalb des Knöchels → `Foot`/`Toe` (Trennung am Ballen). Kopf oberhalb Kinn+2 cm → nur `Head`.
4. Oberarm ohne Rumpf-Gewichte (verhindert, dass Hemd-Ärmel am Brustkorb kleben). Oberschenkel ohne `Spine`/`Chest`.
5. Schritt-Naht (|x| < 4,5 cm): Beine halten 35–100 % (linear nach Höhe), Rest geht an `Pelvis`. Das verhindert das Aufreißen zwischen den Beinen.
6. Gewichte < 0,02 entfernen, **max. 4 Einflüsse**, normalisieren, L→R spiegeln (KD-Tree-Spiegelzuordnung).

Ergebnis: Ø 2,12 Einflüsse, maximal 4, 0 ungewichtet. Armature-Modifier ohne Preserve Volume (Standard-LBS, entspricht Game-Engines).

**Export-Limits (getrennt dokumentiert):** Für glTF/Unity/Godot reichen 4 Einflüsse. Für Engines mit nur 1–2 Einflüssen (z. B. sehr einfache Retro-Renderer) müsste man zusätzlich auf 2 Einflüsse begrenzen und neu normalisieren. Das ist nicht umgesetzt, weil keine Zielengine festgelegt ist.

## 10. Kleidungszonen (Modularisierung – nur Analyse)

Face-Attribut `clothing_zone` (INT) auf `Body_LOD_3000`. Die Geometrie ist unverändert.

| ID | Zone | Faces |
|---|---|---|
| 1 | head_neck | 654 |
| 2 | shirt (inkl. Ärmel) | 460 |
| 3 | arm_skin | 190 |
| 4 | hand | 176 |
| 5 | belt | 192 |
| 6 | trousers | 796 |
| 7 | shoe | 532 |

Renderings: `phase23/renders/clothing_zones_front.png`, `clothing_zones_side.png`.

**Fehlende Körperteile:** Unter Hemd, Hose und Schuhen gibt es *keinen* Körper. Das Meshy-Modell ist eine einzige geschlossene Hülle (1 Insel), und die Kleidung *ist* die Körperoberfläche. Torso, Oberarm unter dem Ärmel, Beine und Füße fehlen als Hautgeometrie.

**Plan (noch nicht umgesetzt, wie gefordert):**

1. Zonen als getrennte Objekte abspalten (`CLO_Shirt`, `CLO_Trousers`, `CLO_Shoes`, `CLO_Belt`), Ränder per Loop sauber schließen.
2. Darunter einen schlichten Körper aus derselben Silhouette ableiten: Kleidungshülle 5–10 mm nach innen versetzt, geglättet, Hautmaterial. Kein neuer Charakter, nur eine eingerückte Kopie der eigenen Form.
3. Alle Teile mit denselben Bone-Namen und per Data-Transfer übertragenen Gewichten.
4. Austauschteile bekommen dieselben Nahtstellen (Halsausschnitt, Ärmelsaum, Gürtellinie, Schuhrand).

**Bekannte Schwäche:** Die Grenze Hemd/Gürtel ist gezackt, weil ganze Dreiecke nach Höhe zugeordnet werden und die Reduktion keine Loops an Kleidungskanten erhalten hat. Für das Abspalten muss diese Kante einmal nachgeschnitten werden.

## 11. Testposen und Ergebnisse

Metriken je Pose (gegenüber Ruhepose):

- Volumenverhältnis.
- Maximale Dehnung und Stauchung von Kanten ≥ 1 cm.
- Wachstum kurzer Kanten.
- Umgeklappte Dreiecke gegenüber dem dominanten Bone.
- **Neue** Selbstüberschneidungen.

Schwellen: siehe `rig_validation.json` → `thresholds`.

| Pose | Status | Vol | Dehnung (max) | Stauchung (min) | umgeklappt | neue Überschn. | Bewertung |
|---|---|---|---|---|---|---|---|
| 00_rest | PASS | 1.000 | 1.00 | 1.00 | 0 | 0 | exakt Original |
| 01_arms_side_90 | WARN | 1.039 | 1.83 UpperArm | 0.48 Shoulder | 10 | 2 | Schulterdach gedehnt, optisch ok |
| 02_arms_forward_90 | WARN | 0.973 | 1.86 | 0.21 UpperArm | 8 | 20 | Achsel-Falte vorne |
| 03_elbows_90 | **FAIL** | 0.994 | 1.63 | 0.12 LowerArm | 28 | 42 | typischer LBS-Kollaps an der Ellbogen-Innenseite |
| 04_arms_crossed | **FAIL** | 0.989 | 1.68 | 0.16 | 19 | 253 | Großteil = gewollter Kontakt Hand/Unterarm/Bauch der Pose (Hand×Hand 92) |
| 05_knee_90 | WARN | 0.986 | 1.88 | 0.26 | 12 | 18 | Kniekehle staucht, Knie hält Form |
| 06_thigh_forward_90 | **FAIL** | 0.971 | 3.42 Pelvis | 0.17 | 31 | 54 | Gesäß/Leiste reißt bei 90° Hüftbeugung |
| 07_one_leg_stance | **FAIL** | 0.978 | 2.31 Pelvis | 0.24 | 19 | 131 | Fuß×Unterschenkel 88 = Ferse berührt Wade (Posenkontakt) + Leiste |
| 08_stride | WARN | 0.991 | 2.18 Pelvis | 0.52 | 3 | 11 | Schritt-Naht leicht gedehnt |
| 09_lean_forward | PASS | 0.999 | 1.20 | 0.82 | 0 | 0 | |
| 10_lean_back | PASS | 0.999 | 1.14 | 0.83 | 2 | 0 | |
| 11_torso_twist | PASS | 0.995 | 1.23 | 0.76 | 0 | 0 | |
| 12_run_asym | WARN | 0.977 | 2.18 Pelvis | 0.28 | 4 | 13 | wie Stride, dazu Schulter hinten |

**Interpretation für GTA:** Die für Gehen/Laufen relevanten Posen (Stride, Run, Lean, Twist) sind PASS/WARN. Die FAILs betreffen Extreme (90°-Hüftbeugung, voller Ellbogen-Knick, Arme verschränkt), die in GTA1/GTA2-Geh-/Laufzyklen nicht vorkommen (gemessen: Beinspreizung der Sprites max. ca. 19 px bei 1 Block = 64 px).

### Render-Übersicht (`docs/character/phase23/renders/`)

| Datei | Inhalt |
|---|---|
| `contact_sheet_rig_tests.png` | alle 13 Posen × Front / Seite / GTA-Schräg / 24×24-px-Top-Down, mit Status und Metriken |
| `contact_sheet_joint_closeups.png` | Nahaufnahmen Ellbogen, Schulter, Achsel, Knie, Hüfte |
| `NN_<pose>_{front,side,gta,top24}.png` | Einzelbilder (Clay + Wireframe, Bones: .L rot, .R blau, Mitte grün) |
| `closeup_<pose>_<bone>_<view>.png` | Einzel-Nahaufnahmen |
| `clothing_zones_{front,side}.png` | Kleidungszonen eingefärbt |

Die 24-px-Top-Down-Tests zeigen: Arme seitlich, Schrittstellung und Lauf-Pose sind bei 24 px klar lesbar. Ruhe-, Lean- und Ellbogen-Posen sind bei 24 px praktisch nicht unterscheidbar (erwartbar bei GTA-Maßstab).

## 12. Vorbereitung GTA1/GTA2-Rekonstruktion

GTA1 und GTA2 bleiben strikt getrennt (Actions `GTA1_*`, `GTA2_*`). Es werden keine generischen Animationen und keine Animation-Packs verwendet.

### GTA1 – Quellen und Herkunft der Frames

- Daten: GTA1 PC, `GTADATA/STYLE001-003.G24`, aus dem öffentlichen archive.org-Bestand `gta1_cd`. Der Parser stammt aus dem Branch `claude/gta1-vehicle-library-rrlp3s`. Extraktion: `tools/reference/extract_gta1_peds.py`. **Die Bilder bleiben lokal** in `assets/reference_private/` (gitignored). Im Repo liegen nur abgeleitete Zahlen: `docs/character/reference/gta1_ped_sprite_index.json`.
- Ped-Sprites: STYLE001 ab Sprite 645 (295 Stück), STYLE002 ab 647, STYLE003 ab 660. Blickrichtung in den Daten ist „nach unten“.
- Messungen pro Frame (Hypothese, noch nicht durch die Animationstabelle bestätigt):
  - Frames 0–7: 8er-Zyklus, Beinspreizung 8–11 px, Frames 0–3 = 4–7 gespiegelt → **Gehen**.
  - Frames 8–15: Spreizung 14–19 px, Füße bis 11,9 px hinter dem Kopf, Frames 8–11 = 12–15 → **Laufen**.
- **Das vom Nutzer bereitgestellte 8×8-Sheet passt zu keinem GTA1-PC-Ped-Sprite** (0 von 53 Frames exakt, Formabweichung 25–35 %). Seine Herkunft ist offen (evtl. GTA2 oder andere Version). Es wird nicht als GTA1-Quelle verwendet, solange das ungeklärt ist.

### GTA1 – Timing und Geschwindigkeit (aus opengta, Quellcode-Analyse)

| Größe | Wert |
|---|---|
| Spieltakt | 70 Hz / 3 ≈ 23,33 Ticks/s |
| Animationsschritt | jeder 2. Tick → 11,67 Frames/s |
| 8-Frame-Zyklus | 16 Ticks ≈ **0,686 s** |
| Zustände | 1–8 Gehen, 9–16 Laufen, 0x88 Stehen |
| Wechsel Gehen→Laufen | bei Geschwindigkeit > 2 px/Tick (Einstieg in Lauf-Frame 0xb bzw. 0xc, abhängig vom Geh-Frame) |
| Geschwindigkeit | Spieler 4 px/Tick (6 mit Power-up), läuft also immer. Passanten gehen 1–2 und laufen 3–4. 1 Block = 64 px |
| Schrittgeräusch | Geh-Frames 3 und 8, Lauf-Frames 0xc und 0x10 (= Fußaufsatz) |
| Drehrate | 16 Einheiten im 1. Tick, dann 48/Tick (1024 = 360°) ≈ 16,9°/Tick |

Umgerechnet auf 30 fps in Blender: Zyklus ≈ 20,6 Frames. Die Fußaufsätze aus den Schrittgeräusch-Frames liefern die Kontaktkeys.

**Offen:** Die exakte Zuordnung Zustand → Sprite-Index steht in einer Tabelle der 2002er-EXE (VA 0x4b1e90, `Grand Theft Auto.exe` aus archive.org `gtainstaller`). Der Download wurde vom Netzwerk-Proxy blockiert (Weiterleitung auf Host `ia803106.us.archive.org`). Ohne die Tabelle bleibt die Walk/Run-Frame-Zuordnung eine messbasierte Hypothese.

### GTA2

Noch keine Daten. GTA2 nutzt ein anderes Format (`.sty`, andere Ped-Sprites, andere Geschwindigkeiten). Dafür ist eine eigene Extraktion und Zeitanalyse nötig. Nichts davon wird aus GTA1 übernommen.

### Nächste Schritte Phase 6

1. `GTA1_Walk`: 8 Keys aus den Frames 0–7. Kontakt auf Frame 3/8, 0,686 s Zyklus, Schrittlänge aus 1–2 px/Tick × 16 Ticks.
2. `GTA1_Run`: Frames 8–15, 4 px/Tick × 16 Ticks = 64 px = 1 Block pro Zyklus.
3. Abgleich per 24-px-Top-Down-Render gegen die lokalen Sprites (Silhouettenvergleich, nur lokal).
4. GTA2 erst nach eigener Datenextraktion.

## 13. Einschränkungen

- Nur `Body_LOD_3000` ist gerigt. LOD 4000/1500/800 brauchen einen Gewichtstransfer (Data Transfer), sobald sie gebraucht werden.
- Ellbogenbeugung 90° und Hüftbeugung 90° (Testposen) deformieren sichtbar (LBS, wenige Loops). Abhilfe bei Bedarf: zusätzliche Loops an Hüfte und Achsel oder Korrektur-Shape-Keys.
- Keine Finger (Faust ist ein starrer Block, wie im Original modelliert). Keine Gesichts-Bones.
- Kein IK und keine Controller, nur Deform-Bones. IK/Controller sind sinnvoll vor Phase 6.
- Keine UVs/Texturen (aus Phase 1, das Original hat keine).

## 14. Offene Entscheidungen

1. **+X-Konvention** (6.): Bestätigung „+X = Charakter-links“ (Blender-Standard).
2. **Ruhepose**: Originalhaltung (empfohlen) oder zusätzliche A-Pose als Pose.
3. **Herkunft des 8×8-Referenzsheets** (GTA1-Version? GTA2?).
4. **Freigabe für den Download** der GTA1-EXE von 2002 (Host `ia803106.us.archive.org` in der Umgebung erlauben) für die exakte Animationstabelle.
5. **Zielengine bzw. Exportformat** (Einfluss-Limit, Root-Motion-Konvention).
6. Ob für Phase 6 IK-Controller gewünscht sind.
