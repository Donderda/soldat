# Phase 1 – Bestandsaufnahme des Meshy-Charaktermodells

Stand: 2026-12-17 · Werkzeug: Blender 5.3.1 (als Python-Modul `bpy`, headless, Cycles-CPU)
Alle Zahlen stammen aus Skripten und sind reproduzierbar (siehe [Reproduktion](#reproduktion)).

## 0. Kurzfassung

| Thema | Befund | Bewertung |
|---|---|---|
| Objekte | **1 Mesh** (`Mesh_0`), keine Armature, keine Kamera/Licht/Collection | einfache Basis |
| Geometrie | **129 708 Vertices / 259 449 Dreiecke**, eine einzige zusammenhängende Hülle | ~100× über PS1-Budget |
| Stil | wirkt facettiert/low-poly, ist aber ein **dichter Remesh** mit „gemalten“ Facetten | reduzierbar ohne Identitätsverlust |
| Kleidung | T-Shirt, Gürtel, Hose, Sneaker **fest in den Körper modelliert** | Basis-Outfit, kein „nackter“ Körper |
| Materialien | 1 Material, **keine Textur, keine UVs, keine Vertex-Farben** (weiß) | Farbgebung muss neu entstehen |
| Rig/Animation | **nicht vorhanden** (0 Bones, 0 Vertex Groups, 0 Actions, 0 Modifier) | Rig muss neu gebaut werden |
| Pose | Arme fast hängend (**~6° Abduktion**), Fäuste geschlossen, Blick −Y | riggbar, Schulter braucht Sorgfalt |
| Topologie-Defekte | 9 offene Kanten, 7 Kanten mit >2 Flächen, 12 nicht-manifolde Vertices (5 Stellen, je < 2,5 mm) | lokal reparierbar (erledigt in der Kopie) |
| Transformation | Ursprung im **Körperzentrum** (Füße bei z = −0,952 m), Rot 0, Skala 1 | Ursprung muss an die Füße |
| Symmetrie | mittlere Spiegelabweichung 1,2 mm (max 4,2 mm) | exakt symmetrisierbar |

**Testweise Polygonreduktion (an einer Kopie, Original unverändert):** 3000 Dreiecke bei **0,42 mm**
mittlerer Abweichung zur Originaloberfläche, geschlossen, manifold, exakt symmetrisch – Gesicht, Frisur,
Gürtel, Ärmelkante und Schuhe bleiben erkennbar. Details in [Abschnitt 7](#7-polygonreduktion-test-an-kopie).

![Kontaktübersicht](analysis/contact_sheet.png)

---

## 1. Datei und Integrität

| Feld | Wert |
|---|---|
| Datei | `Low_Poly_Character_Model_Meshy_AI_2026-12-17_02de55.blend` |
| Größe | 16 227 272 Byte |
| SHA-256 | `a22ce7a3b08a103d44ca0057702399721ce3719a7ce4ca40f8611d0923814ed1` |
| Gespeichert mit | Blender 4.4 (Datei-Header `v404`) |
| Szene | „Scene“, 24 fps, Frames 1–250, metrisch, Unit Scale 1.0 |

Die Analyse öffnet die Datei nur lesend; das Skript vergleicht den Hash vor und nach dem Lauf und bricht
ab, falls sich die Datei verändert hätte (`input_unchanged_verified: true`).
Arbeitskopie des Originals: `assets/character/source/Meshy_Character_ORIGINAL.blend` (schreibgeschützt,
**nicht im Git**, da das Repository öffentlich ist – siehe [Abschnitt 10](#10-recht-und-ablage)).

## 2. Geometrie

### 2.1 Kennzahlen

| Kennzahl | Wert |
|---|---|
| Mesh-Objekte | 1 (`Mesh_0`, Mesh-Datenblock `Mesh_0`) |
| Vertices | 129 708 |
| Edges | 389 174 |
| Faces | 259 449 (ausschließlich Dreiecke) |
| Triangles | 259 449 |
| Mesh-Inseln | **1** (Körper, Kleidung, Haare, Schuhe sind eine verschweißte Hülle) |
| Oberfläche | 2,84 m² |
| Volumen (vorzeichenbehaftet) | +0,131 m³ → Normalen zeigen nach außen |
| Inkonsistente Windungsrichtung | 0 Kanten |
| Doppelte Vertices (≤ 0,1 mm) | 0 |
| Degenerierte Faces (Fläche < 1e-10 m²) | 0 · sehr kleine Faces (< 0,1 mm²): 1 161 |
| Kantenlängen | min 0,10 mm · Median 1,7 mm · p95 12,7 mm · max 94 mm |
| Shading | alle Faces „smooth“ + **Custom Split Normals** (erzeugen den facettierten Look) |
| Shape Keys / Modifier | keine |

### 2.2 Problematische Geometrie

| Stelle (x, y, z in m) | Art | Größe |
|---|---|---|
| (−0,18 / +0,10 / 0,43) und (−0,18 / +0,08 / 0,41) | Achsel hinten links: offene + 3–4-fach-Kanten | < 2,5 mm |
| (+0,18 / +0,04 / 0,42) | Achsel hinten rechts | < 1,5 mm |
| (+0,28 / +0,02 / 0,41) | Ärmelkante rechts | < 1,3 mm |
| (−0,17 / −0,10 / −0,87) | linker Schuh, Spann | < 1,2 mm |

Die Defekte sind winzig, liegen aber **an der Achsel – genau im späteren Deformationsbereich der Schulter**.
Dort berühren sich Arm- und Rumpffläche. Die Reparatur ist im Reduktionsskript automatisiert
(lokal verschmelzen → falls nötig Flächen entfernen und Loch schließen → erneut spiegeln).

### 2.3 Dichteverteilung (Dreiecke je Körperregion)

| Region | Dreiecke | Anteil |
|---|---|---|
| Rumpf + Gürtel | 85 152 | 33 % |
| Beine | 76 171 | 29 % |
| Arme + Hände | 44 717 | 17 % |
| Kopf + Hals | 30 021 | 12 % |
| Füße/Schuhe | 23 388 | 9 % |

Die Dichte folgt nicht der visuellen Bedeutung: große ebene Hosen-/Rumpfflächen verbrauchen den Großteil,
Gesicht und Haare (wichtig für die Identität) nur 12 %.

### 2.4 Topologie an Gelenken

Es gibt **keine Edge Loops**: Die Triangulierung ist unregelmäßig (Remesh), an Ellbogen, Knien, Hüfte
und Schulter existieren keine Ringe senkrecht zur Gliedmaße. Das ist für ein starres, kantiges PS1-Modell
akzeptabel, aber die Gelenke brauchen nach der Reduktion gezielt **1–2 Schnittringe** an den Pivot-Punkten
(geplant in Phase 3, nach Platzierung der Bones, weil die Ringe exakt dort liegen müssen).

### 2.5 Skalierung, Rotation, Ursprung

| Feld | Wert |
|---|---|
| Location / Rotation / Scale | (0,0,0) / (0°,0°,0°) / (1,1,1) – bereits angewendet |
| Abmessungen | 0,712 × 0,375 × **1,903 m** (B × T × H) |
| Up-Achse | +Z |
| Blickrichtung | **−Y** (Gesicht und Schuhspitzen; Blender-Konvention „Front“) |
| Ursprung | Körpermitte; Füße liegen bei z = −0,952 → **Ursprung muss auf den Boden zwischen die Füße** |

1,90 m ist für einen Spielcharakter etwas groß, aber plausibel. Empfehlung: Größe beibehalten
(Identität), Engine-Skalierung beim Export lösen.

## 3. Materialien und Texturen

| Feld | Wert |
|---|---|
| Materialien | 1 (`Material_0`), Principled BSDF, Base Color weiß (1,1,1), Roughness 1,0, Metallic 0 |
| Texturen / Bilder | **keine** |
| UV-Maps | **keine** |
| Vertex-Farben / Color Attributes | **keine** |

Meshy hat die Texturierung offenbar nicht mit in die .blend exportiert (Meshy-GLB/FBX-Exporte enthalten
normalerweise eine Base-Color-Textur). **Falls es einen texturierten Meshy-Export gibt (GLB/FBX), bitte
nachreichen** – sonst muss die Farbgebung neu entstehen.

**Empfehlung für den PS1-/GTA-1-Look:** keine Fototextur, sondern **Flat Colors per Face**
(Vertex-Color oder Material-Slots: Haut, Haare, Shirt, Hose, Gürtel, Schuhe) oder ein kleiner
Paletten-Atlas (z. B. 64×64 px, 8–16 Farben), Nearest-Filter. Das passt zum Stil, kostet fast nichts und
macht Kleidungsvarianten zu reinen Palettenwechseln. Der 24-px-Test unten zeigt, warum das nötig ist:
Ohne klare Farbblöcke ist die Figur aus der GTA-Draufsicht nicht lesbar.

## 4. Proportionen und Stil

Gemessen über 2 Mio. flächengewichtete Oberflächenpunkte in 1-cm-Höhenscheiben (`slices.json`).

| Merkmal | Höhe (z, m) | relativ zur Körperhöhe | Maß |
|---|---|---|---|
| Scheitel | 0,951 | 1,000 | |
| Hals (schmalste Stelle) | 0,713 | 0,875 | Breite 0,139 m |
| Schulter (breiteste Stelle inkl. Arme) | 0,403 | 0,712 | Breite 0,666 m |
| Achsel (Arm löst sich vom Rumpf) | 0,353 | 0,686 | |
| Schritt | −0,137 | 0,428 | Hüftbreite 0,394 m |
| Faust-Unterkante | −0,137 | 0,428 | (exakt auf Schritthöhe) |
| Knöchel (schmalste Stelle) | −0,877 | 0,039 | Schuhoberkante |
| Sohle | −0,952 | 0,000 | |

| Kennzahl | Wert | Einordnung |
|---|---|---|
| Kopfhöhe (ab Halsminimum) | 0,238 m | |
| Körperhöhe in Köpfen | **≈ 8,0** | „heroische“ Proportion, nicht chibi |
| Kopf B × T | 0,197 × 0,260 m | Kopf relativ schmal zur Schulter (1 : 3,4) |
| Beinlänge bis Schritt | 0,815 m = **43 %** | kurze Beine / langer Rumpf (real ≈ 47 %) |
| Schuhlänge | 0,34 m | groß, gut lesbar |
| Standbreite außen | 0,52 m | |
| Armwinkel zur Vertikalen | ~6° | fast „Arme unten“, kein A-Pose |
| Abstand Faust–Oberschenkel | ~6 cm | |
| Abstand Oberschenkel innen | 0 cm am Schritt → 2,8 cm auf z = −0,25 | **Oberschenkel berühren sich fast** |

**Silhouette:** Front/Rückseite klar (V-förmiger Oberkörper, breite Schultern, gerade Hosenbeine,
große Schuhe). Seite eher schmal (Tiefe 0,375 m inkl. Schuhe). Aus der GTA-Draufsicht dominieren
Schulterbreite und Kopf – genau wie bei den GTA-1-Sprites.

**GTA-1-/PS1-Tauglichkeit:** Formensprache (große Facetten, kantiger Kopf, einfache Kleidung) passt
sehr gut. Was nicht passt: die Polygonzahl und das Fehlen von Farbe. Feindetail (Haarsträhnen,
Augenlider, Gürtelschlaufen) ist aus Spielkamera-Distanz nicht sichtbar.

Ansichten: [Front](analysis/view_front.png) · [Rücken](analysis/view_back.png) ·
[Seite links](analysis/view_side_left.png) · [Seite rechts](analysis/view_side_right.png) ·
[Perspektive](analysis/view_perspective.png) · [GTA schräg](analysis/view_gta_oblique.png) ·
[GTA Draufsicht](analysis/view_gta_topdown.png) · [24 px](analysis/view_gta_topdown_24px.png) ·
[Wireframe](analysis/wireframe_front.png) · [Kopf](analysis/wireframe_head.png) · [Hand](analysis/wireframe_hand.png)

## 5. Rigging

| Feld | Wert |
|---|---|
| Armatures | 0 |
| Bones | 0 |
| Vertex Groups | 0 |
| Skin Weights | keine |
| Actions / Animationsdaten | 0 / keine |
| Modifier | keine |

Meshy hat **kein Rig** erzeugt; es gibt nichts weiterzuverwenden. Das Skelett wird neu gebaut, und zwar
exakt auf die oben gemessenen Landmarken dieses Modells (siehe [Abschnitt 9](#9-vorschlag-für-die-nächsten-schritte)).

Eignung für ein einheitliches Rig: **gut**, mit drei Punkten, die beachtet werden müssen:
1. **Arme fast anliegend** (6°): Auto-Weights ziehen leicht Rumpf-Vertices an den Oberarm. Gegenmaßnahme:
   Achselbereich gezielt nachgewichten; optional Ruhepose auf ~35–45° A-Pose umstellen (nur die Rest-Pose
   des Rigs, Geometrie/Proportionen bleiben gleich).
2. **Oberschenkel berühren sich**: Innenseiten-Gewichte bluten zwischen links/rechts. Gegenmaßnahme:
   Gewichte strikt nach Körperseite (x-Vorzeichen) trennen, Mitte nur Pelvis.
3. **Fäuste geschlossen**: passt zur Vorgabe „keine Fingerbewegungen“ – je Hand **ein** Bone genügt.

## 6. Bewegungsreferenz: GTA-1-Pedestrian-Sprite-Sheet

Bereitgestellt wurde ein Sprite-Sheet (201×201 px, 8×8 Zellen à 24×24 px, Draufsicht, Figur blickt
nach rechts = +X). Es wird **nur als Bewegungsreferenz** für echte 3D-Animationen verwendet, nicht als Grafik.
Das Sheet selbst ist nicht im Repository; committet sind nur die abgeleiteten Messwerte
(`reference/gta1_ped_sheet_metrics.json`, erzeugt mit `tools/reference/analyze_sprite_sheet.py`).

Farbklassen (vollständig klassifiziert, 0–1 unklassifizierte Pixel je Frame):
Gelb = Oberkörper/Arme (Licht/Schatten), Rot = Hose/Beine, Orange = Kopf/Haare von oben,
Hautton = Hände, Dunkelgrau = Waffe.

| Reihe | Frames | Beobachtung (gemessen) | Arbeitshypothese |
|---|---|---|---|
| 0 | 8 | Beinspreizung 7/10/7/–/6/10/9/6 px; zwei Schritte pro Zyklus (Max. bei F1 und F5) | Lokomotionszyklus A |
| 1 | 8 | Beinspreizung 2/9/9/6/6/9/8/7 px; ebenfalls zwei Schritte | Lokomotionszyklus B |
| 2 | 7 | Beine weit nach hinten (bis 10 px), Körper gestreckt | Sprung / Hechtsprung |
| 3 | 3 | Figur liegend (bis 21 px lang) | Niederschlag / Liegen |
| 4 | 3 + 1 | F0 kleine stehende Pose (6×12 px); F1–2 liegend; F5 22×22 px rote Fläche | Stehen?; Tod; Blutlache |
| 5 | 7 | spiegelsymmetrische Folge 0-1-2-**3**-2-1-0, Hand im Peak 11,6 px vor dem Kopf | Schlag (Punch) |
| 6 | 8 | **Beinwerte identisch mit Reihe 0**, Waffe sichtbar, Hände konstant vorn | Zyklus A mit Waffe |
| 7 | 8 | **Beinwerte identisch mit Reihe 1**, Waffe sichtbar | Zyklus B mit Waffe |

Abgeleitete Zielwerte für die 3D-Rekonstruktion (relativ zur Schulterbreite im Sprite ≈ 10–11 px):
- maximale Fuß-zu-Fuß-Spreizung in Laufrichtung ≈ 0,9–1,0 × Schulterbreite → bei unserem Modell (0,666 m) ≈ **0,60–0,67 m**
- Handschwung nach vorn bis ≈ 5 px vor Kopfmitte (≈ 0,3 m), nach hinten gering → Arme schwingen betont nach vorn
- Kopf liegt 1–1,8 px vor der Rumpfmitte → leichte Vorlage des Oberkörpers
- 8 Frames pro Zyklus, 2 Schritte pro Zyklus

**Offene Punkte (nicht erfunden, zu klären):**
- Welche der Reihen 0/1 Gehen und welche Laufen ist, lässt sich aus dem Sheet allein nicht sicher
  bestimmen (gleiche Frameanzahl, ähnliche Amplitude). Bitte bestätigen oder Quelle nennen.
- Abspielrate und Vorwärtsgeschwindigkeit pro Frame stehen nicht im Sheet; sie müssen aus dem Spiel
  (Videoaufnahme/Frame-Zählung) oder aus Dokumentation ermittelt werden.
- Herkunft des Sheets (GTA 1 oder GTA 2, welche Datei) ist zu dokumentieren. Für GTA-2-Actions wird
  ein separates GTA-2-Sheet benötigt.
- Ein Sprite zeigt nur die Draufsicht: Höhenbewegung (Knieheben, Hüftauf/ab) ist nicht ablesbar und
  muss plausibel ergänzt werden – das wird in `ANIMATION_PLAN.md` als Rekonstruktionsannahme gekennzeichnet.

## 7. Polygonreduktion (Test an Kopie)

Auf Rückfrage („Kannst du die Polygone sauber reduzieren?“) wurde eine Reduktion **in einer neuen Datei**
erstellt: `assets/character/work/Character_LowPoly_v001.blend` (Original unverändert, Hash geprüft).
Die Datei enthält das Original versteckt in der Collection `Reference` und vier LOD-Stufen in `Body_LOD`.

Verfahren (`tools/blender/reduce_polycount.py`):
1. Kopie des Original-Mesh
2. Reparatur der 5 Defektstellen → **0 offene, 0 nicht-manifolde Kanten**
3. **Exakte X-Symmetrie** (+X-Hälfte auf −X gespiegelt; Änderung ≤ 4 mm) – Voraussetzung für gespiegelte Gewichte
4. **Budget pro Region** (Kopf 30 %, Hände 10 %, Schuhe 10 %, Rest 50 %): jede Region wird einzeln mit
   einem maskierten Collapse-Decimate reduziert, die übrigen Regionen und die Nähte bleiben gesperrt
5. Flat Shading, Custom Normals entfernt (PS1-Look)
6. Validierung gegen die Originaloberfläche

| Objekt | Dreiecke | Vertices | mittlere Abw. | p99 | max. Vertex-Abstand zum Original | Hausdorff (≈) | Symmetrie |
|---|---|---|---|---|---|---|---|
| Original | 259 449 | 129 708 | – | – | – | – | 1,2 mm |
| `Body_LOD_4000` | 3 998 | 1 981 | 0,35 mm | 1,6 mm | 2,5 mm | 17,8 mm | exakt |
| **`Body_LOD_3000`** | **3 000** | **1 482** | **0,42 mm** | **1,9 mm** | **2,5 mm** | **18,2 mm** | **exakt** |
| `Body_LOD_1500` | 1 500 | 732 | 1,02 mm | 4,2 mm | 3,6 mm | 13,6 mm | exakt |
| `Body_LOD_800` | 798 | 381 | 2,07 mm | 8,2 mm | 9,2 mm | 13,3 mm | exakt |

Der Hausdorff-Wert entsteht durch weggefallene Haarspitzen (Feindetail), nicht durch Ausreißer: kein Vertex
liegt weiter als 2,5–9 mm neben der Originaloberfläche.

![LOD-Vergleich](analysis/lod_comparison.png)
*Spalten: Original, 4000, 3000, 1500, 800 Dreiecke · Zeilen: Front, Kopf, Seite, GTA-Schrägsicht*

**Empfehlung:** `Body_LOD_3000` als Haupt-Mesh (Gesicht, Frisur, Gürtel, Ärmel, Schuhe erhalten;
retro-typisches Budget). `Body_LOD_800` als Distanz-LOD bzw. als „echtes PS1-Budget“. 1500 als Mittelstufe.

Verworfene Varianten (dokumentiert, damit sie nicht erneut versucht werden):
- Gleichmäßiges Collapse ohne Regionen: Gesicht verliert die Identität bei 3000.
- Planar-Dissolve: Meshy-Facetten sind nicht exakt plan → kaum Reduktion (259k → 203k bei 5°).
- „Beautify“ (Kantendrehung): rundet die Facettenkanten ab, mittlere Abweichung 0,42 → 2,0 mm.

## 8. Zusammenfassung

**Vorhanden:** ein vollständiger, geschlossener, sehr symmetrischer Männercharakter mit klarer,
GTA-tauglicher Formensprache und eingebautem Basis-Outfit (T-Shirt, Gürtel, Hose, Sneaker).

**Weiterverwendbar:** die gesamte Form (über die reduzierte Kopie), Proportionen, Pose, Ausrichtung,
Maßstab. Die reduzierte Fassung ist identitätsgleich (0,42 mm mittlere Abweichung).

**Anzupassen:** Polygonzahl (erledigt als Kopie), Ursprung an die Füße, Farbgebung (Flat Colors/UV),
Gelenk-Schnittringe, Body/Outfit-Trennung für modulare Kleidung, Rig, Gewichte, Animationen.

**Probleme:** keine Textur/UV im Export, Kleidung mit Körper verschmolzen (es gibt keinen Körper „unter“
der Kleidung), fast anliegende Arme, sich berührende Oberschenkel, Mini-Defekte an der Achsel.

## 9. Vorschlag für die nächsten Schritte

### Rig (Phase 3)
- Neues, schlankes Rig – 18 Deform-Bones + Root:
  `Root → Pelvis → Spine → Chest → Neck → Head`; `Chest → Shoulder.L/R → UpperArm → LowerArm → Hand`;
  `Pelvis → UpperLeg.L/R → LowerLeg → Foot → Toe`.
- Bone-Positionen werden **aus den gemessenen Landmarken** dieses Modells berechnet (Skript
  `create_armature.py`), nicht aus einem generischen Template: Hüfte über Schritt (z −0,14 → +0,07),
  Knie zwischen Schritt und Knöchel, Schulterpivot unter der breitesten Stelle (z ≈ 0,40, x ≈ ±0,18),
  Handgelenk über der Faust, Fußgelenk z ≈ −0,88, Zehen-Pivot am Schuhballen.
- Ruhepose: vorhandene Pose beibehalten (Identität); Schulter-Bone zusätzlich, um die enge Achsel zu entlasten.
- Root am Boden zwischen den Füßen, Blick −Y; Konvention `.L/.R`, lokale Y-Achse entlang des Bones,
  Rollwinkel so, dass X die Hauptbeugeachse ist (Knie/Ellbogen beugen um +X).
- Danach Gelenk-Schnittringe in `Body_LOD_3000` exakt an den Pivots einfügen.

### Skinning (Phase 4)
- Auto-Weights als Start, danach skriptgestützt: Gewichte je Körperseite trennen (Oberschenkel innen),
  Achsel glätten, max. 2–3 Influences pro Vertex (PS1-artig, engine-freundlich), linke Seite rechnen und
  spiegeln (möglich dank exakter Symmetrie).
- Prüfposen: Arme 90° seitlich/vorn, Knie 90°, Hüftbeuge 60°, Schritt-Extrem.

### Modulare Kleidung (Phase 5)
Da Kleidung und Körper eine Hülle sind, schlage ich vor:
1. **Basis-Outfit als Default-Outfit** behandeln: `Body_LOD_3000` wird per Höhen-/Regionenmaske in
   Segmente geteilt (`Body_Head`, `Body_Arms`, `Outfit_Tshirt`, `Outfit_Jeans`, `Outfit_Sneakers`),
   alle an derselben Armature, Nähte an Halsausschnitt, Ärmelkante, Gürtel und Schuhoberkante.
2. Daraus einen **„Unterkörper“** ableiten (Hautfarbe/neutral), indem die Segmente leicht nach innen
   versetzt werden – der Körper, über den neue Kleidung gezogen wird.
3. Neue Kleidungsstücke werden **um diesen Körper herum** modelliert (Shrinkwrap + Offset), Gewichte per
   Data Transfer vom Körper, eigener Armature-Modifier.
4. Ausblenden verdeckter Körperteile: Körper in Zonen-Segmente zerlegt (Torso, Oberarm, Unterarm,
   Oberschenkel, Unterschenkel, Füße); jedes Outfit trägt eine Liste der Zonen, die es verdeckt
   (Custom Property `hides_zones`), Umschalter per Skript/Engine.

### Animationen (Phase 6) – Gehen und Laufen zuerst
- Actions `GTA1_Walk` und `GTA1_Run`, In-Place, 8 Keyposen pro Zyklus wie im Sheet, Loop.
- Zielwerte aus der Sprite-Messung (Schrittspreizung ≈ 0,6–0,67 m, Armschwung betont nach vorn,
  leichte Vorlage); Höhenbewegung als dokumentierte Annahme.
- Vergleichsrender: Sprite-Frame neben Draufsicht-Render unseres Charakters bei 24 px.
- Voraussetzung: Klärung, welche Sheet-Reihe Gehen bzw. Laufen ist, und Abspielrate (siehe Abschnitt 6).

## 10. Recht und Ablage

- Das Repository `donderda/soldat` ist **öffentlich**. Deshalb sind weder die Original-.blend noch die
  reduzierte .blend noch das GTA-Sprite-Sheet eingecheckt (`.gitignore`: `*.blend`, `assets/reference_private/`).
  Committet sind Skripte, Berichte, Messwerte und Renders unseres eigenen Modells.
- Das Sprite-Sheet ist Spielmaterial von Rockstar/DMA Design und wird nur intern als Bewegungsreferenz genutzt.

## Reproduktion

```bash
pip install bpy==5.3.1 pillow          # Blender als Python-Modul (oder: blender -b --python …)

# Phase-1-Analyse (nur lesen) + Renders
python tools/blender/analyze_character.py \
  --input assets/character/source/Meshy_Character_ORIGINAL.blend \
  --out docs/character/analysis --render

# Polygonreduktion in eine NEUE Datei
python tools/blender/reduce_polycount.py \
  --input assets/character/source/Meshy_Character_ORIGINAL.blend \
  --output assets/character/work/Character_LowPoly_v001.blend \
  --targets 4000 3000 1500 800 --report docs/character/analysis/reduction_report.json

# LOD-Vergleichsbild
python tools/blender/render_preview.py --input assets/character/work/Character_LowPoly_v001.blend \
  --objects Mesh_0 Body_LOD_4000 Body_LOD_3000 Body_LOD_1500 Body_LOD_800 \
  --views front head side gta --tile 320 --out docs/character/analysis/lod_comparison.png

# Sprite-Referenz vermessen (Sheet liegt lokal, nicht im Repo)
python3 tools/reference/analyze_sprite_sheet.py --sheet assets/reference_private/gta1_ped_sheet.png \
  --out docs/character/reference/gta1_ped_sheet_metrics.json
```

Alle Blender-Skripte: geben Fehler mit Präfix `[skriptname] ERROR:` aus, verweigern das Überschreiben der
Eingabedatei, prüfen deren Hash vor/nach dem Lauf und sind wiederholbar ausführbar.
