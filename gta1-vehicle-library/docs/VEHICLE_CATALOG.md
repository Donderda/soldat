# GTA 1 – Fahrzeugkatalog

> Automatisch erzeugt aus `data/vehicles.json` mit `python3 tools/build_catalog.py`. Änderungen bitte in der JSON-Datei vornehmen.

## 1. Umfang und Methode

Grundlage ist ausschließlich das **ursprüngliche Grand Theft Auto (DMA Design, 1997, PC-Fassung)** mit den drei Städten Liberty City (STYLE001), San Andreas (STYLE002) und Vice City (STYLE003). Die Erweiterungen *London 1969/1961*, *GTA 2* und spätere Teile sind ausgeschlossen. Namen aus späteren Teilen (z. B. Stallion, Bulldog, Itali GTB) wurden **nur** übernommen, wenn sie in den GTA-1-Spieldaten selbst stehen.

Die Fahrzeugliste wurde aus drei unabhängigen Quellen gegengeprüft:

1. **Spieltext `ENGLISH.FXT`** (Q1): alle Fahrzeugnamen mit interner Typ-ID `[carN]`. Das ist die maßgebliche Liste.
2. **Fahrzeugtyp-Tabelle der Community-Referenz von 1997** (Q2): Typen 0–106, Demo-Verfügbarkeit, frühe Zuordnung realer Vorbilder.
3. **Stadt-Stile** (Q3 Area GTA, Q4 aus STYLE00x.G24 ausgelesen): welche Fahrzeuge in welcher Stadt vorkommen.

Draufsichten (Original-Sprites) dienen als Referenz für die Silhouette. Sie werden nur lokal abgelegt (`tools/fetch_references.py`) und nicht eingecheckt. Eingecheckt werden nur abgeleitete Messwerte (`data/sprite_metrics.json`, Maßstab 0,075 m/px).

Nicht geprüft: Abweichungen der PlayStation-Fassung. Die PC-Daten sind die Referenz.

## 2. Legende

| Symbol | Bedeutung |
|---|---|
| ● | Fahrzeugtyp des Stadtstils (Straßenverkehr bzw. regulär im Spiel) |
| M | nur Mission/Spezialfahrzeug |
| D | nur im Datenbestand (FXT/Typtabelle), Vorkommen im Spiel nicht belegt |
| ? | unklar, Prüfung an den STYLE-Dateien nötig |
| – | nicht vorhanden |

**Status des Vorbilds:** *gesichert* = eindeutige Form und mehrere übereinstimmende Quellen · *wahrscheinlich* = eine Quelle plus klares Namenswortspiel bzw. eindeutiger Fahrzeugtyp · *vermutet* = eine Quelle oder nur der Name · *umstritten* = Quellen widersprechen sich · *offen* = kein Vorbild belegt. Details und Begründungen: `REAL_VEHICLE_REFERENCES.md`.

**Draufsicht:** Spritemaß Länge×Breite in Pixeln und im Projektmaßstab. „fehlt“ = keine Draufsicht in den frei verfügbaren Quellen; vor der Modellierung aus den Originaldateien entnehmen (siehe Abschnitt 6).

## 3. Übersicht

* **61 Modelleinheiten** (je eine Blender-Datei), entstanden aus 67 Typ-IDs der Spieldaten. Gleichnamige Fahrzeuge mit deutlich anderer Silhouette (Penetrator, Pickup) sind getrennt; Stadtvarianten mit gleicher Silhouette sind Lackierungsvarianten.
* Straßenfahrzeuge und Zweiräder: 44
* Nutzfahrzeuge: 8
* Einsatz- und Militärfahrzeuge: 5
* Schienenfahrzeuge: 2
* Wasserfahrzeuge: 1
* Luftfahrzeuge: 1
* Prototypen (Phase 5): Beast GTS, Portsmouth, Train (3)
* Fehlende Draufsichten: Roadster, Panther, Superbike, Tanker, Breakdown Truck, APC, Tram, Helicopter

## 4. Fahrzeugdatenbank

### 4.1 Straßenfahrzeuge und Zweiräder

| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |
|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|
| 1 | **Beast GTS** ★<br>`beast_gts` | car0, car53 | Sportwagen | ● | ● | – | fahrbar | 64×33 px<br>4.80×2.48 m | Dodge Viper GTS | *wahrscheinlich* | Q1, Q2, Q3, Q4 | Doppelte Rennstreifen im Sprite; Name 'GTS' = Viper GTS. LC blau, SA weinrot (gleiche Silhouette, IoU 1.00). |
| 2 | **Bug**<br>`bug` | car1 | Kleinwagen | ● | ● | ● | fahrbar | 63×29 px<br>4.72×2.17 m | Volkswagen Käfer | *gesichert* | Q1, Q2, Q3, Q4, Q5 | Gleiche Silhouette in allen Städten; SA-Variante mit Hippie-Bemalung (Lackierungsvariante). |
| 3 | **Monster Bug**<br>`monster_bug` | car71 | Spezialfahrzeug (Monstertruck) | – | M | – | fahrbar (Spezial) | 61×45 px<br>4.58×3.38 m | VW Käfer auf Monstertruck-Fahrwerk | *gesichert (Typ)* | Q1, Q3, Q4 | Q3 führt keine Verkehrswerte → Spezial-/Missionsfahrzeug. Riesige freistehende Räder prägen die Draufsicht. |
| 4 | **Counthash**<br>`counthash` | car2 | Sportwagen | ● | – | – | fahrbar | 63×36 px<br>4.72×2.70 m | Lamborghini Countach (Name) / Lamborghini Diablo (Q5) | *umstritten* | Q1, Q2, Q3, Q4, Q5 | Q2 nennt nur 'Lamborghini'. Keilform; Entscheidung anhand der Draufsicht. |
| 5 | **Penetrator (Liberty City)**<br>`penetrator_lc` | car14 | Sportwagen | ● | – | – | fahrbar | 60×31 px<br>4.50×2.33 m | Porsche 356 A (Q7) / 'Porka mit Dach' (Q6) | *vermutet* | Q1, Q3, Q4, Q6, Q7 | Andere Silhouette als SA/VC-Penetrator (IoU 0.88) → eigenes Modell. |
| 6 | **Penetrator (San Andreas/Vice City)**<br>`penetrator` | car74 | Sportwagen | – | ● | ● | fahrbar | 62×33 px<br>4.65×2.48 m | Porsche 911 / 930 Turbo (1978) | *vermutet* | Q1, Q3, Q4, Q6, Q7 |  |
| 7 | **Itali**<br>`itali` | car17 | Sportwagen | ● | – | – | fahrbar | 60×33 px<br>4.50×2.48 m | Ferrari (Modell offen) | *vermutet* | Q1, Q2, Q3, Q4 | Q2 nennt nur 'Ferrari'. |
| 8 | **Itali GTO**<br>`itali_gto` | car66 | Sportwagen | – | ● | – | fahrbar | 62×34 px<br>4.65×2.55 m | Ferrari 288 GTO | *vermutet* | Q1, Q2, Q3, Q4 | Q2: 'Ferrari GTO'. |
| 9 | **Itali GTB**<br>`itali_gtb` | car82 | Sportwagen | – | – | ● | fahrbar | 62×36 px<br>4.65×2.70 m | Ferrari 348 GTS (Q5) / Ferrari GTB (Q2) | *vermutet* | Q1, Q2, Q3, Q4, Q5 |  |
| 10 | **F-19**<br>`f19` | car77 | Sportwagen | – | – | ● | fahrbar | 64×34 px<br>4.80×2.55 m | Ferrari F40 | *vermutet* | Q1, Q3, Q4, Q7 | Nur eine Quelle. |
| 11 | **Mundano**<br>`mundano` | car18, car54 | Sportcoupé | ● | ● | ● | fahrbar | 62×35 px<br>4.65×2.62 m | Ford Probe | *vermutet* | Q1, Q2, Q3, Q4 | Häufigster Verkehrswagen (11 %). |
| 12 | **4 X 4**<br>`four_by_four` | car19 | Geländewagen | ● | ● | ● | fahrbar | 60×27 px<br>4.50×2.02 m | Jeep Wrangler | *wahrscheinlich* | Q1, Q2, Q3, Q4 | Offener Aufbau mit Überrollbügel. |
| 13 | **Stallion**<br>`stallion` | car21 | Muscle Car | ● | – | – | fahrbar | 64×31 px<br>4.80×2.33 m | Ford Mustang | *wahrscheinlich* | Q1, Q2, Q3, Q4 | Namenswortspiel Stallion/Mustang; Rennstreifen. |
| 14 | **Impaler**<br>`impaler` | car25, car87 | Muscle Car / Full-Size | ● | – | ● | fahrbar | 64×30 px<br>4.80×2.25 m | Chevrolet Impala | *wahrscheinlich* | Q1, Q2, Q3, Q4 |  |
| 15 | **Jugular**<br>`jugular` | car26 | Oldtimer-Sportwagen | ● | – | ● | fahrbar | 64×32 px<br>4.80×2.40 m | Jaguar (Q2, Namenswortspiel) / Mercedes-Benz 300 SL 1954 (Q5) | *umstritten* | Q1, Q2, Q3, Q4, Q5 | Runde 50er-Jahre-Form. |
| 16 | **Pickup (Liberty City)**<br>`pickup_lc` | car27 | Pickup | ● | – | – | fahrbar | 64×32 px<br>4.80×2.40 m | Chevrolet S-10 | *vermutet* | Q1, Q2, Q3, Q4 | Andere Silhouette als SA/VC (IoU 0.90) → eigenes Modell. |
| 17 | **Pickup (San Andreas/Vice City)**<br>`pickup` | car65 | Pickup | – | ● | ● | fahrbar | 64×37 px<br>4.80×2.77 m | Ford Ranger | *vermutet* | Q1, Q2, Q3, Q4 |  |
| 18 | **Porka Turbo**<br>`porka_turbo` | car28 | Sportwagen / Cabrio | ● | – | – | fahrbar | 62×35 px<br>4.65×2.62 m | Porsche 911 Turbo | *wahrscheinlich (Marke) / vermutet (Modell)* | Q1, Q2, Q3, Q4 | Sprite zeigt offenes Fahrzeug. |
| 19 | **Porka**<br>`porka` | car62 | Sportwagen | – | ● | ● | fahrbar | 62×32 px<br>4.65×2.40 m | Porsche (Modell offen) | *vermutet* | Q1, Q2, Q3, Q4 |  |
| 20 | **Cossie**<br>`cossie` | car29 | Sportwagen (Rallye-Homologation) | ● | – | ● | fahrbar | 63×36 px<br>4.72×2.70 m | Ford Escort RS Cosworth (Q6) / Chevrolet Camaro (Q2) | *umstritten* | Q1, Q2, Q3, Q4, Q6 | 'Cossie' = brit. Slang für Cosworth; Q6 nennt Doppel-Haubenschlitze und Walfischflossen-Heckflügel → Escort RS Cosworth bevorzugt. |
| 21 | **Bulldog**<br>`bulldog` | car31 | Sportcoupé | ● | ● | – | fahrbar | 62×34 px<br>4.65×2.55 m | Ford Escort (Q2) / Aston Martin DB7 (Q5) | *umstritten* | Q1, Q2, Q3, Q4, Q5 | Name erinnert an Aston-Martin-Bulldog-Konzept (1980). |
| 22 | **Challenger**<br>`challenger` | car34 | Muscle Car | ● | – | – | fahrbar | 64×30 px<br>4.80×2.25 m | Dodge Challenger | *vermutet* | Q1, Q3, Q4 | Nur Namensgleichheit; Q2 ohne Angabe. |
| 23 | **Limousine**<br>`limousine` | car35, car86 | Stretchlimousine | ● | ● | ● | fahrbar | 118×34 px<br>8.85×2.55 m | Stretch-Lincoln Town Car / Cadillac (Typ) | *vermutet* | Q1, Q3, Q4 | SA-Variante mit Drachen-Lackierung (Q2: 'dragon'). |
| 24 | **Portsmouth** ★<br>`portsmouth` | car58 | Limousine (Stufenheck) | ● | ● | – | fahrbar | 64×31 px<br>4.80×2.33 m | Ford Crown Victoria (Q2); Name verweist auf Plymouth | *vermutet* | Q1, Q2, Q3, Q4 | Prototyp für die Klasse Limousine. |
| 25 | **Regal**<br>`regal` | car70 | Limousine | ● | ● | ● | fahrbar | 64×30 px<br>4.80×2.25 m | Buick LeSabre (Q2) / Buick Regal (Name) | *vermutet* | Q1, Q2, Q3, Q4 |  |
| 26 | **Thunderhead**<br>`thunderhead` | car72 | Cabrio / Coupé | ● | – | ● | fahrbar | 60×29 px<br>4.50×2.17 m | Ford Thunderbird | *wahrscheinlich* | Q1, Q2, Q3, Q4 |  |
| 27 | **Stinger**<br>`stinger` | car76 | Sportwagen | ● | ● | ● | fahrbar | 63×33 px<br>4.72×2.48 m | Chevrolet Corvette C3 Stingray | *wahrscheinlich* | Q1, Q2, Q3, Q4 |  |
| 28 | **Stinger Z29**<br>`stinger_z29` | car79 | Muscle Car | – | ● | ● | fahrbar | 64×33 px<br>4.80×2.48 m | Corvette (Q2: 'Vette Z29') / Chevrolet Camaro Z28 (Namensanklang) | *umstritten* | Q1, Q2, Q3, Q4 |  |
| 29 | **Classic**<br>`classic` | car80 | Oldtimer / Luxuswagen | ● | – | ● | fahrbar | 62×33 px<br>4.65×2.48 m | Rolls-Royce | *vermutet* | Q1, Q2, Q3, Q4 |  |
| 30 | **Mamba**<br>`mamba` | car55 | Coupé | – | ● | – | fahrbar | 64×34 px<br>4.80×2.55 m | Ford Taurus | *vermutet* | Q1, Q2, Q3, Q4 |  |
| 31 | **Speeder**<br>`speeder` | car61 | Roadster / Cabrio | – | ● | – | fahrbar | 60×32 px<br>4.50×2.40 m | offen (Hypothese: Porsche 356 Speedster) | *offen* | Q1, Q3, Q4 |  |
| 32 | **Flamer**<br>`flamer` | car63 | Hot Rod / Custom | – | ● | – | fahrbar | 64×29 px<br>4.80×2.17 m | offen | *offen* | Q1, Q3, Q4 | Flammen-Dekor. |
| 33 | **Vulture**<br>`vulture` | car64 | Muscle Car | – | ● | – | fahrbar | 64×28 px<br>4.80×2.10 m | Ford Fairlane 1968 | *vermutet* | Q1, Q3, Q4, Q5 | Nur eine Quelle. |
| 34 | **Roadster**<br>`roadster` | car50 | Roadster / Cabrio | – | ● | – | fahrbar | **fehlt** | offen | *offen* | Q1, Q3, Q4 | Keine Draufsicht in Q3 – Sprite muss aus STYLE002.G24 entnommen werden. |
| 35 | **Love Wagon**<br>`love_wagon` | car51 | Kleinbus (Hippie-Bus) | – | M | – | fahrbar (Spezial) | 64×32 px<br>4.80×2.40 m | Volkswagen Typ 2 (Bulli) | *wahrscheinlich (Typ)* | Q1, Q3, Q4 | Q3 ohne Verkehrswerte → Spezial-/Missionsfahrzeug; Blumen-Bemalung. |
| 36 | **Panther**<br>`panther` | car73 | Oldtimer-Sportwagen | – | – | ? | unklar | **fehlt** | Jaguar XK | *vermutet* | Q1, Q4, Q6 | Fahrzeugtyp in STYLE003 (Q4), aber nicht in Q3-Verkehrsliste; keine Draufsicht in Q3. |
| 37 | **LeBonham**<br>`lebonham` | car75 | Cabrio / Coupé | – | – | ● | fahrbar | 64×32 px<br>4.80×2.40 m | Chrysler LeBaron | *wahrscheinlich* | Q1, Q2, Q3, Q4 |  |
| 38 | **Brigham**<br>`brigham` | car78 | Limousine (Full-Size) | – | – | ● | fahrbar | 64×29 px<br>4.80×2.17 m | Cadillac Brougham | *wahrscheinlich* | Q1, Q3, Q4, Q5 |  |
| 39 | **29 Special**<br>`twentynine_special` | car81 | Oldtimer | – | – | ● | fahrbar | 64×32 px<br>4.80×2.40 m | Bugatti Type 50 (1931) | *vermutet* | Q1, Q3, Q4, Q5 |  |
| 40 | **Hotrod**<br>`hotrod` | car83 | Hot Rod | – | – | ● | fahrbar | 64×30 px<br>4.80×2.25 m | Ford-Hot-Rod der 1930er (Typ) | *vermutet* | Q1, Q3, Q4 |  |
| 41 | **Taxi**<br>`taxi` | car22 | Taxi (Limousine) | ● | ● | ● | fahrbar | 64×31 px<br>4.80×2.33 m | generische US-Limousine | *offen* | Q1, Q3, Q4 | Häufigstes Fahrzeug in LC (20 %). Stadtspezifische Lackierungen (IoU 0.95–0.97). |
| 42 | **Model Car**<br>`model_car` | car47 | Spielzeug (RC-Auto) | M | M | M | Mission | 30×21 px<br>2.25×1.57 m | Ferngesteuertes Modellauto | *gesichert (Typ)* | Q1, Q3, Q4 | Q1: 'Get that goddamn toy outta here!' (Lackiererei). |
| 43 | **Bike**<br>`bike` | car3 | Motorrad (Cruiser/Chopper) | ● | ● | ● | fahrbar | 37×21 px<br>2.77×1.57 m | Harley-Davidson | *vermutet (Modell) / wahrscheinlich (Typ)* | Q1, Q2, Q3, Q4 | Missionen mit Motorrad (Q1 [1021], [3016]). 13 Neigungsstufen-Sprites im Original. |
| 44 | **Superbike**<br>`superbike` | car41 | Motorrad (Sportmaschine) | ● | ? | ? | fahrbar | **fehlt** | Kawasaki Ninja | *vermutet* | Q1, Q2 | Q2: geparkt auf Law Island (LC); in SA-Demo verfügbar. Keine Draufsicht in Q3. |

