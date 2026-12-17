# Export-Leitfaden

> Stand: an den drei Prototypen bestätigt.

## Voraussetzungen

```bash
pip install bpy==5.3.1 pillow numpy pytest   # Blender als Python-Modul (headless)
# Linux ohne GPU: für den Workbench-Renderer werden EGL/Mesa-Bibliotheken benötigt
apt-get install libegl1 libegl-mesa0 libgl1-mesa-dri libgles2
```

## Befehle

```bash
python3 blender/scripts/build_vehicle.py beast_gts portsmouth train   # je Fahrzeug: .blend, GLB, FBX, Vorschauen, QS, README
python3 blender/scripts/compose_train.py L M M L                      # Zugverband (L = Triebwagen, M = Mittelwagen)
python3 blender/scripts/compose_train.py L M L --level 1              # Verband aus beschädigten Wagen
python3 -m pytest -q tests                                            # Katalog-, Datei-, GLB-, Budget- und Draufsichttests
```

Ein Build dauert je Fahrzeug etwa 5–10 s (ohne GPU). Fehlen die lokalen Originaldaten, wird trotzdem gebaut;
die Draufsicht-QS übernimmt dann die zuletzt gemessenen Werte aus `stats.json`.

## glTF/GLB-Einstellungen

| Option | Wert |
|---|---|
| Format | GLB (binär) |
| +Y Up | an (Blender Z-up → glTF Y-up; Front zeigt danach in +Z) |
| Transformationen anwenden | ja |
| Normalen | exportiert, flach (geteilte Vertices) |
| Materialien | Base Color plus Emission; Texturfilter Nearest |
| Farbvarianten | `KHR_materials_variants`: `paint_original`, `livery_<stadt>`, `paint_<stadt>_rNN`, `lights_on`, `all_lights_on`, `beacons_on` |
| Zusatzdaten | Custom Properties als glTF `extras` (`steerable`, `light_kind`, `coupler`, `pivot`) |
| Schäden | als Materialwechsel je Fläche (keine Vertex Colors nötig) |
| Animation, Shape Keys | aus |
| Kompression | keine (Draco aus, für maximale Kompatibilität) |

## Ablage

```
exports/glb/<id>/<id>.glb                   intakt, mit allen Farb- und Lichtvarianten
exports/glb/<id>/<id>_dmg1.glb … _dmg3.glb
exports/glb/train/train_lead.glb, train_middle.glb (+ _dmg1, _dmg2), train_consist_LMML.glb
exports/fbx/<id>/<einheit>.fbx              intakt
exports/previews/<id>/[<einheit>/]          dmg0_{front,side,rear,top,iso}.png, overview_damage.png,
                                            overview_colors.png, top_sprite.png (Draufsicht 1:1 für die QS)
exports/previews/compare/<einheit>_compare.png   Vergleich mit dem GTA-1-Sprite – nur lokal (gitignored)
```
