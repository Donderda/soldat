# GTA 1 – Fahrzeugkatalog

> Automatisch erzeugt aus `data/vehicles.json` mit `python3 tools/build_catalog.py`. Änderungen bitte in der JSON-Datei vornehmen.

## 1. Umfang und Methode

Grundlage ist ausschließlich das **ursprüngliche Grand Theft Auto (DMA Design, 1997, PC-Fassung)** mit den drei Städten Liberty City (STYLE001), San Andreas (STYLE002) und Vice City (STYLE003). Die Erweiterungen *London 1969/1961*, *GTA 2* und spätere Teile sind ausgeschlossen. Namen aus späteren Teilen (z. B. Stallion, Bulldog, Itali GTB) wurden **nur** übernommen, wenn sie in den GTA-1-Spieldaten selbst stehen.

Die Fahrzeugliste stützt sich auf die **Originaldateien des Spiels** und wurde mit Community-Quellen gegengeprüft:

1. **Spieltext `ENGLISH.FXT`** (Q1): alle Fahrzeugnamen mit interner Typ-ID `[carN]`.
2. **Stildateien `STYLE001–003.G24`** (Q8): die Fahrzeugtabelle (`car_info`) jeder Stadt mit Typ, Fahrzeugklasse, Kollisionsmaßen, Cabrio-Flag sowie den Sprites. Sie entscheidet, **welches Fahrzeug in welcher Stadt vorkommt**, und liefert die Draufsichten.
3. **Community-Referenz von 1997** (Q2) und **Area GTA** (Q3): Demo-Verfügbarkeit, Verkehrsanteile, Missions- bzw. Spezialstatus, frühe Vorbild-Zuordnungen.

Die Originaldateien werden mit `tools/fetch_gta1_data.py` (archive.org) und `tools/g24_extract.py` nur lokal ausgelesen und nicht eingecheckt. Eingecheckt werden nur abgeleitete Zahlen: `data/vehicles.json` (Feld `g24`) und `data/sprite_metrics.json` (Maßstab 0,075 m/px, Front = +X).

Nicht geprüft: Abweichungen der PlayStation-Fassung. Die PC-Daten sind die Referenz.

## 2. Legende

| Symbol | Bedeutung |
|---|---|
| ● | Fahrzeugtyp des Stadtstils (Straßenverkehr bzw. regulär im Spiel) |
| M | nur Mission/Spezialfahrzeug |
| S | im Stil enthalten (Fahrzeugtabelle und Sprite), im regulären Spiel ungenutzt |
| D | nur als Name im Spieltext, keine Fahrzeugdaten und kein Sprite |
| ? | unklar, Prüfung an den STYLE-Dateien nötig |
| – | nicht vorhanden |

**Status des Vorbilds:** *gesichert* = eindeutige Form und mehrere übereinstimmende Quellen · *wahrscheinlich* = eine Quelle plus klares Namenswortspiel bzw. eindeutiger Fahrzeugtyp · *vermutet* = eine Quelle oder nur der Name · *umstritten* = Quellen widersprechen sich · *offen* = kein Vorbild belegt. Details und Begründungen: `REAL_VEHICLE_REFERENCES.md`.

**Draufsicht:** Spritemaß Länge×Breite in Pixeln und im Projektmaßstab. „fehlt“ = keine Draufsicht in den Originaldaten (nur bei reinen FXT-Namen).

## 3. Übersicht

* **61 Modelleinheiten** (je eine Blender-Datei), entstanden aus 67 Typ-IDs der Spieldaten. Gleichnamige Fahrzeuge mit eigener Typ-ID und Silhouette (Penetrator, Pickup) sind getrennt. Stadtvarianten mit gleicher Silhouette werden Lackierungsvarianten, solche mit Detailunterschieden (Taxi, Squad Car, Bus) Karosserievarianten im selben Modell.
* Straßenfahrzeuge und Zweiräder: 44
* Nutzfahrzeuge: 8
* Einsatz- und Militärfahrzeuge: 5
* Schienenfahrzeuge: 2
* Wasserfahrzeuge: 1
* Luftfahrzeuge: 1
* Prototypen (Phase 5): Beast GTS, Portsmouth, Train (3)
* Fehlende Draufsichten: Breakdown Truck