### 4.2 Nutzfahrzeuge

| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |
|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|
| 1 | **TV Van**<br>`tv_van` | car45 | Transporter (Übertragungswagen) | ● | ● | ● | fahrbar | 64×34 px<br>4.80×2.55 m | generischer Kastenwagen mit Satellitenschüssel | *offen* | Q1, Q3, Q4 |  |
| 2 | **Transit Van**<br>`transit_van` | car46 | Transporter / Lieferwagen | ● | ● | ● | fahrbar | 70×34 px<br>5.25×2.55 m | Ford Transit / Ford E-Series (Namensanklang) | *vermutet* | Q1, Q3, Q4 | Draufsicht nur für SA in Q3. |
| 3 | **Repair Van**<br>`repair_van` | car6 | Werkstatt-/Reparaturwagen | ● | ● | ● | fahrbar | 64×31 px<br>4.80×2.33 m | generischer Kastenwagen | *offen* | Q1, Q3, Q4 |  |
| 4 | **Juggernaut**<br>`juggernaut` | car7, car8, car33 | Sattelzug (Zugmaschine + Auflieger) | M | ● | ● | fahrbar | 89×41 px<br>6.67×3.08 m | US-Hauben-Sattelzugmaschine (Kenworth/Peterbilt-Typ) | *vermutet* | Q1, Q3, Q4 | Drei IDs = Zugmaschine und Aufliegervarianten; LC-Missionsvariante mit Sprengstoff-Auflieger (c1_explosives). Zugmaschine und Auflieger separat exportierbar. |
| 5 | **Tanker**<br>`tanker` | car44 | Tanklastzug | ● | ● | ● | fahrbar | **fehlt** | generischer US-Tanksattelzug | *offen* | Q1, Q3, Q4 | Keine Draufsicht in Q3. |
| 6 | **Bus**<br>`bus` | car43 | Bus (Schulbus) | ● | ● | ● | fahrbar | 116×42 px<br>8.70×3.15 m | US-Schulbus (Haubenbus Typ C) | *wahrscheinlich (Typ)* | Q1, Q2, Q3, Q4 | SA: 'Jesus'-Lackierung (Q2), LC/VC: 'SCHOOL'-Schriftzug. |
| 7 | **Coach**<br>`coach` | car9 | Reisebus | ● | ● | ● | fahrbar | 120×37 px<br>9.00×2.77 m | US-Reisebus (Greyhound/MCI-Typ) | *vermutet* | Q1, Q3, Q4 |  |
| 8 | **Breakdown Truck**<br>`breakdown_truck` | car10 | Abschleppwagen | D | D | D | nur Datenbestand | **fehlt** | generischer US-Abschleppwagen | *offen* | Q1, Q2 | In FXT und Typtabelle vorhanden; Q2: in beiden Demos nicht platzierbar; in keiner Stadt-Liste (Q3/Q4). Vorkommen im Spiel nicht belegt. |

