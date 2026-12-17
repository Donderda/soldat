# Reale Fahrzeugvorbilder

> Automatisch erzeugt aus `data/vehicles.json` (`python3 tools/build_catalog.py`).

## Grundsätze

* DMA Design hat keine offiziellen Vorbilder genannt. Jede Zuordnung ist eine **Interpretation**.
* **Maßgeblich für die Geometrie ist die GTA-1-Draufsicht**, nicht das reale Fahrzeug. Das Vorbild liefert nur, was die Draufsicht nicht zeigt: Seitenprofil, Höhen, Fensterlinie, Front und Heck.
* Bei *umstritten* gilt das Vorbild, das zur Draufsicht passt (Silhouette, Haubenschlitze, Spoiler, Dachform). Die Entscheidung wird in der technischen Dokumentation des Modells festgehalten.
* Es werden keine Herstellerlogos, Markennamen oder Originalfotos in Modelle oder Texturen übernommen.
* Reale Referenzfotos werden nur verlinkt, nicht im Repository abgelegt.

## Statusstufen

| Status | Kriterium |
|---|---|
| gesichert | eindeutige Form in der Draufsicht und mindestens zwei übereinstimmende Quellen |
| wahrscheinlich | eine Quelle plus eindeutiges Namenswortspiel oder eindeutiger Fahrzeugtyp |
| vermutet | nur eine Quelle oder nur der Name |
| umstritten | Quellen widersprechen sich |
| offen | kein Vorbild belegt; das Modell folgt allein der Draufsicht und dem Fahrzeugtyp |

## Gesichert (3)

| Fahrzeug | Vorbild | Quellen | Begründung / Hinweise |
|---|---|---|---|
| **Bug** | Volkswagen Käfer (gesichert) | Q2, Q5 | Gleiche Silhouette in allen Städten; SA-Variante mit Hippie-Bemalung (Lackierungsvariante). |
| **Monster Bug** | VW Käfer auf Monstertruck-Fahrwerk (gesichert (Typ)) | Q3 | Q3 führt keine Verkehrswerte → Spezial-/Missionsfahrzeug. Riesige freistehende Räder prägen die Draufsicht. |
| **Model Car** | Ferngesteuertes Modellauto (gesichert (Typ)) | Q1 | Q1: 'Get that goddamn toy outta here!' (Lackiererei). |

## Wahrscheinlich (13)

| Fahrzeug | Vorbild | Quellen | Begründung / Hinweise |
|---|---|---|---|
| **Beast GTS** | Dodge Viper GTS (wahrscheinlich) | Q2 | Doppelte Rennstreifen im Sprite; Name 'GTS' = Viper GTS. LC blau, SA weinrot (gleiche Silhouette, IoU 1.00). |
| **4 X 4** | Jeep Wrangler (wahrscheinlich) | Q2 | Offener Aufbau mit Überrollbügel. |
| **Stallion** | Ford Mustang (wahrscheinlich) | Q2 | Namenswortspiel Stallion/Mustang; Rennstreifen. |
| **Impaler** | Chevrolet Impala (wahrscheinlich) | Q2 | – |
| **Porka Turbo** | Porsche 911 Turbo (wahrscheinlich (Marke) / vermutet (Modell)) | Q2 | Sprite zeigt offenes Fahrzeug. |
| **Thunderhead** | Ford Thunderbird (wahrscheinlich) | Q2 | – |
| **Stinger** | Chevrolet Corvette C3 Stingray (wahrscheinlich) | Q2 | – |
| **Love Wagon** | Volkswagen Typ 2 (Bulli) (wahrscheinlich (Typ)) | – | Q3 ohne Verkehrswerte → Spezial-/Missionsfahrzeug; Blumen-Bemalung. |
| **LeBonham** | Chrysler LeBaron (wahrscheinlich) | Q2 | – |
| **Brigham** | Cadillac Brougham (wahrscheinlich) | Q5 | – |
| **Bus** | US-Schulbus (Haubenbus Typ C) (wahrscheinlich (Typ)) | Q2 | SA: 'Jesus'-Lackierung (Q2), LC/VC: 'SCHOOL'-Schriftzug. |
| **Ambulance** | US-Rettungswagen mit Kofferaufbau (Typ III) (wahrscheinlich (Typ)) | – | – |
| **Fire Truck** | US-Drehleiterfahrzeug (wahrscheinlich (Typ)) | – | Drehleiter als separates, drehbares Bauteil. |

## Vermutet (26)