## 4. Fahrzeugdatenbank

### 4.1 Straßenfahrzeuge und Zweiräder

| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |
|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|
| 1 | **Beast GTS** ★<br>`beast_gts` | car0, car53 | Sportwagen | ● | ● | – | fahrbar | 64×33 px<br>4.80×2.48 m | Dodge Viper GTS | *wahrscheinlich* | Q1, Q2, Q3, Q8 | Doppelte Rennstreifen; Name 'GTS' = Viper GTS. LC blau, SA weinrot (gleiche Silhouette). |
| 2 | **Bug**<br>`bug` | car1 | Kleinwagen | ● | ● | ● | fahrbar | 63×29 px<br>4.72×2.17 m | Volkswagen Käfer | *gesichert* | Q1, Q2, Q3, Q5, Q8 | Gleiche Silhouette in allen Städten; SA-Variante mit Hippie-Bemalung (Lackierungsvariante). |
| 3 | **Monster Bug**<br>`monster_bug` | car71 | Spezialfahrzeug (Monstertruck) | – | M | – | fahrbar (Spezial) | 61×45 px<br>4.58×3.38 m | VW Käfer auf Monstertruck-Fahrwerk | *gesichert (Typ)* | Q1, Q3, Q8 | Q3 führt keine Verkehrswerte → Spezial-/Missionsfahrzeug. Riesige freistehende Räder prägen die Draufsicht. |
| 4 | **Counthash**<br>`counthash` | car2 | Sportwagen | ● | – | – | fahrbar | 63×36 px<br>4.72×2.70 m | Lamborghini Countach (Name) / Lamborghini Diablo (Q5) | *umstritten* | Q1, Q2, Q3, Q5, Q8 | Q2 nennt nur 'Lamborghini'. Keilform; Entscheidung anhand der Draufsicht. |
| 5 | **Penetrator (Liberty City)**<br>`penetrator_lc` | car14 | Sportwagen | ● | – | – | fahrbar | 60×31 px<br>4.50×2.33 m | Porsche 356 A (Q7) / 'Porka mit Dach' (Q6) | *vermutet* | Q1, Q3, Q6, Q7, Q8 | Eigene Typ-ID und andere Silhouette als der SA/VC-Penetrator → eigenes Modell. |
| 6 | **Penetrator (San Andreas/Vice City)**<br>`penetrator` | car74 | Sportwagen | – | ● | ● | fahrbar | 62×33 px<br>4.65×2.48 m | Porsche 911 / 930 Turbo (1978) | *vermutet* | Q1, Q3, Q6, Q7, Q8 |  |
| 7 | **Itali**<br>`itali` | car17 | Sportwagen | ● | – | – | fahrbar | 60×33 px<br>4.50×2.48 m | Ferrari (Modell offen) | *vermutet* | Q1, Q2, Q3, Q8 | Q2 nennt nur 'Ferrari'. |
| 8 | **Itali GTO**<br>`itali_gto` | car66 | Sportwagen | – | ● | – | fahrbar | 62×34 px<br>4.65×2.55 m | Ferrari 288 GTO | *vermutet* | Q1, Q2, Q3, Q8 | Q2: 'Ferrari GTO'. |
| 9 | **Itali GTB**<br>`itali_gtb` | car82 | Sportwagen | – | – | ● | fahrbar | 62×36 px<br>4.65×2.70 m | Ferrari 348 GTS (Q5) / Ferrari GTB (Q2) | *vermutet* | Q1, Q2, Q3, Q5, Q8 |  |
| 10 | **F-19**<br>`f19` | car77 | Sportwagen | – | – | ● | fahrbar | 64×34 px<br>4.80×2.55 m | Ferrari F40 | *vermutet* | Q1, Q3, Q7, Q8 | Nur eine Quelle. |
| 11 | **Mundano**<br>`mundano` | car18, car54 | Sportcoupé | ● | ● | ● | fahrbar | 62×35 px<br>4.65×2.62 m | Ford Probe | *vermutet* | Q1, Q2, Q3, Q8 | Häufigster Verkehrswagen (11 %). |
| 12 | **4 X 4**<br>`four_by_four` | car19 | Geländewagen | ● | ● | ● | fahrbar | 60×27 px<br>4.50×2.02 m | Jeep Wrangler | *wahrscheinlich* | Q1, Q2, Q3, Q8 | Offener Aufbau mit Überrollbügel. |
| 13 | **Stallion**<br>`stallion` | car21 | Muscle Car | ● | – | – | fahrbar | 64×31 px<br>4.80×2.33 m | Ford Mustang | *wahrscheinlich* | Q1, Q2, Q3, Q8 | Namenswortspiel Stallion/Mustang; Rennstreifen. |
| 14 | **Impaler**<br>`impaler` | car25, car87 | Muscle Car / Full-Size | ● | – | ● | fahrbar | 64×30 px<br>4.80×2.25 m | Chevrolet Impala | *wahrscheinlich* | Q1, Q2, Q3, Q8 |  |
| 15 | **Jugular**<br>`jugular` | car26 | Oldtimer-Sportwagen | ● | – | ● | fahrbar | 64×32 px<br>4.80×2.40 m | Jaguar (Q2, Namenswortspiel) / Mercedes-Benz 300 SL 1954 (Q5) | *umstritten* | Q1, Q2, Q3, Q5, Q8 | Runde 50er-Jahre-Form. |
| 16 | **Pickup (Liberty City)**<br>`pickup_lc` | car27 | Pickup | ● | – | – | fahrbar | 64×32 px<br>4.80×2.40 m | Chevrolet S-10 | *vermutet* | Q1, Q2, Q3, Q8 | Eigene Typ-ID und andere Silhouette als der SA/VC-Pickup → eigenes Modell. |
| 17 | **Pickup (San Andreas/Vice City)**<br>`pickup` | car65 | Pickup | – | ● | ● | fahrbar | 64×37 px<br>4.80×2.77 m | Ford Ranger | *vermutet* | Q1, Q2, Q3, Q8 |  |
| 18 | **Porka Turbo**<br>`porka_turbo` | car28 | Sportwagen / Cabrio | ● | – | – | fahrbar | 62×35 px<br>4.65×2.62 m | Porsche 911 Turbo | *wahrscheinlich (Marke) / vermutet (Modell)* | Q1, Q2, Q3, Q8 | Sprite zeigt offenes Fahrzeug. |
| 19 | **Porka**<br>`porka` | car62 | Sportwagen | – | ● | ● | fahrbar | 63×32 px<br>4.72×2.40 m | Porsche (Modell offen) | *vermutet* | Q1, Q2, Q3, Q8 |  |
| 20 | **Cossie**<br>`cossie` | car29 | Sportwagen (Rallye-Homologation) | ● | – | ● | fahrbar | 63×36 px<br>4.72×2.70 m | Ford Escort RS Cosworth (Q6) / Chevrolet Camaro (Q2) | *umstritten* | Q1, Q2, Q3, Q6, Q8 | 'Cossie' = brit. Slang für Cosworth; Q6 nennt Doppel-Haubenschlitze und Walfischflossen-Heckflügel → Escort RS Cosworth bevorzugt. |
| 21 | **Bulldog**<br>`bulldog` | car31 | Sportcoupé | ● | ● | – | fahrbar | 62×34 px<br>4.65×2.55 m | Ford Escort (Q2) / Aston Martin DB7 (Q5) | *umstritten* | Q1, Q2, Q3, Q5, Q8 | Name erinnert an Aston-Martin-Bulldog-Konzept (1980). |
| 22 | **Challenger**<br>`challenger` | car34 | Muscle Car | ● | – | – | fahrbar | 64×30 px<br>4.80×2.25 m | Dodge Challenger | *vermutet* | Q1, Q3, Q8 | Nur Namensgleichheit; Q2 ohne Angabe. |
| 23 | **Limousine**<br>`limousine` | car35, car86 | Stretchlimousine | ● | ● | ● | fahrbar | 118×34 px<br>8.85×2.55 m | Stretch-Lincoln Town Car / Cadillac (Typ) | *vermutet* | Q1, Q3, Q8 | San Andreas hat zwei Limousinentypen (car35, car86) mit gleicher Silhouette; SA-Lackierung mit Drachenmotiv (Q2: 'dragon'). |
| 24 | **Portsmouth** ★<br>`portsmouth` | car58 | Limousine (Stufenheck) | ● | ● | – | fahrbar | 64×31 px<br>4.80×2.33 m | Ford Crown Victoria (Q2); Name verweist auf Plymouth | *vermutet* | Q1, Q2, Q3, Q8 | Prototyp für die Klasse Limousine. |
| 25 | **Regal**<br>`regal` | car70 | Limousine | ● | ● | ● | fahrbar | 64×30 px<br>4.80×2.25 m | Buick LeSabre (Q2) / Buick Regal (Name) | *vermutet* | Q1, Q2, Q3, Q8 |  |
| 26 | **Thunderhead**<br>`thunderhead` | car72 | Cabrio / Coupé | ● | – | ● | fahrbar | 60×29 px<br>4.50×2.17 m | Ford Thunderbird | *wahrscheinlich* | Q1, Q2, Q3, Q8 |  |
| 27 | **Stinger**<br>`stinger` | car76 | Sportwagen | ● | ● | ● | fahrbar | 64×33 px<br>4.80×2.48 m | Chevrolet Corvette C3 Stingray | *wahrscheinlich* | Q1, Q2, Q3, Q8 |  |
| 28 | **Stinger Z29**<br>`stinger_z29` | car79 | Muscle Car | – | ● | ● | fahrbar | 64×33 px<br>4.80×2.48 m | Corvette (Q2: 'Vette Z29') / Chevrolet Camaro Z28 (Namensanklang) | *umstritten* | Q1, Q2, Q3, Q8 |  |
| 29 | **Classic**<br>`classic` | car80 | Oldtimer / Luxuswagen | ● | – | ● | fahrbar | 62×33 px<br>4.65×2.48 m | Rolls-Royce | *vermutet* | Q1, Q2, Q3, Q8 |  |
| 30 | **Mamba**<br>`mamba` | car55 | Coupé | – | ● | – | fahrbar | 64×34 px<br>4.80×2.55 m | Ford Taurus | *vermutet* | Q1, Q2, Q3, Q8 |  |
| 31 | **Speeder**<br>`speeder` | car61 | Roadster / Cabrio | – | ● | – | fahrbar | 60×32 px<br>4.50×2.40 m | offen (Hypothese: Porsche 356 Speedster) | *offen* | Q1, Q3, Q8 |  |
| 32 | **Flamer**<br>`flamer` | car63 | Hot Rod / Custom | – | ● | – | fahrbar | 64×29 px<br>4.80×2.17 m | offen | *offen* | Q1, Q3, Q8 | Flammen-Dekor. |
| 33 | **Vulture**<br>`vulture` | car64 | Muscle Car | – | ● | – | fahrbar | 64×28 px<br>4.80×2.10 m | Ford Fairlane 1968 | *vermutet* | Q1, Q3, Q5, Q8 | Nur eine Quelle. |
| 34 | **Roadster**<br>`roadster` | car50 | Roadster / Cabrio | – | ● | – | fahrbar | 64×35 px<br>4.80×2.62 m | offen | *offen* | Q1, Q3, Q8 | Cabrio-Flag in den Stildaten (Q8). |
| 35 | **Love Wagon**<br>`love_wagon` | car51 | Kleinbus (Hippie-Bus) | – | M | – | fahrbar (Spezial) | 64×32 px<br>4.80×2.40 m | Volkswagen Typ 2 (Bulli) | *wahrscheinlich (Typ)* | Q1, Q3, Q8 | Q3 ohne Verkehrswerte → Spezial-/Missionsfahrzeug; Blumen-Bemalung. |
| 36 | **Panther**<br>`panther` | car73 | Oldtimer-Sportwagen | – | – | ● | fahrbar | 62×31 px<br>4.65×2.33 m | Jaguar XK | *vermutet* | Q1, Q6, Q8 | Fahrzeugtyp im Vice-City-Stil (Q8, Cabrio-Flag), aber nicht in der Q3-Verkehrsliste. |
| 37 | **LeBonham**<br>`lebonham` | car75 | Cabrio / Coupé | – | – | ● | fahrbar | 64×32 px<br>4.80×2.40 m | Chrysler LeBaron | *wahrscheinlich* | Q1, Q2, Q3, Q8 |  |
| 38 | **Brigham**<br>`brigham` | car78 | Limousine (Full-Size) | – | – | ● | fahrbar | 64×29 px<br>4.80×2.17 m | Cadillac Brougham | *wahrscheinlich* | Q1, Q3, Q5, Q8 |  |
| 39 | **29 Special**<br>`twentynine_special` | car81 | Oldtimer | – | – | ● | fahrbar | 64×32 px<br>4.80×2.40 m | Bugatti Type 50 (1931) | *vermutet* | Q1, Q3, Q5, Q8 |  |
| 40 | **Hotrod**<br>`hotrod` | car83 | Hot Rod | – | – | ● | fahrbar | 64×30 px<br>4.80×2.25 m | Ford-Hot-Rod der 1930er (Typ) | *vermutet* | Q1, Q3, Q8 |  |
| 41 | **Taxi**<br>`taxi` | car22 | Taxi (Limousine) | ● | ● | ● | fahrbar | 64×31 px<br>4.80×2.33 m | generische US-Limousine | *offen* | Q1, Q3, Q8 | Häufigstes Fahrzeug in LC (20 %). Silhouette in allen Städten zu 95–97 % gleich, Front, Haube und Dachschild unterscheiden sich → Karosserievarianten je Stadt im selben Modell. |
| 42 | **Model Car**<br>`model_car` | car47 | Spielzeug (RC-Auto) | M | M | M | Mission | 30×21 px<br>2.25×1.57 m | Ferngesteuertes Modellauto | *gesichert (Typ)* | Q1, Q3, Q8 | Q1: 'Get that goddamn toy outta here!' (Lackiererei). |
| 43 | **Bike**<br>`bike` | car3 | Motorrad (Cruiser/Chopper) | ● | ● | ● | fahrbar | 38×16 px<br>2.85×1.20 m | Harley-Davidson | *vermutet (Modell) / wahrscheinlich (Typ)* | Q1, Q2, Q3, Q8 | Missionen mit Motorrad (Q1 [1021], [3016]–[3027]). 13 Neigungsstufen-Sprites im Original. |
| 44 | **Superbike**<br>`superbike` | car41 | Motorrad (Sportmaschine) | ● | ● | ● | fahrbar | 41×13 px<br>3.08×0.97 m | Kawasaki Ninja | *vermutet* | Q1, Q2, Q8 | In allen drei Stilen (Q8). Q2: geparkt auf Law Island (LC). 13 Neigungsstufen-Sprites wie beim Bike. |