### 4.3 Einsatz- und Militärfahrzeuge

| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |
|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|
| 1 | **Squad Car**<br>`squad_car` | car4 | Polizeifahrzeug | ● | ● | ● | fahrbar | 64×30 px<br>4.80×2.25 m | US-Streifenwagen (Crown-Victoria-/Caprice-Typ) | *vermutet* | Q1, Q3, Q4 | Stadtspezifische Lackierung und Beschriftung (IoU 0.94). |
| 2 | **Ambulance**<br>`ambulance` | car5 | Krankenwagen | ● | ● | ● | fahrbar | 70×35 px<br>5.25×2.62 m | US-Rettungswagen mit Kofferaufbau (Typ III) | *wahrscheinlich (Typ)* | Q1, Q3, Q4 |  |
| 3 | **Fire Truck**<br>`fire_truck` | car42 | Feuerwehr (Drehleiter) | ● | ● | ● | fahrbar | 118×44 px<br>8.85×3.30 m | US-Drehleiterfahrzeug | *wahrscheinlich (Typ)* | Q1, Q3, Q4 | Drehleiter als separates, drehbares Bauteil. |
| 4 | **APC**<br>`apc` | car36 | Militär (Schützenpanzer/Sonderwagen) | D | D | D | nur Datenbestand | **fehlt** | offen (Q2: 'SWAT van?') | *offen* | Q1, Q2, Q4 | In FXT/Typtabelle; Q2: in beiden Demos nicht verfügbar. Sprite existiert laut Q4 (Index 941). Vorkommen im Spiel nicht belegt. |
| 5 | **Tank**<br>`tank` | car37 | Panzer | ● | ● | ● | fahrbar | 118×58 px<br>8.85×4.35 m | generischer Kampfpanzer | *offen* | Q1, Q3, Q4 | Drehbarer Turm; Q1: 'What do I look like? The military?' (Lackiererei). |

