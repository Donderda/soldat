# Referenzen

Dieses Verzeichnis enthält **lokal** heruntergeladene Referenzbilder. Sie sind nicht im Repository
eingecheckt (siehe `.gitignore`), weil die Originalgrafiken urheberrechtlich geschützt sind
(© DMA Design / Rockstar Games).

```bash
python3 tools/fetch_references.py      # lädt GTA-1-Draufsichten nach references/<stadt>/
python3 tools/sprite_metrics.py        # erzeugt data/sprite_metrics.json (nur Messwerte)
```

| Ordner | Inhalt |
|---|---|
| `liberty-city/` | Draufsichten aus Stil 1 (Präfix `c1_`) |
| `san-andreas/` | Draufsichten aus Stil 2 (Präfix `c2_`) |
| `vice-city/` | Draufsichten aus Stil 3 (Präfix `c3_`) |
| `special/` | stadtübergreifende Fahrzeuge (Präfix `cs_`: Polizei, Krankenwagen, Feuerwehr, Panzer, Zug, Boot) |
| `real-vehicles/` | Quellen zu realen Vorbildern (nur Links, siehe `SOURCES.md`) |
