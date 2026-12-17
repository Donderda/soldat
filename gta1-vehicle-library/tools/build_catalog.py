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
CITY = {"T": "●", "M": "M", "S": "S", "D": "D", "?": "?", "": "–"}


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
    w("Die Fahrzeugliste stützt sich auf die **Originaldateien des Spiels** und wurde mit Community-Quellen gegengeprüft:\n")
    w("1. **Spieltext `ENGLISH.FXT`** (Q1): alle Fahrzeugnamen mit interner Typ-ID `[carN]`.")
    w("2. **Stildateien `STYLE001–003.G24`** (Q8): die Fahrzeugtabelle (`car_info`) jeder Stadt mit Typ, "
      "Fahrzeugklasse, Kollisionsmaßen, Cabrio-Flag sowie den Sprites. Sie entscheidet, **welches Fahrzeug in welcher Stadt vorkommt**, "
      "und liefert die Draufsichten.")
    w("3. **Community-Referenz von 1997** (Q2) und **Area GTA** (Q3): Demo-Verfügbarkeit, Verkehrsanteile, Missions- bzw. Spezialstatus, frühe Vorbild-Zuordnungen.\n")
    w("Die Originaldateien werden mit `tools/fetch_gta1_data.py` (archive.org) und `tools/g24_extract.py` nur lokal "
      "ausgelesen und nicht eingecheckt. Eingecheckt werden nur abgeleitete Zahlen: `data/vehicles.json` (Feld `g24`) und "
      "`data/sprite_metrics.json` (Maßstab 0,075 m/px, Front = +X).\n")
    w("Nicht geprüft: Abweichungen der PlayStation-Fassung. Die PC-Daten sind die Referenz.\n")

    w("## 2. Legende\n")
    w("| Symbol | Bedeutung |\n|---|---|")
    w("| ● | Fahrzeugtyp des Stadtstils (Straßenverkehr bzw. regulär im Spiel) |")
    w("| M | nur Mission/Spezialfahrzeug |")
    w("| S | im Stil enthalten (Fahrzeugtabelle und Sprite), im regulären Spiel ungenutzt |")
    w("| D | nur als Name im Spieltext, keine Fahrzeugdaten und kein Sprite |")
    w("| ? | unklar, Prüfung an den STYLE-Dateien nötig |")
    w("| – | nicht vorhanden |\n")
    w("**Status des Vorbilds:** *gesichert* = eindeutige Form und mehrere übereinstimmende Quellen · "
      "*wahrscheinlich* = eine Quelle plus klares Namenswortspiel bzw. eindeutiger Fahrzeugtyp · "
      "*vermutet* = eine Quelle oder nur der Name · *umstritten* = Quellen widersprechen sich · "
      "*offen* = kein Vorbild belegt. Details und Begründungen: `REAL_VEHICLE_REFERENCES.md`.\n")
    w("**Draufsicht:** Spritemaß Länge×Breite in Pixeln und im Projektmaßstab. „fehlt“ = keine Draufsicht "
      "in den Originaldaten (nur bei reinen FXT-Namen).\n")

    n_proto = sum(v["prototype"] for v in vs)
    w("## 3. Übersicht\n")
    w(f"* **{len(vs)} Modelleinheiten** (je eine Blender-Datei), entstanden aus "
      f"{len({f for v in vs for f in v['fxt']})} Typ-IDs der Spieldaten. Gleichnamige Fahrzeuge mit eigener "
      "Typ-ID und Silhouette (Penetrator, Pickup) sind getrennt. Stadtvarianten mit gleicher Silhouette werden Lackierungsvarianten, "
      "solche mit Detailunterschieden (Taxi, Squad Car, Bus) Karosserievarianten im selben Modell.")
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
    w("| Vorkommen | alle drei Städte (Q8); Missionen LC [1021] und VC [3016]–[3027] | alle drei Städte (Q8); geparkt auf Law Island, LC (Q2) |")
    w("| Draufsicht (Q8) | 38×16 px ≈ 2,9×1,2 m | 41×13 px ≈ 3,1×1,0 m |")
    w("| Besonderheit | im Original 13 Neigungsstufen-Sprites je Typ → Modell erhält eine Neige-Achse (Pivot am Reifenaufstandspunkt) | wie Bike |\n")
    w("Modellierungsbausteine (beide Typen): Vorder- und Hinterrad als **separate Objekte**, Gabel plus Lenker als "
      "lenkbare Gruppe (Pivot auf der Lenkachse), Tank, Sitzbank, Motorblock, Auspuff (Cruiser: zwei "
      "Schalldämpfer rechts, Superbike: ein Endtopf), Scheinwerfer und Rücklicht. Für die Erkennbarkeit in der "
      "Schrägansicht von oben werden Tank, Sitzbank und Lenker etwas überbreit angelegt.\n")
    w("**Fahrräder und sonstige Zweiräder:** In der FXT-Namensliste (Q1) und in der Typtabelle 0–106 (Q2) gibt es "
      "**kein Fahrrad**, keinen Roller und kein Moped; die Fahrzeugtabellen der drei Stile (Q8) enthalten nur die beiden "
      "Motorräder (Fahrzeugklasse 3). „Bike“ bezeichnet laut Sprite und Q2 ein Motorrad. "
      "Fahrräder werden daher **nicht** aufgenommen.\n")
    w("### 5.2 Schienenfahrzeuge\n")
    w("* **Train (`car11`)**: elektrischer Personenzug auf einer Ringlinie mit unter- und oberirdischen Bahnhöfen "
      "(Q1 Hilfetext: *„Mind the gap – and those electric lines“*; Missionen [1127]–[1130], [1370]–[1372]). "
      "Fahrzeugtyp in LC (blau) und VC (rot), gleiche Silhouette, ca. 125×40 px ≈ 9,4×3,0 m pro Wagen. "
      "Die Stildaten enthalten **zwei Wagenkästen** (Triebwagen mit Führerstand, Mittelwagen) und **drei Fahrwerks-/Drehgestell-Sprites**. "
      "Es handelt sich um elektrische Personentriebwagen, keine Diesellok; die Wiki-Angabe „EMD F40PH“ (Q6) passt nicht.")
    w("* Zugaufbau in der Bibliothek: **Triebwagen** (Führerstand, Front- und Rücklichter) und **Mittelwagen**, "
      "beide aus gemeinsamen Komponenten: Drehgestell, Radsatz, Kupplung, Türen, Fenster, Dachlüfter und Stromabnehmerschuh, "
      "einzeln exportierbar und zu Zugverbänden kombinierbar.")
    w("* **Güterwagen:** kommen im Spiel nicht vor und werden nicht modelliert.")
    w("* **Tram (`car12`)**: nur San Andreas (Q8), eigenes Sprite (langer Wagen mit Fensterreihe). Wird als eigenständiges Modell gebaut.\n")
    w("### 5.3 Wasser- und Luftfahrzeuge\n")
    w("* **Boat (`car13`)**: einziges Boot; für den Spieler nicht steuerbar, tritt in Missionen auf.")
    w("* **Helicopter (Typ 88)**: in allen drei Stilen mit Fahrzeugdaten und eigenem Sprite (rot), aber ohne FXT-Namen und "
      "im regulären Spiel ungenutzt (Q2). Wird wegen des Vollständigkeitsziels modelliert und gekennzeichnet.")
    w("* Flugzeuge kommen nicht vor.\n")

    w("## 6. Offene Punkte\n")
    w("1. Breakdown Truck und APC haben keine Fahrzeugdaten in den Stilen: Sie werden nach Fahrzeugtyp ohne Draufsicht modelliert. "
      "Für den APC ist zu prüfen, ob die zweite Panzerwanne (`tank_1`) zu ihm gehört.")
    w("2. Panzerturm: zugehöriges Sprite in den Stildaten identifizieren.")
    w("3. Abweichungen der PlayStation-Fassung (nicht Teil der Referenz).\n")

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