### 4.4 Schienenfahrzeuge

| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |
|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|
| 1 | **Train** ★<br>`train` | car11 | Schienenfahrzeug (elektrischer Triebzug, U-/Hochbahn) | ● | – | ● | fahrbar (Fahrgast) | 124×40 px<br>9.30×3.00 m | NYC-Subway- bzw. Miami-Metrorail-artiger Triebwagen (Q6 nennt EMD F40PH – passt nicht zum Sprite) | *umstritten* | Q1, Q2, Q3, Q6 | Q1: 'Enter a train like a car. Mind the gap – and those electric lines.' Ringlinie mit Bahnhöfen. LC blau, VC rot. |
| 2 | **Tram**<br>`tram` | car12 | Straßenbahn | – | ● | – | fahrbar (Fahrgast) | **fehlt** | offen (Hypothese: San-Francisco-Cable-Car) | *offen* | Q1, Q2 | Q2: in der San-Andreas-Demo platzierbar (rot), Zug nur in LC-Demo. Keine Draufsicht in Q3 – Sprite aus STYLE002.G24 nötig. |

### 4.5 Wasserfahrzeuge

| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |
|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|
| 1 | **Boat**<br>`boat` | car13 | Motorboot | M | M | ? | nicht fahrbar (Mission) | 54×32 px<br>4.05×2.40 m | rotes Sportboot (Typ) | *offen* | Q1, Q3 | Q3: 'nicht betretbar'. Missionen: Geldübergabe an der Eaglewood-Brücke (Q1 [1283]), No Chins Boot (Q1 [2080]/[2082]). |