### 4.2 Nutzfahrzeuge

| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |
|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|
| 1 | **TV Van**<br>`tv_van` | car45 | Transporter (Übertragungswagen) | ● | ● | ● | fahrbar | 64×34 px<br>4.80×2.55 m | generischer Kastenwagen mit Satellitenschüssel | *offen* | Q1, Q3, Q8 |  |
| 2 | **Transit Van**<br>`transit_van` | car46 | Transporter / Lieferwagen | ● | ● | ● | fahrbar | 70×34 px<br>5.25×2.55 m | Ford Transit / Ford E-Series (Namensanklang) | *vermutet* | Q1, Q3, Q8 |  |
| 3 | **Repair Van**<br>`repair_van` | car6 | Werkstatt-/Reparaturwagen | ● | ● | ● | fahrbar | 64×31 px<br>4.80×2.33 m | generischer Kastenwagen | *offen* | Q1, Q3, Q8 |  |
| 4 | **Juggernaut**<br>`juggernaut` | car7, car8, car33 | Sattelzugmaschine (Frontlenker) | – | ● | ● | fahrbar | 89×41 px<br>6.67×3.08 m | US-Frontlenker-Sattelzugmaschine (Cabover-Typ) | *vermutet* | Q1, Q3, Q8 | In den Stildaten nur als Frontlenker-Zugmaschine (vtype 1) in San Andreas und Vice City, ohne Auflieger. car8 und car33 sind reine FXT-Namen ohne Fahrzeugdaten. In Liberty City nicht vorhanden. |
| 5 | **Tanker**<br>`tanker` | car44 | Tanklastzug | ● | ● | ● | fahrbar | 125×45 px<br>9.38×3.38 m | generischer US-Tanksattelzug | *offen* | Q1, Q3, Q8 | Tanksattelzug als ein durchgehendes Sprite (Zugmaschine und Tank) mit Gefahrgutrauten; in allen Städten gleich. |
| 6 | **Bus**<br>`bus` | car43 | Bus (Schulbus) | ● | ● | ● | fahrbar | 116×42 px<br>8.70×3.15 m | US-Schulbus (Haubenbus Typ C) | *wahrscheinlich (Typ)* | Q1, Q2, Q3, Q8 | SA: 'Jesus'-Lackierung (Q2), LC/VC: 'SCHOOL'-Schriftzug. |
| 7 | **Coach**<br>`coach` | car9 | Reisebus | ● | ● | ● | fahrbar | 120×37 px<br>9.00×2.77 m | US-Reisebus (Greyhound/MCI-Typ) | *vermutet* | Q1, Q3, Q8 |  |
| 8 | **Breakdown Truck**<br>`breakdown_truck` | car10 | Abschleppwagen | D | D | D | nur Datenbestand | **fehlt** | generischer US-Abschleppwagen | *offen* | Q1, Q2, Q8 | Nur FXT-Name; nicht in den Fahrzeugtabellen der Stile (Q8), daher kein Sprite. Modell entsteht nach Fahrzeugtyp ohne Draufsicht-Referenz. |

