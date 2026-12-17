# Export-Leitfaden

> Entwurf. Die Kommandos entstehen in Phase 4 und werden dann hier bestätigt.

## Voraussetzungen

```bash
pip install bpy==5.3.1 pillow   # Blender als Python-Modul (headless)
```

## Befehle (geplant)

```bash
python3 blender/scripts/build_vehicle.py beast_gts   # .blend + GLB + Vorschauen + Statistik
python3 blender/scripts/build_all.py                  # gesamte Flotte
python3 blender/scripts/compose_train.py T M M T      # Zugverband als GLB
python3 -m pytest tests/                              # Struktur-, Budget-, Export- und Draufsichttests
```

## glTF/GLB-Einstellungen

| Option | Wert |
|---|---|
| Format | GLB (binär) |
| +Y Up | an (Blender Z-up → glTF Y-up; Front zeigt danach in +Z) |
| Transformationen anwenden | ja |
| Normalen | exportiert, flach (geteilte Vertices) |
| Materialien | Base Color plus Emission; Texturfilter Nearest |
| Farbvarianten | `KHR_materials_variants` (eine Variante je Lackierung) |
| Vertex Colors | exportiert (Schadensmaske) |
| Animation, Shape Keys | aus |
| Kompression | keine (Draco aus, für maximale Kompatibilität) |

## Ablage

```
exports/glb/<id>/<id>.glb            intakt, mit allen Farbvarianten
exports/glb/<id>/<id>_dmg1.glb … _dmg3.glb
exports/glb/train/train_lead.glb, train_middle.glb, train_consist_TMMT.glb
exports/fbx/<id>/<id>.fbx            optional
exports/previews/<id>/…              5 Ansichten und Übersichtsblatt
```
