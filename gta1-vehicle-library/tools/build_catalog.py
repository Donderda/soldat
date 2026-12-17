#!/usr/bin/env python3
"""Erzeugt docs/VEHICLE_CATALOG.md aus data/vehicles.json (+ data/sprite_metrics.json)."""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
GROUPS = [
    ("road", "Straßenfahrzeuge und Zweiräder"),
    ("commercial", "Nutzfahrzeuge"),
    ("emergency", "Einsatz- und Militärfahrzeuge"),
    ("rail", "Schienenfahrzeuge"),
    ("water", "Wasserfahrzeuge"),
    ("air", "Luftfahrzeuge"),
]
CITY = {"T": "●", "M": "M", "D": "D", "?": "?", "": "–"}


def size(v: dict, metrics: dict) -> str:
    for ref in v["top_view_refs"]:
        m = metrics.get(ref)
        if m:
            return f"{m['length_px']}×{m['width_px']} px<br>{m['length_m']:.2f}×{m['width_m']:.2f} m"
    return "**fehlt**"


def main() -> None:
    data = json.loads((ROOT / "data/vehicles.json").read_text(encoding="utf-8"))
    mpath = ROOT / "data/sprite_metrics.json"
    metrics = json.loads(mpath.read_text(encoding="utf-8"))["sprites"] if mpath.exists() else {}
    vs = data["vehicles"]
    out: list[str] = []
    w = out.append
    w("# GTA 1 – Fahrzeugkatalog\n")
    w("> Automatisch erzeugt aus `data/vehicles.json` mit `python3 tools/build_catalog.py`. "
      "Änderungen bitte in der JSON-Datei vornehmen.\n")
    w("## 1. Umfang und Methode\n")
    w("Grundlage ist ausschließlich das **ursprüngliche Grand Theft Auto (DMA Design, 1997, PC-Fassung)** "
      "mit den drei Städten Liberty City (STYLE001), San Andreas (STYLE002) und Vice City (STYLE003). "
      "Die Erweiterungen *London 1969/1961*, *GTA 2* und spätere Teile sind ausgeschlossen. "
      "Namen aus späteren Teilen (z. B. Stallion, Bulldog, Itali GTB) wurden **nur** übernommen, wenn sie in "
      "den GTA-1-Spieldaten selbst stehen.\n")
    w("Die Fahrzeugliste wurde aus drei unabhängigen Quellen gegengeprüft:\n")
    w("1. **Spieltext `ENGLISH.FXT`** (Q1): alle Fahrzeugnamen mit interner Typ-ID `[carN]`. Das ist die maßgebliche Liste.")
    w("2. **Fahrzeugtyp-Tabelle der Community-Referenz von 1997** (Q2): Typen 0–106, Demo-Verfügbarkeit, frühe Zuordnung realer Vorbilder.")
    w("3. **Stadt-Stile** (Q3 Area GTA, Q4 aus STYLE00x.G24 ausgelesen): welche Fahrzeuge in welcher Stadt vorkommen.\n")
    w("Draufsichten (Original-Sprites) dienen als Referenz für die Silhouette. Sie werden nur lokal "
      "abgelegt (`tools/fetch_references.py`) und nicht eingecheckt. Eingecheckt werden nur abgeleitete "
      "Messwerte (`data/sprite_metrics.json`, Maßstab 0,075 m/px).\n")
    w("Nicht geprüft: Abweichungen der PlayStation-Fassung. Die PC-Daten sind die Referenz.\n")

    w("## 2. Legende\n")
    w("| Symbol | Bedeutung |\n|---|---|")
    w("| ● | Fahrzeugtyp des Stadtstils (Straßenverkehr bzw. regulär im Spiel) |")
    w("| M | nur Mission/Spezialfahrzeug |")
    w("| D | nur im Datenbestand (FXT/Typtabelle), Vorkommen im Spiel nicht belegt |")
    w("| ? | unklar, Prüfung an den STYLE-Dateien nötig |")
    w("| – | nicht vorhanden |\n")
    w("**Status des Vorbilds:** *gesichert* = eindeutige Form und mehrere übereinstimmende Quellen · "
      "*wahrscheinlich* = eine Quelle plus klares Namenswortspiel bzw. eindeutiger Fahrzeugtyp · "
      "*vermutet* = eine Quelle oder nur der Name · *umstritten* = Quellen widersprechen sich · "
      "*offen* = kein Vorbild belegt. Details und Begründungen: `REAL_VEHICLE_REFERENCES.md`.\n")
    w("**Draufsicht:** Spritemaß Länge×Breite in Pixeln und im Projektmaßstab. „fehlt“ = keine Draufsicht "
      "in den frei verfügbaren Quellen; vor der Modellierung aus den Originaldateien entnehmen (siehe Abschnitt 6).\n")

    n_proto = sum(v["prototype"] for v in vs)
    w("## 3. Übersicht\n")
    w(f"* **{len(vs)} Modelleinheiten** (je eine Blender-Datei), entstanden aus "
      f"{len({f for v in vs for f in v['fxt']})} Typ-IDs der Spieldaten. Gleichnamige Fahrzeuge mit deutlich "
      "anderer Silhouette (Penetrator, Pickup) sind getrennt; Stadtvarianten mit gleicher Silhouette sind Lackierungsvarianten.")
    for key, title in GROUPS:
        sub = [v for v in vs if v["group"] == key]
        w(f"* {title}: {len(sub)}")
    w(f"* Prototypen (Phase 5): {', '.join(v['name'] for v in vs if v['prototype'])} ({n_proto})")
    w(f"* Fehlende Draufsichten: {', '.join(v['name'] for v in vs if not any(r in metrics for r in v['top_view_refs']))}\n")

    w("## 4. Fahrzeugdatenbank\n")
    for key, title in GROUPS:
        sub = [v for v in vs if v["group"] == key]
        w(f"### 4.{GROUPS.index((key, title)) + 1} {title}\n")
        w("| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |")
        w("|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|")
        for i, v in enumerate(sub, 1):
            c = v["cities"]
            rv = v["real_vehicle"]
            src = sorted(set(rv["sources"]) | set(v["city_sources"]) | {"Q1"})
            name = f"**{v['name']}**" + (" ★" if v["prototype"] else "")
            w(f"| {i} | {name}<br>`{v['id']}` | {', '.join(v['fxt'])} | {v['category']} | "
              f"{CITY[c['liberty_city']]} | {CITY[c['san_andreas']]} | {CITY[c['vice_city']]} | {v['ingame_status']} | "
              f"{size(v, metrics)} | {rv['candidate']} | *{rv['status']}* | {', '.join(src)} | {v['notes']} |")
        w("")
    w("★ = Prototyp\n")

    w("## 5. Sonderrecherchen\n")
    w("### 5.1 Motorräder und Zweiräder\n")
    w("Belegt sind genau **zwei motorisierte Zweiräder**:\n")
    w("| | Bike (`car3`) | Superbike (`car41`) |\n|---|---|---|")
    w("| Bauart | Cruiser/Chopper mit tiefer Sitzbank, breitem Lenker und Tropfentank | Sportmaschine mit Vollverkleidung, Stummellenker und Höckersitz |")
    w("| Vorbild (Q2) | Harley-Davidson (*vermutet*) | Kawasaki Ninja (*vermutet*) |")
    w("| Vorkommen | alle drei Städte im Verkehr (Q3); Missionen LC [1021] und VC [3016]–[3027] | geparkt auf Law Island, LC (Q2); in der SA-Demo platzierbar |")
    w("| Draufsicht | `c1_bike` (37×21 px) | fehlt, aus STYLE001.G24 entnehmen |")
    w("| Besonderheit | im Original 13 Neigungsstufen-Sprites je Typ (Q4) → Modell erhält eine Neige-Achse (Pivot am Reifenaufstandspunkt) | wie Bike |\n")
    w("Modellierungsbausteine (beide Typen): Vorder- und Hinterrad als **separate Objekte**, Gabel plus Lenker als "
      "lenkbare Gruppe (Pivot auf der Lenkachse), Tank, Sitzbank, Motorblock, Auspuff (Cruiser: zwei "
      "Schalldämpfer rechts, Superbike: ein Endtopf), Scheinwerfer und Rücklicht. Für die Erkennbarkeit in der "
      "Schrägansicht von oben werden Tank, Sitzbank und Lenker etwas überbreit angelegt.\n")
    w("**Fahrräder und sonstige Zweiräder:** In der FXT-Namensliste (Q1) und in der Typtabelle 0–106 (Q2) gibt es "
      "**kein Fahrrad**, keinen Roller und kein Moped. „Bike“ bezeichnet laut Sprite und Q2 ein Motorrad. "
      "Fahrräder werden daher **nicht** aufgenommen.\n")
    w("### 5.2 Schienenfahrzeuge\n")
    w("* **Train (`car11`)**: elektrischer Personenzug auf einer Ringlinie mit unter- und oberirdischen Bahnhöfen "
      "(Q1 Hilfetext: *„Mind the gap – and those electric lines“*; Missionen [1127]–[1130], [1370]–[1372]). "
      "Es gibt Draufsichten für LC (blau) und VC (rot), beide mit gleicher Silhouette von 124×40 px ≈ 9,3×3,0 m. "
      "Die Draufsicht zeigt einen **Personentriebwagen** mit Dachlüftern und Fensterbändern, keine Diesellok. Die "
      "Wiki-Angabe „EMD F40PH“ (Q6) passt deshalb nicht und gilt als umstritten.")
    w("* Zugaufbau: Im Original fahren mehrere Wagen hintereinander. Die Bibliothek liefert deshalb einen "
      "**Führungstriebwagen** (mit Führerstand, Front- und Rücklichtern) und einen **Mittelwagen**, "
      "beide aus gemeinsamen Komponenten: Drehgestell, Radsatz, Kupplung, Türen, Fenster, Dachlüfter und Stromabnehmerschuh. "
      "Ob das Original eigene Sprites für End- und Mittelwagen hat, wird an STYLE001.G24 geprüft (offener Punkt).")
    w("* **Güterwagen:** kommen im Spiel nicht vor und werden nicht modelliert.")
    w("* **Tram (`car12`)**: nur San Andreas (Q2). Das Aussehen ist nicht belegt; die Draufsicht muss aus STYLE002.G24 kommen.\n")
    w("### 5.3 Wasser- und Luftfahrzeuge\n")
    w("* **Boat (`car13`)**: einziges Boot; für den Spieler nicht steuerbar, tritt in Missionen auf.")
    w("* **Helicopter (Typ 88)**: im Datenbestand vorhanden, ohne FXT-Namen; im regulären Spiel ungenutzt. "
      "Wird wegen des Vollständigkeitsziels modelliert und im Katalog entsprechend gekennzeichnet.")
    w("* Flugzeuge kommen nicht vor.\n")

    w("## 6. Offene Punkte\n")
    w("1. **Fehlende Draufsichten** (siehe Übersicht): Sie liegen nur in den Original-STYLE-Dateien. GTA 1 wurde 2002 "
      "von Rockstar kostenlos freigegeben. Die Dateien lassen sich lokal mit einem G24-Leser auslesen; nur als Referenz, ohne Weitergabe.")
    w("2. Zuordnung der drei Juggernaut-IDs (Zugmaschine bzw. Auflieger) an STYLE-Daten bestätigen.")
    w("3. Panther: Vorkommen in Vice City bestätigen (Typ im Stil vorhanden, aber nicht in Verkehrsliste).")
    w("4. Breakdown Truck, APC, Helicopter: Prüfen, ob sie irgendwo im regulären Spiel vorkommen (Missionsskripte `MISSION.INI`).")
    w("5. Abweichungen der PlayStation-Fassung.\n")

    w("## 7. Quellen\n")
    for k, s in data["sources"].items():
        w(f"* **{k}** – [{s['title']}]({s['url']}) – {s['kind']}")
    w("")
    (ROOT / "docs/VEHICLE_CATALOG.md").write_text("\n".join(out), encoding="utf-8")
    print("docs/VEHICLE_CATALOG.md geschrieben")
    build_references(data)