| Fahrzeug | Vorbild | Quellen | Begründung / Hinweise |
|---|---|---|---|
| **Penetrator (Liberty City)** | Porsche 356 A (Q7) / 'Porka mit Dach' (Q6) (vermutet) | Q6, Q7 | Andere Silhouette als SA/VC-Penetrator (IoU 0.88) → eigenes Modell. |
| **Penetrator (San Andreas/Vice City)** | Porsche 911 / 930 Turbo (1978) (vermutet) | Q6, Q7 | – |
| **Itali** | Ferrari (Modell offen) (vermutet) | Q2 | Q2 nennt nur 'Ferrari'. |
| **Itali GTO** | Ferrari 288 GTO (vermutet) | Q2 | Q2: 'Ferrari GTO'. |
| **Itali GTB** | Ferrari 348 GTS (Q5) / Ferrari GTB (Q2) (vermutet) | Q2, Q5 | – |
| **F-19** | Ferrari F40 (vermutet) | Q7 | Nur eine Quelle. |
| **Mundano** | Ford Probe (vermutet) | Q2 | Häufigster Verkehrswagen (11 %). |
| **Pickup (Liberty City)** | Chevrolet S-10 (vermutet) | Q2 | Andere Silhouette als SA/VC (IoU 0.90) → eigenes Modell. |
| **Pickup (San Andreas/Vice City)** | Ford Ranger (vermutet) | Q2 | – |
| **Porka** | Porsche (Modell offen) (vermutet) | Q2 | – |
| **Challenger** | Dodge Challenger (vermutet) | – | Nur Namensgleichheit; Q2 ohne Angabe. |
| **Limousine** | Stretch-Lincoln Town Car / Cadillac (Typ) (vermutet) | – | SA-Variante mit Drachen-Lackierung (Q2: 'dragon'). |
| **Portsmouth** | Ford Crown Victoria (Q2); Name verweist auf Plymouth (vermutet) | Q2 | Prototyp für die Klasse Limousine. |
| **Regal** | Buick LeSabre (Q2) / Buick Regal (Name) (vermutet) | Q2 | – |
| **Classic** | Rolls-Royce (vermutet) | Q2 | – |
| **Mamba** | Ford Taurus (vermutet) | Q2 | – |
| **Vulture** | Ford Fairlane 1968 (vermutet) | Q5 | Nur eine Quelle. |
| **Panther** | Jaguar XK (vermutet) | Q6 | Fahrzeugtyp in STYLE003 (Q4), aber nicht in Q3-Verkehrsliste; keine Draufsicht in Q3. |
| **29 Special** | Bugatti Type 50 (1931) (vermutet) | Q5 | – |
| **Hotrod** | Ford-Hot-Rod der 1930er (Typ) (vermutet) | – | – |
| **Bike** | Harley-Davidson (vermutet (Modell) / wahrscheinlich (Typ)) | Q2 | Missionen mit Motorrad (Q1 [1021], [3016]). 13 Neigungsstufen-Sprites im Original. |
| **Superbike** | Kawasaki Ninja (vermutet) | Q2 | Q2: geparkt auf Law Island (LC); in SA-Demo verfügbar. Keine Draufsicht in Q3. |
| **Transit Van** | Ford Transit / Ford E-Series (Namensanklang) (vermutet) | – | Draufsicht nur für SA in Q3. |
| **Juggernaut** | US-Hauben-Sattelzugmaschine (Kenworth/Peterbilt-Typ) (vermutet) | – | Drei IDs = Zugmaschine und Aufliegervarianten; LC-Missionsvariante mit Sprengstoff-Auflieger (c1_explosives). Zugmaschine und Auflieger separat exportierbar. |
| **Coach** | US-Reisebus (Greyhound/MCI-Typ) (vermutet) | – | – |
| **Squad Car** | US-Streifenwagen (Crown-Victoria-/Caprice-Typ) (vermutet) | – | Stadtspezifische Lackierung und Beschriftung (IoU 0.94). |

## Umstritten (6)

| Fahrzeug | Vorbild | Quellen | Begründung / Hinweise |
|---|---|---|---|
| **Counthash** | Lamborghini Countach (Name) / Lamborghini Diablo (Q5) (umstritten) | Q2, Q5 | Q2 nennt nur 'Lamborghini'. Keilform; Entscheidung anhand der Draufsicht. |
| **Jugular** | Jaguar (Q2, Namenswortspiel) / Mercedes-Benz 300 SL 1954 (Q5) (umstritten) | Q2, Q5 | Runde 50er-Jahre-Form. |
| **Cossie** | Ford Escort RS Cosworth (Q6) / Chevrolet Camaro (Q2) (umstritten) | Q2, Q6 | 'Cossie' = brit. Slang für Cosworth; Q6 nennt Doppel-Haubenschlitze und Walfischflossen-Heckflügel → Escort RS Cosworth bevorzugt. |
| **Bulldog** | Ford Escort (Q2) / Aston Martin DB7 (Q5) (umstritten) | Q2, Q5 | Name erinnert an Aston-Martin-Bulldog-Konzept (1980). |
| **Stinger Z29** | Corvette (Q2: 'Vette Z29') / Chevrolet Camaro Z28 (Namensanklang) (umstritten) | Q2 | – |
| **Train** | NYC-Subway- bzw. Miami-Metrorail-artiger Triebwagen (Q6 nennt EMD F40PH – passt nicht zum Sprite) (umstritten) | Q1, Q6 | Q1: 'Enter a train like a car. Mind the gap – and those electric lines.' Ringlinie mit Bahnhöfen. LC blau, VC rot. |