### 4.6 Luftfahrzeuge

| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |
|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|
| 1 | **Helicopter**<br>`helicopter` | car88 | Hubschrauber | D | D | D | ungenutzt (nur Datenbestand) | **fehlt** | offen | *offen* | Q1, Q2, Q4 | Typ 88 ohne FXT-Eintrag; Q2: nur per manuell ergänztem FXT-Eintrag nutzbar ('fährt wie ein LKW'); Sprite im BUS-Bereich der G24 (Q4). |

★ = Prototyp

## 5. Sonderrecherchen

### 5.1 Motorräder und Zweiräder

Belegt sind genau **zwei motorisierte Zweiräder**:

| | Bike (`car3`) | Superbike (`car41`) |
|---|---|---|
| Bauart | Cruiser/Chopper mit tiefer Sitzbank, breitem Lenker und Tropfentank | Sportmaschine mit Vollverkleidung, Stummellenker und Höckersitz |
| Vorbild (Q2) | Harley-Davidson (*vermutet*) | Kawasaki Ninja (*vermutet*) |
| Vorkommen | alle drei Städte im Verkehr (Q3); Missionen LC [1021] und VC [3016]–[3027] | geparkt auf Law Island, LC (Q2); in der SA-Demo platzierbar |
| Draufsicht | `c1_bike` (37×21 px) | fehlt, aus STYLE001.G24 entnehmen |
| Besonderheit | im Original 13 Neigungsstufen-Sprites je Typ (Q4) → Modell erhält eine Neige-Achse (Pivot am Reifenaufstandspunkt) | wie Bike |

