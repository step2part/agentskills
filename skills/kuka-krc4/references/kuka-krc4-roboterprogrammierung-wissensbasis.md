# KUKA-KRC4-Roboterprogrammierung – vollständige Wissensbasis aus RoboMan-KRL

Stand: 09.08.2026

Zielsystem dieses Repositorys: KUKA KR 210 R3100 ultra, KR C4, KSS 8.5.9

Zweck: Fachreferenz, Inbetriebnahmeleitfaden, Fehlergedächtnis und Grundlage für einen späteren Codex-Skill

> **Sicherheitsgrenze:** Dieses Dokument ersetzt weder die zur konkreten KSS-, Roboter- und Technologiepaketversion gehörenden KUKA-Betriebs- und Programmieranleitungen noch Risikobeurteilung, Schutzkonzept, Maschinenabnahme oder qualifiziertes Personal. Normale KRL-Ein-/Ausgänge sind keine Sicherheitsfunktionen. Änderungen an Bewegungen, Werkzeugen, Basen, Safety, Feldbus, SPS, CNC oder Aktoren dürfen erst nach Sicherung, Offlineprüfung und kontrolliertem T1-Test an der realen Anlage freigegeben werden.

## Inhaltsverzeichnis

1. [Geltungsbereich und Quellenbewertung](#1-geltungsbereich-und-quellenbewertung)
2. [Die zehn wichtigsten Regeln](#2-die-zehn-wichtigsten-regeln)
3. [Zielanlage und Systemarchitektur](#3-zielanlage-und-systemarchitektur)
4. [Sicherheit und Betriebsarten](#4-sicherheit-und-betriebsarten)
5. [KRC4-, KSS- und WorkVisual-Grundlagen](#5-krc4--kss--und-workvisual-grundlagen)
6. [KRL-Dateien, Module und Sichtbarkeit](#6-krl-dateien-module-und-sichtbarkeit)
7. [KRL-Syntax und Datentypen](#7-krl-syntax-und-datentypen)
8. [Bewegungsprogrammierung](#8-bewegungsprogrammierung)
9. [Koordinatensysteme, Tool, Base und Vermessung](#9-koordinatensysteme-tool-base-und-vermessung)
10. [S/T-Bits, Achskonfiguration und Toolwechsel](#10-st-bits-achskonfiguration-und-toolwechsel)
11. [Advance Run, Genauhalt, Wartebefehle und I/O](#11-advance-run-genauhalt-wartebefehle-und-io)
12. [Projektstruktur und Zuständigkeiten](#12-projektstruktur-und-zuständigkeiten)
13. [Hauptablauf und Bauteil-Tracking](#13-hauptablauf-und-bauteil-tracking)
14. [Paletten, Kamera, Eckenmessung und Aufnahme](#14-paletten-kamera-eckenmessung-und-aufnahme)
15. [Keyence-IL-Dickenmessung](#15-keyence-il-dickenmessung)
16. [QR-Code, Strings und Datenkonsistenz](#16-qr-code-strings-und-datenkonsistenz)
17. [EthernetKRL und externe Geräte](#17-ethernetkrl-und-externe-geräte)
18. [Greifer, Magnet, Türen und reale Ausgänge](#18-greifer-magnet-türen-und-reale-ausgänge)
19. [CNC-/Roboter-Handshake](#19-cnc-roboter-handshake)
20. [Fehlerbehandlung und Wiederanlauf](#20-fehlerbehandlung-und-wiederanlauf)
21. [Test- und Inbetriebnahmestrategie](#21-test--und-inbetriebnahmestrategie)
22. [Änderungsworkflow und Qualitätssicherung](#22-änderungsworkflow-und-qualitätssicherung)
23. [Gute und negative Erfahrungen](#23-gute-und-negative-erfahrungen)
24. [Fehlersuche nach Symptomen](#24-fehlersuche-nach-symptomen)
25. [Release des CNC-PC-Generators](#25-release-des-cnc-pc-generators)
26. [Abnahme- und Produktionsfreigabe](#26-abnahme--und-produktionsfreigabe)
27. [Vorlage für neue KRL-Module](#27-vorlage-für-neue-krl-module)
28. [Umwandlung in einen Codex-Skill](#28-umwandlung-in-einen-codex-skill)
29. [Quellen und weiterführende Unterlagen](#29-quellen-und-weiterführende-unterlagen)

## 1. Geltungsbereich und Quellenbewertung

Diese Wissensbasis fasst den aktuellen Quellstand, die Modulhandbücher, Testprogramme, die SPS-/CNC-Dokumentation, die EthernetKRL-Konfigurationen, den langen Änderungsverlauf und den PC-Releaseprozess zusammen. Sie unterscheidet bewusst zwischen allgemeinem KUKA-Wissen und anlagenspezifischen Fakten.

### 1.1 Evidenzklassen

| Kennzeichnung | Bedeutung | Verwendung |
|---|---|---|
| **KUKA/KSS** | Allgemeines Verhalten von KRC4/KSS/KRL | Mit der Handbuchversion der Zielsteuerung abgleichen |
| **REPO-AKTUELL** | Im aktuellen Ordner `R1/` implementiert | Primäre technische Quelle für diese Anlage |
| **REAL BESTÄTIGT** | Im Änderungslog oder Testprotokoll ausdrücklich an der Anlage bestätigt | Darf trotzdem nur im bestätigten Kontext wiederverwendet werden |
| **KONVENTION** | Bewährte Projektregel | Bei Abweichung begründen und erneut testen |
| **OFFEN/GEPLANT** | Noch nicht kompiliert, nicht eingespielt oder nicht real getestet | Keine Produktionsfreigabe |
| **HISTORISCH** | Nur in `old/` oder archivierten Dokumenten | Nicht blind zurückkopieren |

### 1.2 Rangfolge der Quellen

Bei Widersprüchen gilt folgende Reihenfolge:

1. Tatsächlicher Maschinenstand und freigegebenes KUKA-Archiv.
2. Aktuelle Dateien unter `R1/`.
3. `R1/Program/AENDERUNGSLOG.md` und aktuelle Modul-READMEs.
4. Aktuelle Testprogramme unter `R1/Program/testing/`.
5. Root-Dokumente wie `README.md`, `README_PROGRAMME.md` und `README_AI.md`.
6. Archivierte Dokumente unter `docs/`.
7. `old/R1_alt/` nur als historische Vergleichsquelle.

`SPS_DMF220/` beschreibt einen detaillierten, aber noch nicht in STEP 7 kompilierten oder an der Maschine getesteten Entwurf. Er ist deshalb **nicht** gleichbedeutend mit dem realen SPS-Stand.

### 1.3 Bereits erkannte Dokumentationsdrift

- Der aktuelle `Main.src` erzwingt eine Doppelgreifer-Pipeline mit Palettengreifer 2 und Nebengreifer 1. Ältere Dokumente beschreiben noch frei wählbare Einzel-/Doppelgreifermodi.
- Aktuell steht `m_pal_abl_kipp_dicke=50.0`; ein älterer Änderungslogeintrag nennt 40 mm.
- Aktuell stehen `sensoren_aktiv=FALSE` und `m_mit_tuer_frgb=FALSE`. Das sind Inbetriebnahmeeinstellungen, keine Produktionsfreigabe.
- Die allgemeine KRL-Referenz behauptet teilweise, Integervergleiche dürften nicht mit `AND`/`OR` verbunden werden. Der aktuelle, auf das Zielsystem ausgerichtete Code verwendet solche Ausdrücke vielfach. Die pauschale Behauptung ist daher nicht als Regel zu übernehmen.
- „Jedes KRL-Programm braucht immer SRC und DAT“ ist zu absolut. Das Repo verwendet häufig Paare, besitzt aber auch reine SRC-Module. Eine DAT-Datei ist erforderlich, wenn Modul- oder Inlineform-Daten sie benötigen, nicht allein wegen der Dateiendung SRC.
- „Variablen niemals in SRC deklarieren“ ist falsch. Lokale Deklarationen am Anfang einer `DEF`/`DEFFCT` sind normal; modulweite Daten gehören in DAT, projektweit globale Daten in bewusst gewählte globale Datenmodule.

## 2. Die zehn wichtigsten Regeln

1. **Nie eine Bewegung isoliert beurteilen.** Tool, Base, S/T, aktuelle Achsstellung, Lastdaten, Approximation, Vorgänger- und Nachfolgerbewegung gehören immer zusammen.
2. **Große Orientierungsänderungen nicht als LIN erzwingen.** Erst einen sicheren PTP-Orientierungs-/Zwischenpunkt herstellen, dann linear zustellen.
3. **Bei geänderter Orientierung S/T nicht blind aus einer fremden Teach-Pose übernehmen.** Aktuelle Achskonfiguration oder real bestätigte vollständige Pose verwenden.
4. **Nach Unterprogrammen mit `BAS(#INITMOV,0)` Tool und Base wiederherstellen.** Im Repo betrifft das insbesondere Sensoraufrufe.
5. **An I/O-Handshakes exakt anhalten.** Kein `C_DIS` am Punkt, der Türen, Greifer, Magnet, Startimpuls oder Zustandsübernahme freigibt.
6. **Testprogramme dürfen keine eigene Ersatz-Prozesslogik enthalten.** Sie sollen Parameter setzen und die produktiven Module aufrufen.
7. **Zustand bauteilbezogen speichern.** QR-Daten, Maße, Greifer, Ort und Aufspannung dürfen in der Doppelgreifer-Pipeline nicht nur in globalen Arbeitspuffern leben.
8. **Keine unbestätigten Werte erfinden.** Positions-, Tool-, Base-, I/O-, M-Code- und Technologieannahmen als offen markieren und fail-closed behandeln.
9. **Erst sichern, dann ändern, dann offline prüfen, dann T1 testen.** Einen sicheren Rückweg und Rollback vor dem ersten Lauf festlegen.
10. **„Kompiliert“ ist nicht „sicher“, „simuliert“ ist nicht „real bestätigt“ und „einmal funktioniert“ ist keine robuste Freigabe.**

## 3. Zielanlage und Systemarchitektur

### 3.1 Komponenten

| Komponente | Stand im Repo |
|---|---|
| Roboter | KUKA KR 210 R3100 ultra |
| Steuerung | KR C4 |
| Systemsoftware | KSS 8.5.9 |
| Bedienung/Engineering | smartPAD, WorkVisual bzw. OfficeLite |
| Werkzeuge | Kamera, Greifer 1, Greifer 2, Keyence-IL-Sensor |
| Vision | Keyence VS über EthernetKRL |
| Distanz/Dicke | Keyence IL über EthernetKRL |
| Bearbeitungsmaschine | DMF 220 / SINUMERIK-/S7-Umfeld |
| Zusatzsysteme | Beckhoff CX2020, QR-Datenverteiler, Drucker |
| PC-Anwendung | `.NET`-basierter CNC Program Generator unter `new_cnc_generator/` |

### 3.2 Daten- und Steuerfluss

```text
Palette -> Keyence VS Gesamtbild -> Keyence IL -> QR -> vier Ecken
        -> Greiferaufnahme -> Bürsten -> CNC Aufspannung 1
        -> CNC-Entnahme -> Messen -> Wenden -> CNC Aufspannung 2
        -> CNC-Entnahme -> Messen -> Beschriften -> Rückwenden
        -> Greiferübergabe -> Zielpalette

KRC4 <-> digitale/analoge I/O <-> Beckhoff/SPS/DMF220
KRC4 <-> EthernetKRL <-> Keyence VS / Keyence IL / CX2020 / Drucker
```

### 3.3 Aktueller Produktionsansatz

Der aktuelle Hauptablauf ist keine einfache lineare Einteilfolge mehr, sondern eine Zustandsmaschine für zwei parallel verfolgte Bauteile. Ziel ist, die CNC möglichst durchgehend zu belegen. Die Slots `bt1_*` und `bt2_*` gehören zu Bauteilen, nicht dauerhaft zu Greifern.

Fest erzwungene Rollen:

- `m_pal_greifer=2`: Greifer 2 holt Rohteile von Paletten und legt Fertigteile auf Paletten ab.
- `m_neben_greifer=1`: Greifer 1 übernimmt CNC-Entnahme und Zwischenstationen.
- Die Fertigteilübergabe von G1 nach G2 erfolgt über `Bauteil_Uebergabe()`.

Andere Rollenzuordnungen werden in `Main.src` absichtlich abgewiesen.

## 4. Sicherheit und Betriebsarten

### 4.1 Grundsatz

Der Systemintegrator trägt die Verantwortung für die Gesamtanlage. Roboterprogrammierung darf vorhandene Schutzfunktionen nicht umgehen. Sicherheitszaun, Schutztüren, Zustimmtaster, Not-Halt, sichere Achs-/Raumüberwachung und Maschinenverriegelungen müssen unabhängig von normaler KRL-Prozesslogik funktionieren.

KUKA beschreibt für KR C4 unter anderem integrierte, zweikanalige Sicherheitsfunktionen und eine sicher überwachte maximale Geschwindigkeit von 250 mm/s in T1. Das ist eine technische Obergrenze, keine Empfehlung, neue Bahnen mit 250 mm/s zu testen.

### 4.2 Betriebsarten praktisch behandeln

| Betriebsart | Bedeutung für die Arbeit |
|---|---|
| T1 | Manuell, reduzierte Geschwindigkeit; erste reale Tests, Zustimmtaster und Start gedrückt halten |
| T2 | Manuell mit hoher Geschwindigkeit; nicht für erste Bahnvalidierung verwenden |
| AUT | Automatik aus der Bedienoberfläche; erst nach abgeschlossener Einzel- und Kettentestung |
| AUT EXT | Extern gesteuerter Automatikbetrieb; nur mit vollständig geprüftem Signalvertrag und Zellprogramm |

Erste reale Tests immer in T1 mit sehr niedrigem Override, freier Sicht, geräumter Zelle und einer zweiten qualifizierten Person durchführen. Die Hand am smartPAD ersetzt keine sichere Planung.

### 4.3 Vor jeder Bewegung

- Maschinen- und Roboterarchiv erstellen.
- Realen Tool-, Last-, Base- und Mastering-Stand prüfen.
- Zelle räumen; Spannmittel, Türen, Paletten, Kabel und Medien prüfen.
- Reale Bauteilbelegung und Greiferbelegung mit den Testparametern abgleichen.
- Zielpunkt und komplette Zwischenbahn visualisieren.
- Achsgrenzen, Singularitäten, Handachsen und externe Achsen beachten.
- `$OV_PRO` niedrig setzen; im Projekt zusätzlich die passende `v_ptp_*`/`v_lin_*`-Stufe wählen.
- Rückweg und Abbruchreaktion vor dem Start kennen.
- Keine Ausgänge erzwingen, um einen Handshake „schnell“ zu überbrücken.

### 4.4 Aktuelle gefährliche Defaults

Im aktuellen `Betriebsarten.dat` stehen:

```krl
DECL GLOBAL BOOL sensoren_aktiv=FALSE
DECL GLOBAL BOOL m_mit_tuer_frgb=FALSE
DECL GLOBAL BOOL m_cnc_testbetrieb=FALSE
```

Folgen:

- `sensoren_aktiv=FALSE` überspringt Greifer-/Bauteilprüfungen in mehreren Abläufen.
- `m_mit_tuer_frgb=FALSE` wählt den vereinfachten manuellen CNC-Ablauf. OUT22, IN17, OUT23 und Fehlerentladen werden dort nicht vollständig verarbeitet.
- Diese Werte dürfen vor einer Produktionsfreigabe nicht unbemerkt bleiben. Ihre gewünschte Stellung muss Teil einer signierten Abnahmecheckliste sein.

## 5. KRC4-, KSS- und WorkVisual-Grundlagen

### 5.1 Was KSS ausführt

KUKA System Software interpretiert KRL und steuert Bewegung, Ablauf, I/O und Technologiepakete. Das Projekt zielt ausdrücklich auf KSS 8.5.9. Syntax oder Systemvariablen aus anderen KSS-Versionen nicht ungeprüft übernehmen.

### 5.2 WorkVisual-Projekt und Maschinenstand

Vor Änderungen:

1. Aktives Projekt von der Steuerung sichern und eindeutig benennen.
2. Vollständiges KUKA-Archiv der Steuerung erstellen.
3. KSS-Version, Roboter, TechPackages, Feldbus, Safety-Prüfsumme und aktive Projektversion dokumentieren.
4. Projektkopie für die Änderung anlegen; nicht direkt im einzigen Maschinenprojekt experimentieren.
5. Nach Änderungen WorkVisual-Fehlerliste, KRL-Übersetzung und I/O-Mapping prüfen.
6. Aktivierung/Deployment nur im dafür zulässigen Anlagenzustand durchführen.
7. Nach Aktivierung Meldungen, Buszustand, Safety-Prüfsumme und Programmselektion prüfen.

Ein komplettes `$config.dat`, Tool-/Base-Daten oder Safety-Projekt niemals aus dem Repo pauschal über einen unbekannten Maschinenstand kopieren. Zuerst diffen, Besitz jeder Änderung klären und nur den freigegebenen Umfang übertragen.

### 5.3 Remotezugriff absichern

Für KSS 8.3 bis 8.5 veröffentlichte KUKA einen Hinweis zur Absicherung des WorkVisual Service Host. Standardzugänge ändern, Netzsegmentierung verwenden und die für die konkrete KSS-Version vorgesehene Zugriffsschutzlösung prüfen. Private Schlüssel, Passwörter und produktive Lizenzen gehören nicht ins Repository.

### 5.4 Archiv ist mehr als Git

Git sichert Quelltext, aber nicht automatisch:

- Mastering-/Kalibrierdaten,
- reale Tool-/Base-Vermessung,
- Safety-Konfiguration und Prüfsummen,
- Feldbus-/TechPackage-Zustand,
- aktive SPS-/NC-Stände,
- Laufzeitdaten und Bedienereinstellungen.

Für einen wiederherstellbaren Stand sind Git-Commit, KUKA-Archiv, WorkVisual-Projekt, SPS-Archiv, NC-Archiv und ein Abnahmeprotokoll gemeinsam erforderlich.

## 6. KRL-Dateien, Module und Sichtbarkeit

### 6.1 SRC und DAT

Typisches Repo-Muster:

- `.src`: ausführbarer Code mit `DEF`, `GLOBAL DEF` oder `DEFFCT`.
- `.dat`: Modulvariablen, Konstanten, Inlineform-Daten und `EXT`-Deklarationen.

Ein passendes DAT ist im Projekt üblich, aber nicht für jedes SRC zwingend. `Keyence_Foto.src` ist beispielsweise ein reines SRC-Modul.

### 6.2 Direktiven

```krl
&ACCESS RVO
&REL 1
&PARAM DISKPATH = KRC:\R1\Program\Ordner
```

- `&ACCESS` steuert Zugriffsrechte.
- `&REL` ist die Revisionsangabe des Moduls, nicht die alleinige Produktversion.
- `&PARAM DISKPATH` muss dem Zielpfad entsprechen.

### 6.3 Sichtbarkeitsregeln

| Ort | Sichtbarkeit | Geeignet für |
|---|---|---|
| lokale `DECL` in `DEF`/`DEFFCT` | nur diese Routine | temporäre Werte, Schleifenzähler, Zielkopien |
| Modul-DAT | Routinen desselben Moduls | EKI-Status, Modulkonstanten, persistente Moduldiagnose |
| `GLOBAL DEF` | projektweit aufrufbar, wenn extern deklariert | Bibliotheks-/Servicefunktionen |
| `R1/System/$config.dat` | projektweit global | laufender Prozesszustand und I/O-Aliase; sparsam ändern |
| `Betriebsarten.dat` | projektweit global | Bedien-, Test- und Kalibrierparameter |
| `Global_Variables.dat` | projektweit global | eingelernte Positionen und zentrale Frames |
| `Ecken_Einstellungen.dat` | projektweit global | Kamera-/Eckenmessparameter |

Modul-DAT-Variablen sind nicht automatisch von einem anderen Modul sichtbar. Entweder eine globale Variable bewusst in ein globales Datenmodul verschieben, einen Parameter übergeben oder einen `GLOBAL DEF`-Wrapper anbieten.

### 6.4 Externe Aufrufe

Der Aufrufer deklariert fremde Routinen in seinem DAT:

```krl
EXT BAS(BAS_COMMAND :IN, REAL :IN)
EXT CNC_beladen(BOOL :IN)
EXT CNC_entladen(REAL :IN)
EXT KeyVsSendString(CHAR [] :IN)
```

Signatur, Parametertypen und Richtungen müssen exakt zur Implementierung passen.

## 7. KRL-Syntax und Datentypen

### 7.1 Eigenschaften

- KRL ist nicht case-sensitiv; trotzdem einheitlich schreiben.
- Anweisungen werden nicht mit Semikolon abgeschlossen; `;` beginnt einen Kommentar.
- Arrays sind im Projekt 1-basiert.
- Neue Bezeichner für das Ziel-KSS auf höchstens 24 Zeichen begrenzen.
- Aktuelle KRL-/XML-Dateien unter `R1` sind ASCII und verwenden CRLF. Diese Kompatibilität beibehalten.

### 7.2 Häufige Typen

```krl
DECL BOOL freigabe
DECL INT zaehler
DECL REAL dicke
DECL CHAR text[128]
DECL AXIS achsen
DECL FRAME basis
DECL POS pose_ohne_st
DECL E6POS pose_mit_st
```

`E6POS` enthält X/Y/Z, A/B/C, S/T und optional externe Achsen E1 bis E6. Positionskopien nicht nur als „Koordinate“, sondern als komplette kinematische Vorgabe verstehen.

### 7.3 Arrays und Grenzen

```krl
DECL REAL messwerte[3]

FOR i = 1 TO 3
   messwerte[i] = 0.0
ENDFOR
```

Index 0 ist bei normalen KRL-Arrays ungültig. Das reale Projektproblem `TOOL_DATA[0]` wurde beseitigt, indem für Flanschbetrieb `$TOOL=$NULLFRAME` verwendet wurde.

### 7.4 Bedingungen

```krl
IF (palnr < 2) OR (palnr > 8) THEN
   HALT
   RETURN
ENDIF

IF sensor_ok AND freigabe_ok THEN
   ; ...
ENDIF
```

Für dieses Zielsystem nicht die veraltete Pauschalregel übernehmen, Integervergleiche dürften nie mit `AND`/`OR` kombiniert werden. Der aktuelle Code nutzt genau solche geklammerten Ausdrücke. Trotzdem komplexe Bedingungen in benannte Teilprüfungen zerlegen, wenn Diagnose oder Kausalität sonst unklar wird.

### 7.5 Schleifen und Verlassen

KRL unterstützt `FOR`, `WHILE`, `REPEAT ... UNTIL`, `SWITCH` und `EXIT`. `RETURN` verlässt die Routine. Nach einem Fehler-`HALT` zusätzlich `RETURN` vorsehen, damit ein späteres Startsignal nicht ungewollt im Rest der Routine weiterläuft.

### 7.6 Initialisierung

Bewegungsprogramme beginnen im Repo mit:

```krl
GLOBAL INTERRUPT DECL 3 WHEN $STOPMESS==TRUE DO IR_STOPM()
INTERRUPT ON 3
BAS(#INITMOV,0)
```

Dieses Muster nicht entfernen. Nach der Initialisierung Tool, Base, Geschwindigkeit und Approximation explizit für den folgenden Prozess setzen.

## 8. Bewegungsprogrammierung

### 8.1 Bewegungsarten

| Befehl | Bahn | Geeigneter Einsatz |
|---|---|---|
| `PTP` | achsinterpoliert, TCP-Bahn nicht geradlinig | weite Wege, sichere Zwischenpunkte, große Orientierungswechsel |
| `LIN` | kartesisch linear | definierte Zustellung, Rückzug, Prozessbahn |
| `CIRC` | Kreisbahn | definierte Kreisbewegung |
| Spline-Befehle | kontinuierlicher Spline | nur nach eigener Planung/Validierung; im aktuellen Kern nicht maßgeblich |

PTP ist nicht automatisch kollisionsfrei. Es kann zwischen zwei sicheren Punkten eine unerwartete TCP-Bahn oder Handachsbewegung erzeugen. Immer die gesamte Bewegung prüfen.

### 8.2 Geschwindigkeit

Projektkonvention:

```krl
BAS(#VEL_PTP, v_ptp_langsam)
PTP p_sicher

BAS(#VEL_CP, v_lin_schnecke)
LIN p_greifen
```

Die Geschwindigkeit direkt vor jeder Bewegung setzen. Damit ist beim Review sichtbar, welche Stufe tatsächlich gilt.

Aktuelle Stufen in `Betriebsarten.dat`:

- PTP: 20, 40, 60, 80 Prozent.
- LIN: 0.1, 0.5, 1.0, 1.5 m/s.
- Drucker: 0.1 m/s.
- Bürste: 0.5 m/s.

Diese Werte sind Anlagenparameter, keine allgemeinen Empfehlungen. Der smartPAD-Override wirkt zusätzlich.

### 8.3 Große Orientierungsänderungen

Reale negative Erfahrung: Eine LIN-Fahrt mit ungefähr 180° C-Änderung an der Wendestation erzeugte eine gefährliche, nach unten durchschwenkende Bewegung.

Sicheres Muster:

```krl
; 1. An bestätigtem Freiraumpunkt orientieren
p_temp = $POS_ACT
p_temp.C = $POS_ACT.C + 180.0
BAS(#VEL_PTP, v_ptp_langsam)
PTP p_temp

; 2. Danach mit unveränderter Orientierung linear zustellen
p_ziel = p_ablage
BAS(#VEL_CP, v_lin_schnecke)
LIN p_ziel
```

Keine starre universelle Gradgrenze als Sicherheitsgarantie verwenden. Schon kleine Orientierungsänderungen können nahe Singularitäten problematisch sein; große Änderungen sind besonders kritisch.

### 8.4 Relative Korrekturen

Immer aus einem unveränderten Referenzwert neu ableiten:

```krl
p_korr = pos_cnc_ablage
p_korr.X = pos_cnc_ablage.X + m_cnc_versatz_x
p_korr.Y = pos_cnc_ablage.Y + m_cnc_versatz_y
```

Nicht einen bereits korrigierten Wert erneut korrigieren. So wurde im CNC-Ablauf verhindert, dass sich Offsets über Entladen, Wenden und zweite Aufspannung aufsummieren.

### 8.5 Approximation

`C_DIS`/`C_PTP` reduziert Zykluszeit, darf aber nicht an Punkten verwendet werden, an denen der reale Standort eine Bedingung erfüllt:

- vor Türöffnen/-schließen,
- vor Magnet-/Greiferaktion,
- vor Messaufnahme,
- vor Übergabe,
- vor CNC-Start oder Zustandsübernahme,
- vor einem Diagnose-HALT.

Im aktuellen CNC-Ablauf wird die Warteposition vor dem Türabschluss bewusst ohne Approximation angefahren.

## 9. Koordinatensysteme, Tool, Base und Vermessung

### 9.1 Vier Ebenen auseinanderhalten

- WORLD: Zellkoordinatensystem.
- ROBROOT: Roboteraufstellung relativ zur Welt.
- BASE: Werkstück-/Stationskoordinatensystem.
- TOOL: TCP relativ zum Flansch.

Eine Position ist nur zusammen mit aktivem Tool und Base eindeutig.

### 9.2 Repo-Zuordnung

```krl
$TOOL = TOOL_DATA[1]       ; Kamera
$TOOL = TOOL_DATA[2]       ; Greifer 1
$TOOL = TOOL_DATA[3]       ; Greifer 2
$TOOL = TOOL_DATA[4]       ; IL-Sensor

$BASE = $NULLFRAME         ; WORLD
$BASE = BASE_DATA[1]       ; CNC
$BASE = BASE_DATA[palnr+2] ; Paletten
```

Diese Zuordnung ist anlagenspezifisch. Vor Übernahme auf eine andere Steuerung Tool-/Base-Nummern und Messdaten neu verifizieren.

### 9.3 Vermessungsreihenfolge

1. Roboter vollständig und korrekt justieren/masteren.
2. Mechanik, Flansch, Werkzeug und Lastdaten prüfen.
3. TCP und Werkzeugorientierung vermessen.
4. Werkzeuglast und Zusatzlasten eintragen/prüfen.
5. Stations-/Paletten-Basen vermessen.
6. Erst danach Positionen fein einlernen.

Eine Bahnkorrektur darf keinen Mastering-, Tool- oder Base-Fehler kaschieren.

### 9.4 Frame-Transformation

```krl
p_world = $BASE : p_lokal
```

Im Palettenprozess wird dies verwendet, wenn lokale Palettenpositionen für eine kamerabasierte Weltkoordinatenauswertung benötigt werden. Transformation, Achs-/Kantenbezeichnung und spätere CX-Zuordnung separat prüfen.

## 10. S/T-Bits, Achskonfiguration und Toolwechsel

### 10.1 Bedeutung

`S` beschreibt den Roboterstatus, `T` die Turn-Konfiguration der Achsen. Zwei kartesisch identische TCP-Posen können mit unterschiedlichen S/T-Werten sehr verschiedene Achsstellungen ergeben.

### 10.2 Reale Fehlerbilder

- `Unerreichbarer Punkt`, obwohl X/Y/Z plausibel wirken.
- A6 dreht etwa 180°.
- Hand „wickelt“ sich auf dem Hinweg auf und auf dem nächsten Punkt wieder ab.
- Roboter wechselt die Armseite.
- Tool zeigt nach oben statt nach unten.

### 10.3 Regeln

- Bei kleiner reiner Translation die bestätigte vollständige Pose beibehalten.
- Bei großer Orientierungsänderung nicht S/T einer Pose für eine andere Orientierung weiterverwenden.
- Nach komplexer Fahrt eine neue Zielpose ggf. aus `$POS_ACT` aufbauen und nur die notwendigen Komponenten ändern.
- Für bekannte problematische Paletten vollständige real bestätigte Anfahrtspose verwenden, nicht nur X/Y/Z mit aktueller Orientierung mischen.
- S/T niemals „durchprobieren“, während die Zelle belegt ist. Varianten einzeln im Freiraum testen.

### 10.4 Toolwechsel ohne Achsbewegung verstehen

Ein Wechsel von `$TOOL` bewegt die Achsen nicht, verändert aber die berechnete TCP-Pose. Direkt danach eine fremde komplette E6POS anzufahren kann einen Flip auslösen.

Bewährtes Repo-Muster:

```krl
$TOOL = TOOL_DATA[4]
p_il = $POS_ACT
p_il.X = ziel_x
p_il.Y = ziel_y
p_il.Z = ziel_z
PTP p_il
```

Beim Wechsel IL → Kamera wurden C sowie aktuelle S/T bewusst beibehalten. Das Kamerabild darf gedreht sein, wenn dadurch eine gefährliche A6-Umdrehung vermieden wird und die Bildauswertung die Orientierung verträgt.

### 10.5 Drucker-Erfahrung

Für beide Greifer ist am Drucker `S 2 / T 35` als Variante 4 real bestätigt. `S 2 / T 11` verursachte bei Greifer 1 eine unnötige Handdrehung. Diese Werte gelten nur für die aktuelle Druckerpose und ersetzen keine allgemeine S/T-Regel.

## 11. Advance Run, Genauhalt, Wartebefehle und I/O

### 11.1 Vorlauf

KSS plant Bewegungen voraus. Befehle, die den Vorlauf stoppen, beeinflussen Bahnverschleifung und Timing. Deshalb I/O nicht nur anhand der Textreihenfolge beurteilen; prüfen, wann der Hauptlauf die Stelle real erreicht.

`WAIT SEC 0` wird im Repo eingesetzt, um den Vorlauf zu synchronisieren, etwa nach einer IL-Rückfahrt oder einem Toolwechsel. Es ist kein Ersatz für einen geometrisch sicheren Genauhalt oder eine reale Rückmeldung.

### 11.2 I/O

```krl
$OUT[1] = TRUE
WAIT FOR $IN[1]
PULSE($OUT[23], TRUE, 0.5)
```

Ein `WAIT FOR` ohne Timeout kann endlos blockieren. Das kann für eine zwingende Maschinenverriegelung korrekt sein, erschwert aber Diagnose und Wiederanlauf. Für Kommunikationsgeräte sind Timeout, Fehlermeldung und definierte Abbruchreaktion meist besser.

### 11.3 Impulse

Der CNC-Start nutzt einen nativen KRL-500-ms-Impuls. Vorteil: Der Ausgang wird zeitgesteuert zurückgenommen, auch wenn der Interpreter während der Impulszeit angehalten wird. Trotzdem muss die Gegenseite flankenorientiert und gegen Mehrfachstart verriegelt sein.

### 11.4 Interrupts

Den Standard-Stop-Interrupt nicht entfernen. Eigene Interrupts nur einsetzen, wenn Priorität, Aktivierung, Deaktivierung, Bremsreaktion, Wiederanlauf und Wechselwirkung mit dem Vorlauf verstanden und getestet sind.

## 12. Projektstruktur und Zuständigkeiten

```text
R1/
├── EthernetKRL/             XML-Kanäle für VS, IL, CX2020 und Drucker
├── Program/
│   ├── Main.src/.dat        Doppelgreifer-Zustandsmaschine und Tracking
│   ├── Paletten/            An-/Abfahrt, Messen, Aufnahme, Ablage
│   ├── Stationen/           CNC, Wenden, Bürsten, Drucker, Übergabe
│   ├── Service/             Greifer, CNC-Magnet, CNC-Türen
│   ├── Keyence IL/          IL-Kommunikation und Referenzierung
│   ├── Keyence VS/          Vision-Kommunikation und Parser
│   ├── QR_Code/             QR, Druckdaten, CX2020-Sendung
│   └── testing/             zentrale und spezialisierte Tests
└── System/
    ├── $config.dat          I/O-Aliase und globaler Laufzeitstatus
    ├── Betriebsarten.dat    Bedien-, Kalibrier- und Prozessparameter
    ├── Ecken_Einstellungen.dat
    └── Global_Variables.dat Positionen und zentrale Frames
```

### 12.1 Eigentumsregel für Daten

| Datenart | Datei |
|---|---|
| physische Teach-Position | `Global_Variables.dat` |
| Bedien-/Testschalter, Offsets, Geschwindigkeiten | `Betriebsarten.dat` |
| Eckenfahrt, Skalierung, Soft-Event-Zuordnung | `Ecken_Einstellungen.dat` |
| laufender Zustand, Ergebnis, Tracking, I/O-Alias | `$config.dat` |
| modulinterne Puffer/Diagnose | jeweiliges Modul-DAT |

Diese Trennung war eine der wichtigsten Verbesserungen gegenüber dem Altstand.

## 13. Hauptablauf und Bauteil-Tracking

### 13.1 Zustände

| Zustand | Aufgabe |
|---:|---|
| 10 | erstes Teil holen und erste Aufspannung laden |
| 20 | zweites Teil vorbereiten |
| 30 | Teil 1 entladen, Teil 2 laden, Teil 1 wenden |
| 40 | Teil 2 entladen, Teil 1 zweite Aufspannung laden, Teil 2 wenden |
| 50 | Teil 1 fertig entladen/finalisieren, Teil 2 zweite Aufspannung laden |
| 60 | Teil 2 fertig entladen/finalisieren, Nachschub laden |
| 80 | einzelnes Restteil fertigstellen |
| 87 | sicherer Fehlerzustand mit erhaltenem Tracking |
| 90 | Ende |

### 13.2 Was pro Bauteil gespeichert wird

- eindeutige Bauteil-ID,
- Phase und Ort,
- zugeordneter Greifer,
- Palette und Position,
- Aufspannung und Wendezustand,
- Roh-, Zwischen- und Enddicke,
- Länge/Breite/Eckpunkte,
- QR-Code und Druckfelder,
- Bürst-, Druck-, CNC- und Ausschussstatus.

Globale QR-/Messpuffer sind nur Arbeitsbereiche. Vor dem nächsten Bauteil müssen relevante Daten in `bt1_*`/`bt2_*` kopiert und vor ihrer Verwendung wiederhergestellt werden.

### 13.3 Plausibilitätsprüfungen

Vor jeder physischen Aktion Soll und Ist vergleichen:

- Ist der erwartete Greifer frei oder belegt?
- Gehört das Bauteil zum erwarteten Slot?
- Stimmen Ort, Aufspannung und Wendezustand?
- Ist die CNC laut Tracking leer/belegt?
- Sind QR-, Maß- und Druckdaten für genau dieses Bauteil gültig?

Ein erkannter Widerspruch darf nicht durch „Status passend setzen“ geheilt werden. Realzustand prüfen, Ursache dokumentieren und einen expliziten Recovery-Ablauf verwenden.

### 13.4 Neustartbesonderheit

`Main()` setzt bei jedem neuen Aufruf transienten Trackingzustand zurück; fortlaufende IDs bleiben erhalten. Im Zustand 87 bleibt der Zustand bis zum Programmende zur Diagnose bestehen. Vor einem erneuten MAIN-Start deshalb Diagnosewerte und realen Anlagenzustand sichern. Ein Neustart ist keine automatische Fehlerheilung.

## 14. Paletten, Kamera, Eckenmessung und Aufnahme

### 14.1 Ablauf

1. Sichere Palettenanfahrt.
2. Gesamtbild aufnehmen und Bauteilmitte ermitteln.
3. Zur bestätigten Zwischenposition fahren.
4. Dicke per IL messen.
5. Optional QR lesen.
6. Vier Ecken über Soft Events messen.
7. Maße, Mitte und Winkel plausibilisieren.
8. Mit dem Palettengreifer aufnehmen.
9. Reale Aufnahmepose in `PALFRAME_Aufnpos` speichern.
10. Bei der Ablage dieselbe lokale Position und denselben Greifer verwenden.

### 14.2 Palettenbereich

Der produktive Bereich ist aktuell Palette 2 bis 8. Ablage erfolgt auf die vorherige Palette, also 2→1 bis 8→7. `main_teile_pal=50` ist ein aktueller Bedienwert und darf nicht als mechanisch universelle Palettenkapazität missverstanden werden.

### 14.3 Zwischenpositionen

`pal_zwischen_pos[1..8]` sind zentrale, real getestete Posen. Sie tragen nicht nur X/Y/Z, sondern A/B/C/S/T. Für Palette 3, 4 und 7 musste beim Rückweg die vollständige Anfahrtspose verwendet werden, weil eine dynamisch gemischte Pose unnötige Handdrehungen erzeugte.

### 14.4 Eckenmessung

Aktuelle Skalierung:

```text
m_skal_laenge = 1.0006731
m_skal_breite = 1.0099493
zulässiger Einstellbereich = 0.8 ... 1.2
```

Nachkalibrierung:

```text
neuer Faktor = alter Faktor * Sollmaß / aktuell ausgegebenes Messmaß
```

Länge und Breite logisch benennen, bevor an der CX-Schnittstelle X/Y zugeordnet werden. Der frühere Palette-3-Sondertausch behandelte nur ein Symptom; die richtige Korrektur erfolgte in der Kantenpaarzuordnung bei gedrehten Paletten.

### 14.5 Winkel und Achse

Die Annahme, die Palettenhand über C zu drehen, war falsch. Für die bestätigten Zwischenposen wird A verwendet. Änderungen immer nur an der nachgewiesenen Ursache durchführen; nicht gleichzeitig X/Y/Z, A/B/C und S/T verändern.

### 14.6 Aufnahme-/Ablagekorrekturen

Aktuelle Greifer-2-Feinwerte:

```text
m_g2_aufn_laengs = -2.0 mm
m_g2_aufn_quer   = +2.879 mm
m_g2_aufn_winkel = -0.863°
```

Diese Werte entstanden aus mehreren realen Vierpunktmessungen. Gute Methode:

1. Messverfahren und Messpunkte festlegen.
2. Mehrere Läufe durchführen.
3. Vorzeichenwirkung durch bewusst kleine Gegenprobe verifizieren.
4. Nullpunkt aus mehreren Messungen bestimmen.
5. Erst danach als gemeinsamen Greiferwert speichern.

Nicht jeden Sägefehler oder jedes einzelne Bauteil durch einen neuen Greifer-Nullpunkt kompensieren.

### 14.7 Dünnblech-Lösehilfe

Beim Ablegen dünner Teile kann Restmagnetismus das Bauteil festhalten. Aktuell wird bis `m_pal_abl_kipp_dicke=50.0 mm` eine 5°-Kippbewegung mit 10 mm Hub verwendet. Diese Bewegung ist eine reale Prozessfunktion und muss mit Dicke, Bauteilgeometrie, Greifer, Umgebung und Ablageposition getestet werden.

## 15. Keyence-IL-Dickenmessung

### 15.1 Kommunikation

Der Kanal `KeyenceIL` nutzt:

```text
IP 192.168.10.30
Port 64000
RAW Buffer 128
EOS CRLF (13,10)
```

Die Messantwort wird bereinigt und mit `SREAD` in Zahlen zerlegt. Einheiten unterscheiden sich je Kanal und werden im Code umgerechnet; diese Faktoren nicht vereinheitlichen, ohne das Keyence-Protokoll und reale Werte zu prüfen.

### 15.2 Referenzierung

Beim MAIN-Start wird `Keyence_IL_DICKE_REF()` ausgeführt. Der bestätigte Weg lautet:

```text
XHOME -> XHOME2 -> Vorpunkt -> XIL_REF_Pos -> Vorpunkt -> XHOME2 -> XHOME
```

Die Greiferreferenz bleibt separat. Ein früherer Zugriff auf `TOOL_DATA[0]` war ungültig; Flanschbetrieb wird mit `$NULLFRAME` hergestellt.

### 15.3 Dreipunktmessung in der CNC

Beim CNC-Entladen wird in der Mitte und bei ±25 mm lokaler CNC-X-Richtung gemessen. Das am besten übereinstimmende gültige Paar gewinnt. Paartoleranz aktuell: 2 mm.

Die IL-Messpunkte besitzen zusätzlich +20 mm lokales CNC-Y. Dieser Offset darf nicht in die spätere Greiferposition einfließen. Genau diese Kopplung verursachte zuvor einen um 20 mm falschen Greifpunkt.

### 15.4 Ersatzwertstrategie

Wenn weniger als zwei Werte gültig sind, kein Paar innerhalb der Toleranz liegt oder der Mittelwert unplausibel ist, verwendet der aktuelle Code die letzte bauteilbezogene Vordicke. Ein plausibler Messwert, der größer als die Vordicke ist, wird ebenfalls begrenzt, weil das Bauteil durch die Bearbeitung nicht dicker werden darf.

Diagnose:

- `cnc_il_ersatz=TRUE`: Vordicke vollständig als Ersatz verwendet.
- `cnc_il_ersatzgrund=1`: zu wenige gültige Werte.
- `cnc_il_ersatzgrund=2`: kein passendes Paar.
- `cnc_il_ersatzgrund=3`: Mittelwert ungültig.
- `cnc_il_begrenzt=TRUE`: Messwert auf Vordicke begrenzt.

Diese Strategie erhöht Verfügbarkeit, ist aber eine sicherheitsrelevante Prozessentscheidung. Sie darf nur freigegeben werden, wenn die Vordicke nachweislich zum verfolgten Bauteil gehört und eine konservativ sichere Greifhöhe ergibt.

## 16. QR-Code, Strings und Datenkonsistenz

### 16.1 QR-Vertrag

Der QR-Inhalt besitzt 19 semikolongetrennte Felder für Werkstoff, Breiten-, Dicken- und Längenwerte/Aktionen sowie Kunde, Bestellung, Position, Bezeichnung, Beschreibung und Toleranztext.

Vor Verwendung prüfen:

- Kamerastatus gültig,
- exakt erwartete Feldanzahl,
- numerische Konvertierung erfolgreich,
- Daten zum aktuellen Bauteilslot kopiert,
- Druckfelder direkt vor dem Druck aus demselben Slot wiederhergestellt.

### 16.2 CHAR-Arrays

KRL-Strings sind CHAR-Arrays. Wichtige Regeln aus realen Fehlern:

- Arrays vor Verwendung mit `STRCLEAR` löschen.
- Nullterminierung sicherstellen.
- Zielgrenze explizit kennen.
- Keine offene Arraylänge mit auf dem Ziel-KSS unzuverlässigem `STRDECLLEN` ermitteln.
- Für große 2048-Zeichen-Telegramme nicht blind `STRLEN` verwenden; feste Grenzen und begrenzte Kopierfunktionen nutzen.
- `SWRITE` für Zahlenformatierung verwenden, aber CHAR-Arrays nicht per nicht unterstütztem `%s` zusammenbauen.
- Offene Arrayparameter (`CHAR src[]`) mit einer expliziten Maximalgröße ergänzen, wenn KSS die deklarierte Länge nicht zuverlässig liefert.

### 16.3 Bewährtes Kopierprinzip

```krl
FOR i = 1 TO max_len
   ziel[i] = quelle[i]
   IF quelle[i] == 0 THEN
      EXIT
   ENDIF
ENDFOR
ziel[max_len] = 0
```

Im konkreten Code die reservierte Stelle für die Terminierung berücksichtigen. Quelle und Ziel dürfen nicht über ihre tatsächliche Deklaration hinaus gelesen bzw. geschrieben werden.

### 16.4 Negative Erfahrung `strSrc Wert ungültig`

Generische String-Kopierhelfer mit offenen Arrays und dynamischer Längenermittlung führten auf KSS zu ungültigen Formalparameter-/Arraywerten. Stabil wurde die Logik durch direkte, bauteilslotbezogene Kopien mit festen, bekannten Arraygrenzen. Für KRL ist explizite, langweilige Kopierlogik oft robuster als eine elegante, aber vom Interpreter schlecht unterstützte Abstraktion.

## 17. EthernetKRL und externe Geräte

### 17.1 Kanäle

| Kanal | Ziel | Port | Buffer/EOS |
|---|---:|---:|---|
| `KeyenceVision` | 192.168.10.20 | 8500 | 2048, CR |
| `KeyenceIL` | 192.168.10.30 | 64000 | 128, CRLF |
| `QR_PC` | 192.168.10.6 | 9001 | 512, LF |
| `Drucker` | 192.168.10.77 | 9100 | 512, CR |

Diese Adressen sind anlagenspezifisch und gehören in eine Netzwerk-/Firewall-Dokumentation.

### 17.2 Bewährter Kanalaufbau

```krl
RET = EKI_Init("Channel")
RET = EKI_Open("Channel")
EKI_CHECK(RET,#QUIT)
; senden/empfangen
RET = EKI_Close("Channel")
RET = EKI_Clear("Channel")
```

Im Repo funktioniert `EKI_Send` mit CHAR-Arrays zuverlässig über einen `GLOBAL DEF`-Wrapper mit `:IN`-Parameter. Leere Strings nicht senden.

### 17.3 XML-Besonderheit

Die erprobten Kanäle besitzen trotz teilweise überwiegendem Sendebetrieb eine vollständige `<RECEIVE><RAW>...`-Sektion und `<SEND/>`. Eine leere RECEIVE-Sektion führte zu `EKI00025 / Interner Softwarefehler`.

Buffer, KRL-Zielarray und Parsergrenzen gemeinsam ändern. Nur die XML-Size zu erhöhen behebt keinen Parser, der weiterhin mit 128 Zeichen arbeitet.

### 17.4 Keyence-VS-Protokoll

Wichtige Befehle:

- `RBCPW,tool,X,Y,Z,C,B,A`: Roboterpose an Kamera; Reihenfolge C, B, A beachten.
- `RPU,9999`: Soft Event vorbereiten.
- `SEI,n`: Soft-Event-Programm starten.
- `TRG`: Hauptprogramm triggern.

`SEI` löst das zugeordnete Bild selbst aus. Kein zusätzliches `TRG` nach `SEI` senden. Echo und Ergebnis sind getrennte Nachrichten und müssen in der richtigen Reihenfolge gelesen werden.

Soft Events aktuell:

| Event | Zweck |
|---:|---|
| 1–4 | vier Ecken |
| 5 | QR-Code in der Mitte |

### 17.5 Timeouts

Ein endloses `WAIT FOR $FLAG[1]` hängt bei Geräteausfall. Wo die Prozesssicherheit es zulässt, Polling mit Zeitbudget, Pufferprüfung, klarer Fehlermeldung und sicherem Rückzug verwenden. Timeout nicht als Erfolg behandeln.

## 18. Greifer, Magnet, Türen und reale Ausgänge

### 18.1 Signalübersicht

Greifer 1:

- OUT1 Freigabe, OUT2 Magnetisieren, OUT3 Demagnetisieren, OUT4/5 Kreise.
- IN1 Magnet, IN2 Demag, IN3 Zyklusinfo.
- ANOUT1 Kraft.

Greifer 2:

- OUT6 Freigabe, OUT7 Magnetisieren, OUT8 Demagnetisieren, OUT9/10 Kreise.
- IN4 Magnet, IN5 Demag, IN6 Zyklusinfo.
- ANOUT2 Kraft.

CNC-Magnet:

- OUT11 Freigabe, OUT12 Magnetisieren, OUT13 Demagnetisieren, OUT14 Kreis, OUT15 Quittierung.
- IN7 Magnet, IN8 Demag, IN9 Zyklusinfo.
- ANOUT3 Kraft.

Weitere Ausgänge:

- OUT16/17 CNC-Tür auf/zu.
- OUT18 Magnet-Abblasen, derzeit nur als reserviert beschrieben.
- OUT19 Kameralicht.
- OUT20 Bürste.
- OUT21 Drucker.
- OUT22 CNC-Türfreigabeanforderung.
- OUT23 CNC-Startimpuls.

### 18.2 Aktoren nicht nur zeitgesteuert behandeln

Wartezeiten wie zwei Sekunden Magnetaufbau oder zehn Sekunden Demagnetisieren sind Prozesszeiten, keine Zustandsnachweise. Wo Rückmeldungen existieren, sie plausibilisieren. Sensorprüfung darf nicht dauerhaft ausgeschaltet bleiben.

### 18.3 Greiferzustand

Vor jeder Aufnahme/Ablage:

- `aktiver_greifer` setzen,
- Tool passend setzen,
- Trackingbelegung und realen Zustand vergleichen,
- nur den ausgewählten Greifer schalten,
- nach Aktion Rückmeldung und Tracking gemeinsam aktualisieren.

Ein Teil, das mit dem Palettengreifer aufgenommen wurde, muss auch mit diesem auf eine Palette zurückgelegt werden. Die Übergabestation ist der einzige bewusst modellierte Greiferwechsel.

## 19. CNC-/Roboter-Handshake

### 19.1 Aktuelle KRL-I/O-Zuordnung

| Richtung | Signal | I/O |
|---|---|---:|
| CNC → Roboter | bereit beladen | IN10 |
| CNC → Roboter | fertig entladen | IN11 |
| CNC → Roboter | Fehler entladen | IN12 |
| CNC → Roboter | Tür rechts auf/zu | IN13/14 |
| CNC → Roboter | Tür links auf/zu | IN15/16 |
| CNC → Roboter | logische Türfreigabe | IN17 |
| Roboter → CNC | Tür auf/zu | OUT16/17 |
| Roboter → CNC | Türfreigabe anfordern | OUT22 |
| Roboter → CNC | NC-Startimpuls | OUT23 |

### 19.2 Automatikablauf

1. Exakt an greiferspezifischer CNC-Warteposition anhalten.
2. Altes gespeichertes CNC-Signal muss zuerst LOW werden.
3. Genau einen zulässigen Maschinenzustand erkennen.
4. Vor Türzugriff Zustand nochmals kausal prüfen.
5. OUT22 setzen und auf IN17=TRUE warten.
6. Türen öffnen und beide Offen-Endlagen prüfen.
7. Be-/Entladen ausführen.
8. Wieder exakt an sicherer Warteposition anhalten.
9. Türen schließen und beide Geschlossen-Endlagen stabil prüfen.
10. Freigabe vor Rücknahme nochmals bestätigt HIGH sehen.
11. OUT22 zurücknehmen und auf IN17=FALSE warten.
12. Nach stabiler Verriegelung OUT23 als 500-ms-Impuls ausgeben.
13. Erkannten CNC-Zustand speichern; erst beim nächsten sicheren Wartepunkt LOW quittieren.

Das verzögerte LOW-Quittieren erlaubt Parallelaufgaben, verhindert aber, dass ein lang anstehender Pegel einen zweiten Maschinenzugriff auslöst.

### 19.3 Manueller Inbetriebnahmeablauf

Bei `m_mit_tuer_frgb=FALSE` wird nur das zur Station passende normale Bereitsignal ausgewertet. OUT22, IN17, OUT23, das jeweils andere Signal und Fehlerentladen sind weitgehend aus dem Ablauf genommen. Physische Tür-Endlagen bleiben aktiv.

Das ist nur ein vereinfachter Testbetrieb. Insbesondere wird M87/Fehlerentladen manuell ignoriert. Vor Produktionsbetrieb muss Automatik aktiv, SPS/NC-Vertrag geprüft und die komplette Kette real getestet sein.

### 19.4 Fehlerentladen

Bei automatischem Fehlerentladen wird nicht vorzeitig mit dem Bauteil in der Maschine angehalten. Das Teil wird entnommen, die CNC als leer gebucht, das Teil als Ausschuss am verwendeten Greifer markiert und MAIN wechselt in Zustand 87.

### 19.5 Offener M-Code-Konflikt

Die KRL-Dokumentation bezeichnet IN10/11/12 historisch als M85/M86/M87. Der geplante SPS-Entwurf verwendet M90/M91/M92 zum Setzen und M93/M94/M95 zum Rücksetzen. Dieser Konflikt muss am realen NC-/SPS-Stand gelöst werden. Keine der Nummern allein aufgrund des Dateinamens als produktiv ansehen.

### 19.6 SPS-Entwurf

`SPS_DMF220/` plant unter anderem DB301, FC241, Änderungen in OB100/FB44/FC40 sowie E40.4..E40.6, A48.2..A48.5 und T128. Der Stand ist ausdrücklich noch nicht kompiliert/eingespielt/getestet. Vor Umsetzung:

- komplettes STEP-7-Projekt und echtes Online-Archiv sichern,
- elektrische Freiheit der Klemmen prüfen,
- Querverweise und indirekte Zugriffe prüfen,
- komplettes NC-/OEM-Zyklusarchiv auf M-Code-Kollisionen prüfen,
- Bausteine in dokumentierter Reihenfolge laden,
- jede Funktion einzeln bei gesicherter Maschine testen,
- keine Ausgänge erzwingen.

## 20. Fehlerbehandlung und Wiederanlauf

### 20.1 Fehlerklassen

| Klasse | Beispiel | Reaktion |
|---|---|---|
| Konfiguration | ungültige Palette/Greifer/Toolnummer | vor Bewegung `HALT` + `RETURN` |
| Kinematik | Punkt unerreichbar, A6-Flip, Arbeitsraum | Bewegung nicht wiederholen; Pose/S/T/Tool/Base analysieren |
| Sensor | ungültige Dicke, QR, Ecken | je nach freigegebener Strategie stoppen, wiederholen oder ausschleusen |
| Kommunikation | EKI-Fehler/Timeout | Kanal schließen/clearen, sicheren Zustand herstellen, Diagnose erhalten |
| Handshake | widersprüchliche CNC-Signale | vor Türzugriff stoppen |
| Tracking | realer Ort ≠ gespeicherter Ort | keine automatische Fortsetzung |

### 20.2 HALT richtig verwenden

`HALT` ist ein Bedienerstopp, kein vollständiges Fehlerkonzept. Nach `HALT` kann Start das Programm fortsetzen. Daher:

```krl
$LOOP_MSG[] = "FEHLER: Ursache prüfen"
HALT
RETURN
```

Wenn Fortsetzen nach manueller Korrektur beabsichtigt ist, muss genau dokumentiert sein, welche Bedingungen vor dem erneuten Start erfüllt sein müssen.

### 20.3 Fail-safe und fail-operational bewusst unterscheiden

- Bei widersprüchlichen Handshakezuständen: fail-closed, kein Türzugriff.
- Bei unplausibler CNC-IL-Messung: aktuell kontrollierter Ersatz durch bauteilbezogene Vordicke.
- Bei QR-/Eckenproblemen: teilweise Ausschleusen auf Vorpalette statt Weiterbearbeitung.
- Bei M87: reales Teil entnehmen, danach sicheren Fehlerzustand einnehmen.

Jede Ausnahme braucht eine physikalische Begründung, nicht nur den Wunsch nach weniger Stillstand.

### 20.4 Wiederanlaufcheckliste

1. Roboter, Greifer, Stationen und CNC real ansehen.
2. Bauteil-IDs, Slot, Ort, Greifer, Aufspannung und CNC-Belegung notieren.
3. Aktive Ausgänge und Maschinenanforderungen prüfen.
4. Klären, ob ein Impuls oder eine Flanke bereits verarbeitet wurde.
5. Sicheren Rückzug festlegen; nicht blind MAIN neu starten.
6. Nur mit einem dokumentierten Recovery-Modus fortsetzen.
7. Ursache und Korrektur in Änderungslog/Testprotokoll aufnehmen.

## 21. Test- und Inbetriebnahmestrategie

### 21.1 Testpyramide

1. Textreview und Diff.
2. Statische Repo-Prüfungen.
3. KRL-Übersetzung in kompatiblem WorkVisual/OfficeLite.
4. Simulation, soweit Modell und KSS/RCS passen.
5. T1 ohne Bauteil/Aktor, einzelne sichere Position.
6. T1 ohne Bauteil, komplette Teilbahn.
7. T1 mit Testteil, einzelne Station.
8. T1 mit Testteil, kurze Kette.
9. T1 kompletter Einteillauf.
10. Mehrteillauf und Fehlerfälle.
11. Automatik mit reduziertem Tempo.
12. Zykluszeitoptimierung erst nach stabiler Sicherheits-/Funktionsabnahme.

### 21.2 `TEST_Master`-Modi

| Modus | Zweck |
|---:|---|
| 1 | Palette mit Kamera-Tool an-/abfahren |
| 2 | Palette mit Greifer-Tool an-/abfahren |
| 3 | Gesamtbild |
| 4 | Gesamtbild + IL |
| 5 | Gesamtbild + IL + QR |
| 6 | kompletter Messablauf |
| 7 | messen + aufnehmen |
| 8 | nur ablegen |
| 9 | messen + aufnehmen + ablegen |
| 10 | Dickenmessung |
| 11 | Bürsten |
| 12 | Wenden |
| 13 | Beschriften |
| 14 | CNC beladen |
| 15 | CNC entladen |
| 16 | CNC erste Aufspannung |
| 17 | komplette Stationskette |
| 18 | Drucker-PTP-Diagnose |
| 19 | Drucker-Abstandsdiagnose |
| 20 | kompletter MAIN-Ablauf |
| 21 | CNC-TCP-Prüfung ohne Magnetschaltung |
| 22 | schrittweiser Ablagebereichstest |
| 23 | schneller Paletten-Bewegungstest |
| 24 | nur Paletten-Zwischenpositionen |
| 25 | messen, aufnehmen, bürsten, QR-drucken, ablegen |

### 21.3 Testparameter müssen real stimmen

`tm_greifer`, `tm_modus`, `tm_teil_am_g`, `tm_test_dicke`, Palettenbereich und CNC-Testschalter vor jedem Start mit dem realen Zustand vergleichen. Ein falsches `tm_teil_am_g` ist kein harmloser Softwarefehler, sondern kann zu einer falschen Bewegung oder Aktorfolge führen.

### 21.4 Gute Testmethode für Posen

1. Nur eine Variable/Komponente ändern.
2. Bis zu einem sicheren Vorpunkt fahren.
3. Mit `HALT` stoppen und `$AXIS_ACT`, `$POS_ACT`, S/T, A6 und Abstand dokumentieren.
4. Nach Freigabe gezielt zur nächsten Stufe fahren.
5. Denselben Rückweg prüfen.
6. Ergebnis mit Datum, Greifer, Tool, Base, Palette und Testteil protokollieren.

### 21.5 Testprogramme als echte Nutzer der Produktion

Seit dem modularen Neuaufbau gilt: Tests enthalten keine kopierte Bewegungsberechnung. Sie rufen die produktiven Module auf. Dadurch testet eine bestandene Testfahrt tatsächlich den später verwendeten Code.

## 22. Änderungsworkflow und Qualitätssicherung

### 22.1 Vor der Änderung

- Ziel und Akzeptanzkriterien formulieren.
- Betroffene Module, Signale, Tools, Basen und Zustände bestimmen.
- Reale Ausgangslage mit Fotos/Messwerten/Trace dokumentieren.
- Aktuellen Git- und Maschinenstand sichern.
- Historie nach ähnlichen Fehlversuchen durchsuchen.

### 22.2 Während der Änderung

- Kleine, ursachenbezogene Diffs erstellen.
- Keine gleichzeitige Änderung von Geometrie, S/T, Geschwindigkeit und Prozesslogik.
- Magische Werte kommentieren und zentral konfigurieren.
- Neue Bezeichner ≤24 Zeichen.
- KRL unter `R1` ASCII/CRLF halten.
- Header und Änderungslog aktualisieren.
- Systemdateien wie `$config.dat` nicht automatisch großflächig formatieren.

### 22.3 Reviewfragen

- Ist Tool/Base an jeder Bewegung eindeutig?
- Wird eine Pose aus roher Referenz oder bereits korrigiertem Wert aufgebaut?
- Bleibt Orientierung bei LIN konstant?
- Sind S/T zur gewünschten Achskonfiguration passend?
- Muss der Punkt Genauhalt sein?
- Was passiert bei fehlender Rückmeldung?
- Kann ein langes HIGH doppelt verarbeitet werden?
- Ist der Zustand bauteilbezogen?
- Wird ein Sensor-/Kommunikationsfehler als Erfolg interpretiert?
- Gibt es einen sicheren Rückweg und Rollback?

### 22.4 Grenzen der vorhandenen Automatik

`scripts/agent_lint.py` ist ein Stilprüfer, kein KRL-Compiler. Er meldet lange Zeilen, Whitespace und große unkommentierte Zahlen, erkennt aber keine Kinematik-, Scope-, Typ-, S/T- oder Handshakefehler.

`scripts/agent_test.py` führt nur Root-`test_*.py` aus. Diese Tests prüfen vor allem Kamera-/Protokolllogik und ersetzen weder WorkVisual-Übersetzung noch reale Roboterabnahme.

Ein grüner GitHub-Workflow ist daher nur eine Vorbedingung.

## 23. Gute und negative Erfahrungen

### 23.1 Bewegungen und Kinematik

| Erfahrung | Ursache | Dauerhafte Regel |
|---|---|---|
| LIN mit 180° Orientierung schwenkte gefährlich | kartesische Orientierungsinterpolation | große Rotation am Freiraumpunkt per geprüftem PTP, LIN nur zur Zustellung |
| PTP „unerreichbar“ nach C-Änderung | alte S/T passten nicht zur neuen Orientierung | aktuelle oder real bestätigte Achskonfiguration verwenden |
| A6 drehte nach Toolwechsel um 180° | komplette Pose aus fremdem Tool-/Zeitpunkt übernommen | Pose nach Toolwechsel aus `$POS_ACT` aufbauen, nur nötige Komponenten ändern |
| Palette 3/4/7 wickelte Hand beim Rückweg auf | XYZ mit aktueller Aufnahmeorientierung gemischt | vollständige bestätigte Anfahrtspose verwenden |
| Druckerfahrt über gespiegeltes +Y erzeugte Arbeitsraumfehler | falsche Annahme über Stations-BASE | Richtung nicht spiegeln; erst Base und reale Achsstellung prüfen |
| Handdrehung zuerst über C versucht | falsche Achsannahme | für bestätigte Palettenzwischenpose A verwenden |
| `T 11` verursachte unnötige Druckerdrehung | unpassendes A6-Turn-Bit | bestätigte Variante `S 2 / T 35` verwenden |

### 23.2 Messung und Geometrie

| Erfahrung | Ursache | Dauerhafte Regel |
|---|---|---|
| Länge/Breite auf gedrehten Paletten vertauscht | Symptom erst an CX korrigiert, Ursache in Kantenpaaren | Geometriesemantik früh normalisieren; Schnittstellen danach simpel halten |
| IL-Greiferposition 20 mm versetzt | Mess-Y-Offset in Greifmitte weiterverwendet | Mess- und Greifkoordinaten getrennt berechnen |
| einzelner IL-Ausreißer bestimmte Greifhöhe | nur eine Messung/kein Paarvergleich | drei Punkte, bestes Paar, Plausibilität und bauteilbezogenen Ersatzwert verwenden |
| Greiferwinkel mehrfach nachgestellt | Vorzeichenwirkung und Einzelmessungen | kleine Gegenprobe, mehrere Vierpunktmessungen, gemeinsamen Nullpunkt mitteln |
| erstes Kamera-/Eckbild instabil | Beruhigungs-/Belichtungszustand | Erstbild verwerfen bzw. vollständige Messung wiederholen, Wartezeit zentral konfigurieren |

### 23.3 KRL und Daten

| Erfahrung | Ursache | Dauerhafte Regel |
|---|---|---|
| `TOOL_DATA[0]` ungültig | Inlineform interpretierte TOOL_NO 0 als Arrayindex | Flansch mit `$NULLFRAME`, keine Index-0-Annahme |
| Bezeichner mit 25 Zeichen übersetzte nicht | KSS-Namensgrenze | neue Namen ≤24 Zeichen prüfen |
| modulinterner Status in MAIN unsichtbar | falscher Scope | Parameter/Wrapper oder bewusst globales Datenmodul |
| `strSrc Wert ungültig` | offene Arrays und dynamische Längenermittlung | feste Grenzen und direkte Kopie |
| QR-Daten vom falschen Bauteil | globaler Puffer in Parallelpipeline überschrieben | Daten sofort in Bauteilslot sichern und gezielt wiederherstellen |
| doppelter CX-Sender erzeugte Mehrdeutigkeit | zwei Prozesspfade für dasselbe Ziel | genau einen fachlichen Sendebaustein besitzen |
| allgemeine KI-Doku enthielt falsche Absolutregeln | Dokumentation nicht gegen aktuellen Code geprüft | Quelle/Evidenz markieren und Widersprüche aktiv testen |

### 23.4 Ablauf und Handshake

| Erfahrung | Ursache | Dauerhafte Regel |
|---|---|---|
| langes CNC-HIGH hätte erneut auslösen können | Pegel statt kausaler Zustandsfolge | Zustand speichern und beim nächsten sicheren Punkt LOW quittieren |
| M87 hielt zu früh mit Teil in CNC | Softwarefehler vor physischer Recovery priorisiert | Teil sicher entnehmen, CNC leer tracken, dann Fehlerzustand |
| CX-Daten zu früh gesendet | Sendung nicht an reale Beladefreigabe gekoppelt | erst an sicherer Warteposition und nach Beladesignal senden |
| Tracking nach Tests widersprüchlich | Neustart-/Slotlogik nicht zentral | einen Resetpfad und explizite Slotzustände verwenden |
| leere Paletten lösten unnötiges Bürsten aus | Greiferreinigung nicht zustandsbehaftet | Reinigung pro realer Benutzung tracken |
| alte komplexe MAIN-Logik schwer beherrschbar | gekoppelte Altvariablen und doppelte Logik | modular neu aufbauen, Testprogramme nur orchestrieren lassen |

### 23.5 Gute Engineering-Praktiken aus dem Repo

- Reale Messwerte, Rechenweg und Vorzeichen im Änderungslog festhalten.
- Einen Fehler zunächst mit Diagnosevariablen und isoliertem Test lokalisieren.
- Nur die bewiesene Ursache ändern.
- Positions-, Prozess- und Laufzeitdaten getrennt verwalten.
- Sichere Zwischenpositionen als vollständige Posen behandeln.
- Aktuelle Prozessmodule in Tests wiederverwenden.
- Fehlerzustände kausal und bauteilbezogen tracken.
- Externe Kommunikation mit klarer Puffergröße, EOS und Nachrichtenfolge dokumentieren.
- Releaseartefakte unveränderlich und hashbar erzeugen.

## 24. Fehlersuche nach Symptomen

### 24.1 Roboter dreht A6 unerwartet

Prüfen:

1. Wurde Tool gewechselt?
2. Stammt Ziel-E6POS aus einem anderen Tool-/Base-Kontext?
3. Wurden A/B/C geändert, S/T aber beibehalten?
4. Welche A6-Stellung zeigen Start und Ziel?
5. Ist ein T-Bit für A6 falsch?
6. Kann die Pose aus `$POS_ACT` mit nur X/Y/Z aufgebaut werden?

### 24.2 Punkt unerreichbar

- aktives Tool/Base,
- S/T und externe Achsen,
- Achsgrenzen,
- Singularität,
- falsches Vorzeichen oder Grad/mm-Verwechslung,
- geänderte Orientierung mit alter Konfiguration,
- falsche vollständige Pose aus einer anderen Palette prüfen.

Nicht einfach S/T entfernen oder zufällig ändern.

### 24.3 Arbeitsraumfehler

- Stations-BASE und Vorzeichen prüfen.
- Nicht automatisch X/Y spiegeln.
- Erst sicheren PTP-Vorpunkt isoliert testen.
- `$AXIS_ACT` und reale Zellengeometrie dokumentieren.
- Prüfen, ob Tool-/Lastdaten zur physischen Montage passen.

### 24.4 EKI „Interner Softwarefehler“

- vollständige RECEIVE/RAW-Sektion vorhanden?
- Kanalname exakt gleich?
- Sendung über `GLOBAL DEF ... (CHAR[]:IN)`?
- String nicht leer und nullterminiert?
- XML-Size, Zielarray und Parsergrenze passend?
- korrektes EOS?
- Kanal nach Fehler geschlossen und gecleart?

### 24.5 Kamera liefert falsche/relative Koordinaten

- `$TOOL=TOOL_DATA[1]` vor `$POS_ACT` gesetzt?
- `RBCPW` vor Event gesendet?
- Reihenfolge X,Y,Z,C,B,A korrekt?
- richtiger Tool-Slot als Integer?
- Echo und Ergebnis getrennt gelesen?
- `SEI` nicht versehentlich durch `TRG` überschrieben?

### 24.6 QR falsch oder vom falschen Teil

- Status + Nutztelegramm beide empfangen?
- 19 Felder erkannt?
- Puffer vor Empfang gelöscht?
- Daten direkt nach Lesen in richtigen Slot kopiert?
- vor Druck richtigen Slot wiederhergestellt?
- Arraygrenzen/Nullterminierung korrekt?

### 24.7 CNC wartet endlos

- Automatik oder manueller Modus?
- altes `cnc_status_aktiv` wartet noch auf LOW?
- IN10/11/12 widersprüchlich?
- OUT22/IN17-Handschlag real verdrahtet und SPS-Logik geladen?
- Türen-Endlagen plausibel?
- M-Code-Vertrag M85..87 vs. M90..95 geklärt?
- Startimpuls bereits ausgegeben und von SPS flankenorientiert verarbeitet?

### 24.8 Teil sitzt nach CNC falsch

- `m_cnc_versatz_y=-5.0 mm` und Winkel `-0.0494°` prüfen.
- Gewendet-Flag und Vorzeichenspiegelung prüfen.
- Nicht einen einzelnen Messlauf direkt als neuen Nullpunkt setzen.
- Winkel über ausreichend lange Messstrecke bestimmen: `ATAN(Seitendifferenz / Messlänge)`.

## 25. Release des CNC-PC-Generators

Dieser Abschnitt ist getrennt von KRC4/KRL. Er beschreibt die an den Benutzer übergebene Datei `new_cnc_generator/New-VersionRelease.ps1` und die nachgelagerte Windows-Anwendungsauslieferung.

### 25.1 Ziel der Skriptkette

```text
Build-App-Update.ps1
  -> New-VersionRelease.ps1
     -> Build-Installer.ps1
        -> Build-Release.ps1
           -> dotnet restore/test/publish/audit
        -> NSIS erzeugt genau eine Setup-EXE
```

Zentrale Version: `new_cnc_generator/Directory.Build.props`:

```xml
<VersionPrefix>0.3.0</VersionPrefix>
```

### 25.2 Voraussetzungen

- passendes .NET SDK gemäß `global.json`,
- NSIS 3 / `makensis.exe`,
- gültiges `licensing/public-key.json`,
- sauberer Git-Arbeitsstand für Produktionsinstaller,
- grüner Release-Teststand,
- aktualisierter Changelog und Freigabedokumentation.

Der öffentliche Schlüssel fehlt im aktuellen lokalen Checkout. Ohne ihn bricht `New-VersionRelease.ps1` absichtlich ab, bevor die Version geändert wird.

### 25.3 Positive Eigenschaften von `New-VersionRelease.ps1`

- akzeptiert nur `x.y.z`,
- prüft benötigte Dateien und öffentlichen Lizenzschlüssel vor dem Versionswechsel,
- verlangt exakt einen `VersionPrefix`-Eintrag,
- ersetzt die Version über temporäre Datei und atomaren Move,
- überschreibt vorhandene Releaseordner nicht,
- validiert bei Wiederholung, dass genau die erwartete Setup-EXE vorhanden ist,
- prüft das erwartete Endartefakt und gibt SHA-256 aus,
- schließt privaten Schlüssel und separaten Lizenzgenerator aus dem Kundenrelease aus.

### 25.4 Bekannte offene Schwachstelle im Ein-Schritt-Pfad

Der aktuelle Code enthält einen logischen Konflikt:

1. `New-VersionRelease.ps1 -Version 0.3.1` ändert `Directory.Build.props`.
2. Dadurch wird der Git-Arbeitsstand absichtlich dirty.
3. Anschließend ruft das Skript `Build-Installer.ps1` auf.
4. `Build-Installer.ps1` lehnt einen dirty Arbeitsstand ohne `-AllowDirtySource` ab.

Damit kann ein Produktionsaufruf mit neuer Version und ohne Dirty-Ausnahme nach dem Versionswechsel scheitern. Außerdem wird bei einem späteren Buildfehler die geänderte Version nicht automatisch zurückgerollt.

Bis dieser Widerspruch im Code behoben und getestet ist, für ein freigegebenes Release den sicheren zweistufigen Weg verwenden:

1. `VersionPrefix` bewusst ändern, Dokumentation aktualisieren, Tests ausführen und den Versionswechsel committen.
2. Aus dem danach sauberen Commit `Build-App-Update.ps1` **ohne** `-Version` ausführen.

`-AllowDirtySource` nur für klar markierte interne Diagnoseartefakte verwenden, nicht als stillen Workaround für ein Produktionsrelease.

### 25.5 Build-Invarianten

- Ein Versionsordner enthält genau eine Setup-EXE.
- Vorhandene Versionsordner werden nicht überschrieben.
- Jede Änderung erhält eine neue Version und neue Prüfsumme.
- `Build-Release.ps1` führt Tests, Paketinventar und Vulnerability-Scan aus.
- Desktop und Dienst werden self-contained veröffentlicht; Runtime-Updates brauchen daher ein neues Release.
- Die Setup-EXE installiert nur die Desktopanwendung; portable Pakete können zusätzliche Werkzeuge/Dienst enthalten.
- Private Lizenzschlüssel bleiben außerhalb von Repo und Kundenpaket.
- Feste NSIS-Produkt-/Deinstallations-ID nicht ändern, sonst bricht der Upgradepfad.

### 25.6 Releaseprüfung

- Version in Datei, Produktmetadaten, Ordner und Name identisch?
- erwarteter Commit und Dirty-Status in `RELEASE_INFO.json`?
- keine bekannten NuGet-Schwachstellen?
- Hash geprüft und separat übermittelt?
- Installation und Update auf sauberem Testsystem geprüft?
- ProgramData/Nutzdaten bei Update erhalten?
- Engineering-FullProgram weiterhin Dry Run bzw. produktiv gesperrt?
- Lizenzaktivierung mit öffentlichem Schlüssel geprüft?
- Signatur/SmartScreen-Status dokumentiert?

## 26. Abnahme- und Produktionsfreigabe

### 26.1 KRC4/KRL-Gate

- [ ] KSS 8.5.9 und TechPackages bestätigt.
- [ ] Vollständiges KUKA-/WorkVisual-Archiv vorhanden.
- [ ] Mastering, Tool, Last, Base und Positionen geprüft.
- [ ] KRL ohne Fehler übersetzt.
- [ ] Alle I/O-Aliase gegen reale Verdrahtung geprüft.
- [ ] `sensoren_aktiv` in freigegebener Stellung.
- [ ] CNC-Automatikhandshake und M-Code-Vertrag geklärt.
- [ ] Paletten 2..8 hin und zurück mit beiden relevanten Tools getestet.
- [ ] Aufnahme/Ablage und Übergabe mit realen Testteilen geprüft.
- [ ] Kamera/IL/QR mit Grenz- und Fehlerfällen getestet.
- [ ] Alle TEST_Master-Einzelstufen bestanden.
- [ ] Einteil-, Zweiteil-, ungerader Restteil- und Mehrteillauf bestanden.
- [ ] M87, Sensorfehler, Kommunikationsausfall und Wiederanlauf getestet.
- [ ] Keine offenen Punkte als „nur Dokumentation“ versteckt.

### 26.2 SPS/CNC-Gate

- [ ] Reales STEP-7-Onlinearchiv und NC-/OEM-Zyklusarchiv vorhanden.
- [ ] M85..87 versus M90..95 entschieden und dokumentiert.
- [ ] E40.4..6 / A48.2..5 elektrisch und logisch frei/bestätigt.
- [ ] DB301/FC241/OB100/FB44/FC40 kompiliert und offline/online verglichen.
- [ ] Türfreigabe ist logisch und physisch kausal geprüft.
- [ ] NC-Start nur bei allen Verriegelungen möglich.
- [ ] Gehaltenes HIGH erzeugt keinen Mehrfachstart.
- [ ] SPS-Rollback real vorbereitet.

### 26.3 PC-Generator-Gate

- [ ] Golden Files fachlich freigegeben.
- [ ] Legacy-Datensetzer und Engineering-Vollprogramm klar getrennt.
- [ ] Produktionspfad bleibt ohne vollständige Maschinenartefakte fail-closed.
- [ ] Installer aus sauberem Commit reproduzierbar gebaut.
- [ ] Lizenz-, Update-, Backup- und Deinstallationspfad getestet.

## 27. Vorlage für neue KRL-Module

### 27.1 SRC

```krl
&ACCESS RVO
&REL 1
&PARAM DISKPATH = KRC:\R1\Program\Ordner
DEF Neues_Modul()

   ; Lokale Deklarationen müssen vor ausführbaren Anweisungen stehen.
   DECL E6POS p_sicher
   DECL BOOL freigabe_ok

   ;FOLD INI;%{PE}
      ;FOLD BASISTECH INI
         GLOBAL INTERRUPT DECL 3 WHEN $STOPMESS==TRUE DO IR_STOPM()
         INTERRUPT ON 3
         BAS(#INITMOV,0)
      ;ENDFOLD
   ;ENDFOLD

   $BASE = $NULLFRAME
   $TOOL = TOOL_DATA[2]

   freigabe_ok = FALSE
   ; Vorbedingungen prüfen und verständlich melden.
   IF aktiver_greifer <> 1 THEN
      $LOOP_MSG[] = "Neues_Modul: falscher Greifer"
      HALT
      RETURN
   ENDIF

   p_sicher = $POS_ACT
   ; Nur bewusste Komponenten ändern.

   BAS(#VEL_PTP, v_ptp_langsam)
   PTP p_sicher

   freigabe_ok = TRUE
END
```

### 27.2 DAT

```krl
&ACCESS RVO
&REL 1
&PARAM DISKPATH = KRC:\R1\Program\Ordner
DEFDAT Neues_Modul

   EXT BAS(BAS_COMMAND :IN, REAL :IN)
   ; Nur tatsächlich benötigte modulweite Daten deklarieren.

ENDDAT
```

### 27.3 Pflichtdokumentation

- Zweck und physische Vorbedingungen.
- Eingaben, Ausgaben und veränderte globale Zustände.
- aktives Tool/Base.
- Start- und Endpose.
- Aktoren und Rückmeldungen.
- Fehler-/Recoveryverhalten.
- getestete Greifer, Paletten, Bauteile und Betriebsarten.
- Datum und Evidenzstatus: offline, simuliert, T1 oder Automatik real bestätigt.

## 28. Umwandlung in einen Codex-Skill

Diese Datei ist absichtlich eine ausführliche Referenz und sollte nicht unverändert als riesiges `SKILL.md` verwendet werden. Für Progressive Disclosure empfiehlt sich:

```text
kuka-krc4-programmieren/
├── SKILL.md
├── agents/
│   └── openai.yaml
└── references/
    └── kuka-krc4-roboman-wissensbasis.md   <- diese Datei
```

### 28.1 Empfohlene Metadaten

```yaml
---
name: kuka-krc4-programmieren
description: KUKA-KRC4- und KRL-Programmierung für KSS 8.x mit sicherer Bewegungsplanung, Tool/Base/S-T-Konfiguration, WorkVisual-Deployment, EthernetKRL, Vision-/IL-Sensorik, Greifer-, Paletten- und CNC-Handshakes sowie systematischer Inbetriebnahme und Fehlersuche. Verwenden, wenn Codex KRL-SRC/DAT-Dateien für KR C4 erstellen, prüfen, ändern oder erklären oder am RoboMan-KRL-Projekt arbeiten soll.
---
```

### 28.2 Kernanweisungen für ein späteres SKILL.md

Das schlanke SKILL.md sollte den Agenten verpflichten:

1. Diese Referenz vollständig oder gezielt anhand des Inhaltsverzeichnisses zu lesen.
2. Zuerst Ziel-KSS, Roboter, Tool, Base, Betriebsart und realen Teststatus festzustellen.
3. `R1/` und aktuellen Maschinenstand über `old/` und archivierte Dokumente zu priorisieren.
4. Unsicherheiten als offen zu markieren und keine Positionen/I/O/M-Codes zu erfinden.
5. Bewegungsänderungen mit Bahn-, S/T-, Tool/Base-, Approximation- und Wiederanlaufprüfung zu reviewen.
6. Tests stufenweise von statisch über T1 bis Automatik zu planen.
7. Sicherheits- und Produktionsfreigaben niemals aus einem erfolgreichen Codecheck abzuleiten.

### 28.3 Validierung des späteren Skills

Den Skill mit realistischen Aufgaben testen, zum Beispiel:

- „Prüfe diese LIN-Bewegung mit 180° C-Änderung.“
- „Warum dreht A6 nach dem Wechsel vom IL- zum Kamera-Tool?“
- „Ergänze einen neuen Palettentest ohne duplizierte Prozesslogik.“
- „Analysiere einen EKI00025-Fehler.“
- „Prüfe den CNC-Türhandshake auf Mehrfachstart.“
- „Erstelle einen Produktionsrelease der PC-Anwendung und erkenne den Dirty-Worktree-Konflikt.“

Der Skill ist erst gut, wenn er widersprüchliche Alt-Dokumente erkennt, keine unbestätigten Werte erfindet und bei sicherheitsrelevanten Lücken klar stoppt.

## 29. Quellen und weiterführende Unterlagen

### 29.1 Primäre Repo-Quellen

- `R1/Program/Main.src` und `Main.dat`
- `R1/System/$config.dat`
- `R1/System/Betriebsarten.dat`
- `R1/System/Ecken_Einstellungen.dat`
- `R1/System/Global_Variables.dat`
- `R1/Program/AENDERUNGSLOG.md`
- `R1/Program/CNC_HANDSHAKE_DMF220.md`
- Modul-READMEs unter `R1/Program/`
- `R1/Program/testing/TEST_Master.md`
- `R1/EthernetKRL/*.xml`
- `SPS_DMF220/ANALYSE_SPS_DMF220.md`
- `SPS_DMF220/DMF_SPS_ROBOTER_SCHNITTSTELLE.md`
- `new_cnc_generator/New-VersionRelease.ps1`
- `new_cnc_generator/Build-Installer.ps1`
- `new_cnc_generator/Build-Release.ps1`
- `new_cnc_generator/docs/RELEASE_PROZESS.md`

### 29.2 Offizielle KUKA-Quellen

- [KUKA Xpert – Produktdokumentation, Betriebs-/Programmieranleitungen und Systemvariablen](https://www.kuka.com/en-us/products/robotics-systems/software/cloud-software/kuka-xpert)
- [KR C4 Controller – KUKA-Produktbroschüre mit Safety-Überblick](https://www.kuka.com/-/media/kuka-downloads/files/87f2706ce77c4318877932fb36f6002d/kuka_pb_controllers_en.pdf)
- [KUKA College – Roboterprogrammierung KSS 8.x](https://college.kuka.com/)
- [KUKA PSIRT – Absicherung des WorkVisual Service Host für KSS 8.3 bis 8.5](https://www.kuka.com/-/media/kuka-downloads/manual-upload/services/kuka_psirt_advisory_kss_wov_sh_2022-08-04.pdf)

Für die reale Arbeit immer die Handbücher auswählen, deren KSS-, Roboter-, Controller- und TechPackage-Version exakt zum Maschinenstand passen.