## Offen (13)

| Fahrzeug | Vorbild | Quellen | Begründung / Hinweise |
|---|---|---|---|
| **Speeder** | offen (Hypothese: Porsche 356 Speedster) (offen) | – | – |
| **Flamer** | offen (offen) | – | Flammen-Dekor. |
| **Roadster** | offen (offen) | – | Keine Draufsicht in Q3 – Sprite muss aus STYLE002.G24 entnommen werden. |
| **Taxi** | generische US-Limousine (offen) | – | Häufigstes Fahrzeug in LC (20 %). Stadtspezifische Lackierungen (IoU 0.95–0.97). |
| **TV Van** | generischer Kastenwagen mit Satellitenschüssel (offen) | – | – |
| **Repair Van** | generischer Kastenwagen (offen) | – | – |
| **Tanker** | generischer US-Tanksattelzug (offen) | – | Keine Draufsicht in Q3. |
| **Breakdown Truck** | generischer US-Abschleppwagen (offen) | Q2 | In FXT und Typtabelle vorhanden; Q2: in beiden Demos nicht platzierbar; in keiner Stadt-Liste (Q3/Q4). Vorkommen im Spiel nicht belegt. |
| **APC** | offen (Q2: 'SWAT van?') (offen) | Q2 | In FXT/Typtabelle; Q2: in beiden Demos nicht verfügbar. Sprite existiert laut Q4 (Index 941). Vorkommen im Spiel nicht belegt. |
| **Tank** | generischer Kampfpanzer (offen) | – | Drehbarer Turm; Q1: 'What do I look like? The military?' (Lackiererei). |
| **Tram** | offen (Hypothese: San-Francisco-Cable-Car) (offen) | Q2 | Q2: in der San-Andreas-Demo platzierbar (rot), Zug nur in LC-Demo. Keine Draufsicht in Q3 – Sprite aus STYLE002.G24 nötig. |
| **Boat** | rotes Sportboot (Typ) (offen) | Q1, Q3 | Q3: 'nicht betretbar'. Missionen: Geldübergabe an der Eaglewood-Brücke (Q1 [1283]), No Chins Boot (Q1 [2080]/[2082]). |
| **Helicopter** | offen (offen) | Q2, Q4 | Typ 88 ohne FXT-Eintrag; Q2: nur per manuell ergänztem FXT-Eintrag nutzbar ('fährt wie ein LKW'); Sprite im BUS-Bereich der G24 (Q4). |

## Quellen

* **Q1** – [ENGLISH.FXT – Originaltextdatei von GTA 1 (PC), Textdump](https://github.com/bramus/gta-js-resources/blob/HEAD/data/daniel-marschall/files/GTADATA/ENGLISH_FXT.TXT)
* **Q2** – [Unofficial GTA Reference: Dat_Cars & Obj_PARKED (ZyNTaX, schu, N. Weiler, C. Turner, BMG, M. Mendelsohn; Stand 21.12.1997)](https://github.com/bramus/gta-js-resources/blob/HEAD/data/reference/Dat_Cars.html)
* **Q3** – [Area GTA (gta-rdy.jp) – GTA Car Database inkl. Draufsicht-Sprites](https://github.com/bramus/gta-js-resources/blob/HEAD/data/gta-rdy-jp/gta1/cars.html)
* **Q4** – [VBGAMER45/gta1-webedition – carNames.ts (aus STYLE00x.G24 ausgelesene Fahrzeugtypen je Stadt)](https://github.com/VBGAMER45/gta1-webedition/blob/HEAD/src/data/carNames.ts)
* **Q5** – [IGCD.net – Grand Theft Auto (1997), Fahrzeugliste](https://www.igcd.net/game.php?id=248048)
* **Q6** – [GTA Wiki (Fandom) – Einzelartikel (Cossie, Panther, Penetrator, Train)](https://gta.fandom.com/wiki/Vehicles_in_GTA_(1997_game))
* **Q7** – [GTAForums – 'Vehicles of GTA 1/London 1961 & 1969'](https://gtaforums.com/topic/917242-vehicles-of-gta-1london-1961-1969/)