### 4.3 Einsatz- und Militärfahrzeuge

| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |
|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|
| 1 | **Squad Car**<br>`squad_car` | car4 | Polizeifahrzeug | ● | ● | ● | fahrbar | 64×30 px<br>4.80×2.25 m | US-Streifenwagen (Crown-Victoria-/Caprice-Typ) | *vermutet* | Q1, Q3, Q8 | Stadtspezifische Lackierung und Beschriftung; VC-Variante breiter (Silhouette 88 % gleich) → Karosserievariante. |
| 2 | **Ambulance**<br>`ambulance` | car5 | Krankenwagen | ● | ● | ● | fahrbar | 71×35 px<br>5.33×2.62 m | US-Rettungswagen mit Kofferaufbau (Typ III) | *wahrscheinlich (Typ)* | Q1, Q3, Q8 |  |
| 3 | **Fire Truck**<br>`fire_truck` | car42 | Feuerwehr (Drehleiter) | ● | ● | ● | fahrbar | 118×44 px<br>8.85×3.30 m | US-Drehleiterfahrzeug | *wahrscheinlich (Typ)* | Q1, Q3, Q8 | Drehleiter als separates, drehbares Bauteil. |
| 4 | **APC**<br>`apc` | car36 | Militär (Schützenpanzer/Sonderwagen) | D | D | D | nur Datenbestand | 94×58 px<br>7.05×4.35 m | offen (Q2: 'SWAT van?') | *offen* | Q1, Q2, Q8 | Nur FXT-Name; nicht in den Fahrzeugtabellen der Stile (Q8). Die Panzer-Spritegruppe enthält eine zweite Wanne (tank_1), die möglicherweise zum APC gehört (unbestätigt). |
| 5 | **Tank**<br>`tank` | car37 | Panzer | ● | ● | ● | fahrbar | 94×58 px<br>7.05×4.35 m | generischer Kampfpanzer | *offen* | Q1, Q3, Q8 | In allen drei Stilen; Wanne = Sprite tank_0. Drehbarer Turm als eigenes Bauteil; Q1: 'What do I look like? The military?' (Lackiererei). |