ORDER = ["gesichert", "wahrscheinlich", "vermutet", "umstritten", "offen"]


def build_references(data: dict) -> None:
    out: list[str] = []
    w = out.append
    w("# Reale Fahrzeugvorbilder\n")
    w("> Automatisch erzeugt aus `data/vehicles.json` (`python3 tools/build_catalog.py`).\n")
    w("## Grundsätze\n")
    w("* DMA Design hat keine offiziellen Vorbilder genannt. Jede Zuordnung ist eine **Interpretation**.")
    w("* **Maßgeblich für die Geometrie ist die GTA-1-Draufsicht**, nicht das reale Fahrzeug. Das Vorbild liefert nur, "
      "was die Draufsicht nicht zeigt: Seitenprofil, Höhen, Fensterlinie, Front und Heck.")
    w("* Bei *umstritten* gilt das Vorbild, das zur Draufsicht passt (Silhouette, Haubenschlitze, Spoiler, Dachform). "
      "Die Entscheidung wird in der technischen Dokumentation des Modells festgehalten.")
    w("* Es werden keine Herstellerlogos, Markennamen oder Originalfotos in Modelle oder Texturen übernommen.")
    w("* Reale Referenzfotos werden nur verlinkt, nicht im Repository abgelegt.\n")
    w("## Statusstufen\n")
    w("| Status | Kriterium |\n|---|---|")
    w("| gesichert | eindeutige Form in der Draufsicht und mindestens zwei übereinstimmende Quellen |")
    w("| wahrscheinlich | eine Quelle plus eindeutiges Namenswortspiel oder eindeutiger Fahrzeugtyp |")
    w("| vermutet | nur eine Quelle oder nur der Name |")
    w("| umstritten | Quellen widersprechen sich |")
    w("| offen | kein Vorbild belegt; das Modell folgt allein der Draufsicht und dem Fahrzeugtyp |\n")
    groups: dict[str, list[dict]] = {k: [] for k in ORDER}
    for v in data["vehicles"]:
        st = v["real_vehicle"]["status"].split(" ")[0]
        groups.setdefault(st, []).append(v)
    for st in ORDER:
        if not groups.get(st):
            continue
        w(f"## {st.capitalize()} ({len(groups[st])})\n")
        w("| Fahrzeug | Vorbild | Quellen | Begründung / Hinweise |\n|---|---|---|---|")
        for v in groups[st]:
            rv = v["real_vehicle"]
            w(f"| **{v['name']}** | {rv['candidate']} ({rv['status']}) | {', '.join(rv['sources']) or '–'} | {v['notes'] or '–'} |")
        w("")
    w("## Quellen\n")
    for k, s in data["sources"].items():
        w(f"* **{k}** – [{s['title']}]({s['url']})")
    w("")
    (ROOT / "docs/REAL_VEHICLE_REFERENCES.md").write_text("\n".join(out), encoding="utf-8")
    print("docs/REAL_VEHICLE_REFERENCES.md geschrieben")


if __name__ == "__main__":
    main()