Modellierungsbausteine (beide Typen): Vorder- und Hinterrad als **separate Objekte**, Gabel plus Lenker als lenkbare Gruppe (Pivot auf der Lenkachse), Tank, Sitzbank, Motorblock, Auspuff (Cruiser: zwei Schalldämpfer rechts, Superbike: ein Endtopf), Scheinwerfer und Rücklicht. Für die Erkennbarkeit in der Schrägansicht von oben werden Tank, Sitzbank und Lenker etwas überbreit angelegt.

**Fahrräder und sonstige Zweiräder:** In der FXT-Namensliste (Q1) und in der Typtabelle 0–106 (Q2) gibt es **kein Fahrrad**, keinen Roller und kein Moped. „Bike“ bezeichnet laut Sprite und Q2 ein Motorrad. Fahrräder werden daher **nicht** aufgenommen.

### 5.2 Schienenfahrzeuge

* **Train (`car11`)**: elektrischer Personenzug auf einer Ringlinie mit unter- und oberirdischen Bahnhöfen (Q1 Hilfetext: *„Mind the gap – and those electric lines“*; Missionen [1127]–[1130], [1370]–[1372]). Es gibt Draufsichten für LC (blau) und VC (rot), beide mit gleicher Silhouette von 124×40 px ≈ 9,3×3,0 m. Die Draufsicht zeigt einen **Personentriebwagen** mit Dachlüftern und Fensterbändern, keine Diesellok. Die Wiki-Angabe „EMD F40PH“ (Q6) passt deshalb nicht und gilt als umstritten.
* Zugaufbau: Im Original fahren mehrere Wagen hintereinander. Die Bibliothek liefert deshalb einen **Führungstriebwagen** (mit Führerstand, Front- und Rücklichtern) und einen **Mittelwagen**, beide aus gemeinsamen Komponenten: Drehgestell, Radsatz, Kupplung, Türen, Fenster, Dachlüfter und Stromabnehmerschuh. Ob das Original eigene Sprites für End- und Mittelwagen hat, wird an STYLE001.G24 geprüft (offener Punkt).
* **Güterwagen:** kommen im Spiel nicht vor und werden nicht modelliert.
* **Tram (`car12`)**: nur San Andreas (Q2). Das Aussehen ist nicht belegt; die Draufsicht muss aus STYLE002.G24 kommen.