### 4.4 Schienenfahrzeuge

| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |
|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|
| 1 | **Train** ★<br>`train` | car11 | Schienenfahrzeug (elektrischer Triebzug, U-/Hochbahn) | ● | – | ● | fahrbar (Fahrgast) | 122×40 px<br>9.15×3.00 m | NYC-Subway- bzw. Miami-Metrorail-artiger Triebwagen (Q6 nennt EMD F40PH – passt nicht zum Sprite) | *umstritten* | Q1, Q2, Q3, Q6, Q8 | Q1: 'Enter a train like a car. Mind the gap – and those electric lines.' Stildaten: zwei Wagenkästen (Triebwagen mit Führerstand, Mittelwagen) und drei Fahrwerks-/Drehgestell-Sprites. LC blau, VC rot (gleiche Silhouette). |
| 2 | **Tram**<br>`tram` | car12 | Straßenbahn | – | ● | – | fahrbar (Fahrgast) | 123×47 px<br>9.22×3.52 m | offen (Hypothese: San-Francisco-Cable-Car) | *offen* | Q1, Q2, Q8 | Einziges Straßenbahn-Sprite (Typ 9, nur San Andreas): langer Wagen mit Fensterreihe. Der SA-Stil enthält zusätzlich Zug-Sprites, aber keinen Zug-Fahrzeugtyp. |

