# Referenzen

Dieses Verzeichnis enthält **lokal** erzeugte Referenzen aus den Originaldateien von GTA 1. Sie werden
nicht eingecheckt (siehe `.gitignore`), weil Grafiken und Spieldaten urheberrechtlich geschützt sind
(© DMA Design / Rockstar Games).

```bash
python3 tools/fetch_gta1_data.py   # archive.org -> references/GTADATA/ (STYLE00x.G24, *.FXT, *.CMP, MISSION.INI)
python3 tools/g24_extract.py       # -> references/<stadt>/ (Draufsichten, Fahrzeugtabellen)
python3 tools/import_g24.py        # Abgleich -> data/vehicles.json (nur Zahlen und Namen)
python3 tools/sprite_metrics.py    # Messwerte -> data/sprite_metrics.json
```

| Pfad | Inhalt |
|---|---|
| `GTADATA/` | Original-Datendateien (nur gelesen) |
| `<stadt>/c<n>_m<typ>.png` | Draufsicht je Fahrzeugtyp und Stadt, Front zeigt nach rechts |
| `<stadt>/c<n>_m<typ>_alldeltas.png` | dasselbe mit allen Deltas (Schäden, Türen, Lichter) – Vorlage für Schadenszonen |
| `<stadt>/c<n>_{train,tram,tank}_<i>.png` | Bauteil-Sprites (Wagenkästen, Drehgestelle, Panzerwannen) |
| `<stadt>/raw/` | alle Fahrzeug-Sprites in Originalausrichtung (Front unten) |
| `g24_summary.json` | ausgelesene Fahrzeugtabellen (`car_info`) |
| `real-vehicles/` | Links zu realen Vorbildern (keine Fotos) |

Stadtkürzel: `c1` Liberty City, `c2` San Andreas, `c3` Vice City.