### 5.3 Wasser- und Luftfahrzeuge

* **Boat (`car13`)**: einziges Boot; für den Spieler nicht steuerbar, tritt in Missionen auf.
* **Helicopter (Typ 88)**: im Datenbestand vorhanden, ohne FXT-Namen; im regulären Spiel ungenutzt. Wird wegen des Vollständigkeitsziels modelliert und im Katalog entsprechend gekennzeichnet.
* Flugzeuge kommen nicht vor.

## 6. Offene Punkte

1. **Fehlende Draufsichten** (siehe Übersicht): Sie liegen nur in den Original-STYLE-Dateien. GTA 1 wurde 2002 von Rockstar kostenlos freigegeben. Die Dateien lassen sich lokal mit einem G24-Leser auslesen; nur als Referenz, ohne Weitergabe.
2. Zuordnung der drei Juggernaut-IDs (Zugmaschine bzw. Auflieger) an STYLE-Daten bestätigen.
3. Panther: Vorkommen in Vice City bestätigen (Typ im Stil vorhanden, aber nicht in Verkehrsliste).
4. Breakdown Truck, APC, Helicopter: Prüfen, ob sie irgendwo im regulären Spiel vorkommen (Missionsskripte `MISSION.INI`).
5. Abweichungen der PlayStation-Fassung.

## 7. Quellen

* **Q1** – [ENGLISH.FXT – Originaltextdatei von GTA 1 (PC), Textdump](https://github.com/bramus/gta-js-resources/blob/HEAD/data/daniel-marschall/files/GTADATA/ENGLISH_FXT.TXT) – Primärquelle (Spieldaten)
* **Q2** – [Unofficial GTA Reference: Dat_Cars & Obj_PARKED (ZyNTaX, schu, N. Weiler, C. Turner, BMG, M. Mendelsohn; Stand 21.12.1997)](https://github.com/bramus/gta-js-resources/blob/HEAD/data/reference/Dat_Cars.html) – zeitgenössische Community-Dokumentation der Spieldaten (Spalte 'real name' = Community-Zuordnung)
* **Q3** – [Area GTA (gta-rdy.jp) – GTA Car Database inkl. Draufsicht-Sprites](https://github.com/bramus/gta-js-resources/blob/HEAD/data/gta-rdy-jp/gta1/cars.html) – Fanseite, Stadt-Zuordnung, Werte, Draufsichten
* **Q4** – [VBGAMER45/gta1-webedition – carNames.ts (aus STYLE00x.G24 ausgelesene Fahrzeugtypen je Stadt)](https://github.com/VBGAMER45/gta1-webedition/blob/HEAD/src/data/carNames.ts) – Fanprojekt, aus Spieldaten abgeleitet
* **Q5** – [IGCD.net – Grand Theft Auto (1997), Fahrzeugliste](https://www.igcd.net/game.php?id=248048) – Datenbank reale Vorbilder (Community)
* **Q6** – [GTA Wiki (Fandom) – Einzelartikel (Cossie, Panther, Penetrator, Train)](https://gta.fandom.com/wiki/Vehicles_in_GTA_(1997_game)) – Fan-Wiki
* **Q7** – [GTAForums – 'Vehicles of GTA 1/London 1961 & 1969'](https://gtaforums.com/topic/917242-vehicles-of-gta-1london-1961-1969/) – Forum, Community-Recherche