### 4.5 Wasserfahrzeuge

| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |
|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|
| 1 | **Boat**<br>`boat` | car13 | Motorboot | M | M | M | nicht fahrbar (Mission) | 54×32 px<br>4.05×2.40 m | rotes Sportboot (Typ) | *offen* | Q1, Q3, Q8 | In allen drei Stilen (Q8). Q3: nicht betretbar. Missionen: Geldübergabe an der Eaglewood-Brücke (Q1 [1283]), No Chins Boot (Q1 [2080]/[2082]). |

### 4.6 Luftfahrzeuge

| # | Name | Typ-ID | Kategorie | LC | SA | VC | Status im Spiel | Draufsicht | Reales Vorbild | Status | Quellen | Besonderheiten |
|---|---|---|---|:-:|:-:|:-:|---|---|---|---|---|---|
| 1 | **Helicopter**<br>`helicopter` | car88 | Hubschrauber | S | S | S | ungenutzt (Stildaten vorhanden) | 125×47 px<br>9.38×3.52 m | offen | *offen* | Q1, Q2, Q4, Q8 | Rotes Hubschrauber-Sprite in allen drei Stilen (Typ 88, Bus-Klasse vtype 0). Kein FXT-Name; laut Q2 im regulären Spiel ungenutzt und nur per manuellem FXT-Eintrag fahrbar ('fährt wie ein LKW'). |

★ = Prototyp

## 5. Sonderrecherchen

### 5.1 Motorräder und Zweiräder

Belegt sind genau **zwei motorisierte Zweiräder**:

| | Bike (`car3`) | Superbike (`car41`) |
|---|---|---|
| Bauart | Cruiser/Chopper mit tiefer Sitzbank, breitem Lenker und Tropfentank | Sportmaschine mit Vollverkleidung, Stummellenker und Höckersitz |
| Vorbild (Q2) | Harley-Davidson (*vermutet*) | Kawasaki Ninja (*vermutet*) |
| Vorkommen | alle drei Städte (Q8); Missionen LC [1021] und VC [3016]–[3027] | alle drei Städte (Q8); geparkt auf Law Island, LC (Q2) |
| Draufsicht (Q8) | 38×16 px ≈ 2,9×1,2 m | 41×13 px ≈ 3,1×1,0 m |
| Besonderheit | im Original 13 Neigungsstufen-Sprites je Typ → Modell erhält eine Neige-Achse (Pivot am Reifenaufstandspunkt) | wie Bike |

Modellierungsbausteine (beide Typen): Vorder- und Hinterrad als **separate Objekte**, Gabel plus Lenker als lenkbare Gruppe (Pivot auf der Lenkachse), Tank, Sitzbank, Motorblock, Auspuff (Cruiser: zwei Schalldämpfer rechts, Superbike: ein Endtopf), Scheinwerfer und Rücklicht. Für die Erkennbarkeit in der Schrägansicht von oben werden Tank, Sitzbank und Lenker etwas überbreit angelegt.

**Fahrräder und sonstige Zweiräder:** In der FXT-Namensliste (Q1) und in der Typtabelle 0–106 (Q2) gibt es **kein Fahrrad**, keinen Roller und kein Moped; die Fahrzeugtabellen der drei Stile (Q8) enthalten nur die beiden Motorräder (Fahrzeugklasse 3). „Bike“ bezeichnet laut Sprite und Q2 ein Motorrad. Fahrräder werden daher **nicht** aufgenommen.

### 5.2 Schienenfahrzeuge

* **Train (`car11`)**: elektrischer Personenzug auf einer Ringlinie mit unter- und oberirdischen Bahnhöfen (Q1 Hilfetext: *„Mind the gap – and those electric lines“*; Missionen [1127]–[1130], [1370]–[1372]). Fahrzeugtyp in LC (blau) und VC (rot), gleiche Silhouette, ca. 125×40 px ≈ 9,4×3,0 m pro Wagen. Die Stildaten enthalten **zwei Wagenkästen** (Triebwagen mit Führerstand, Mittelwagen) und **drei Fahrwerks-/Drehgestell-Sprites**. Es handelt sich um elektrische Personentriebwagen, keine Diesellok; die Wiki-Angabe „EMD F40PH“ (Q6) passt nicht.
* Zugaufbau in der Bibliothek: **Triebwagen** (Führerstand, Front- und Rücklichter) und **Mittelwagen**, beide aus gemeinsamen Komponenten: Drehgestell, Radsatz, Kupplung, Türen, Fenster, Dachlüfter und Stromabnehmerschuh, einzeln exportierbar und zu Zugverbänden kombinierbar.
* **Güterwagen:** kommen im Spiel nicht vor und werden nicht modelliert.
* **Tram (`car12`)**: nur San Andreas (Q8), eigenes Sprite (langer Wagen mit Fensterreihe). Wird als eigenständiges Modell gebaut.

### 5.3 Wasser- und Luftfahrzeuge

* **Boat (`car13`)**: einziges Boot; für den Spieler nicht steuerbar, tritt in Missionen auf.
* **Helicopter (Typ 88)**: in allen drei Stilen mit Fahrzeugdaten und eigenem Sprite (rot), aber ohne FXT-Namen und im regulären Spiel ungenutzt (Q2). Wird wegen des Vollständigkeitsziels modelliert und gekennzeichnet.
* Flugzeuge kommen nicht vor.

## 6. Offene Punkte

1. Breakdown Truck und APC haben keine Fahrzeugdaten in den Stilen: Sie werden nach Fahrzeugtyp ohne Draufsicht modelliert. Für den APC ist zu prüfen, ob die zweite Panzerwanne (`tank_1`) zu ihm gehört.
2. Panzerturm: zugehöriges Sprite in den Stildaten identifizieren.
3. Abweichungen der PlayStation-Fassung (nicht Teil der Referenz).

## 7. Quellen

* **Q1** – [ENGLISH.FXT – Originaltextdatei von GTA 1 (PC), Textdump](https://github.com/bramus/gta-js-resources/blob/HEAD/data/daniel-marschall/files/GTADATA/ENGLISH_FXT.TXT) – Primärquelle (Spieldaten)
* **Q2** – [Unofficial GTA Reference: Dat_Cars & Obj_PARKED (ZyNTaX, schu, N. Weiler, C. Turner, BMG, M. Mendelsohn; Stand 21.12.1997)](https://github.com/bramus/gta-js-resources/blob/HEAD/data/reference/Dat_Cars.html) – zeitgenössische Community-Dokumentation der Spieldaten (Spalte 'real name' = Community-Zuordnung)
* **Q3** – [Area GTA (gta-rdy.jp) – GTA Car Database inkl. Draufsicht-Sprites](https://github.com/bramus/gta-js-resources/blob/HEAD/data/gta-rdy-jp/gta1/cars.html) – Fanseite, Stadt-Zuordnung, Werte, Draufsichten
* **Q4** – [VBGAMER45/gta1-webedition – carNames.ts (aus STYLE00x.G24 ausgelesene Fahrzeugtypen je Stadt)](https://github.com/VBGAMER45/gta1-webedition/blob/HEAD/src/data/carNames.ts) – Fanprojekt, aus Spieldaten abgeleitet
* **Q5** – [IGCD.net – Grand Theft Auto (1997), Fahrzeugliste](https://www.igcd.net/game.php?id=248048) – Datenbank reale Vorbilder (Community)
* **Q6** – [GTA Wiki (Fandom) – Einzelartikel (Cossie, Panther, Penetrator, Train)](https://gta.fandom.com/wiki/Vehicles_in_GTA_(1997_game)) – Fan-Wiki
* **Q7** – [GTAForums – 'Vehicles of GTA 1/London 1961 & 1969'](https://gtaforums.com/topic/917242-vehicles-of-gta-1london-1961-1969/) – Forum, Community-Recherche
* **Q8** – [STYLE001–003.G24 – Original-Stildateien von GTA 1 (car_info, Sprites), lokal ausgelesen](https://archive.org/details/gta1_cd) – Primärquelle (Spieldaten); Format nach DMA 'GTA Data Formats' (cds.doc)
