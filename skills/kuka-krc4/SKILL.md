---
name: kuka-krc4
description: KUKA-KRC4- und KRL-Programmierung für KSS 8.x mit sicherer Bewegungsplanung, Tool/Base/S-T-Konfiguration, WorkVisual-Deploymentplanung, EthernetKRL, Vision- und IL-Sensorik, Greifer-, Paletten- und CNC-Handshakes sowie systematischer Inbetriebnahme und Fehlersuche. Verwenden, wenn Codex KRL-SRC/DAT-Dateien erstellen, prüfen, ändern oder erklären oder ein KRC4-Roboterprojekt analysieren soll.
---

# KUKA-KRC4-Roboterprogrammierung

## Zweck

KRL-Programme und zugehörige KRC4-Projektartefakte sicher, nachvollziehbar und versionsgerecht erstellen, prüfen oder überarbeiten. Bewegungen, Prozesslogik, Kommunikation und Wiederanlauf immer im realen Anlagenkontext bewerten.

## Einsatzbereich

- KUKA KR C4 mit KSS 8.x und WorkVisual.
- KRL-Dateien unter `R1`, insbesondere SRC, DAT und Systemdaten.
- PTP-, LIN- und CIRC-Bewegungen, Tool/Base, Lastdaten, S/T und Advance Run.
- Digitale und analoge I/O, Greifer, Magnet, Türen und Prozesshandshakes.
- EthernetKRL, Vision, Keyence-IL, QR- und Stringverarbeitung.
- Paletten-, CNC-, SPS- und bauteilbezogene Zustandsabläufe.
- Statische Prüfung, Fehlersuche, Testplanung, Inbetriebnahme- und Freigabegates.

## Nicht enthalten

- Autonome Roboterbewegung, Deployment, Programmstart oder Ausgangsmanipulation.
- Ersatz für KUKA-Handbücher, Risikobeurteilung, Safety-Konzept oder Maschinenabnahme.
- Ungeprüfte Übertragung anlagenspezifischer Positionen, I/O, M-Codes, Tool-/Base- oder Lastdaten.
- Änderungen an Safety-Konfiguration, SPS, CNC oder Feldbus ohne gesonderten, autorisierten Auftrag und passende Fachprüfung.
- Produktionsfreigabe allein aufgrund von Quelltextprüfung, Simulation oder erfolgreichen Softwaretests.

## Auslöser

- KRL-SRC/DAT erstellen, erklären, ändern oder reviewen.
- Unerwartete A6-Drehung, unerreichbare Pose, Arbeitsraum- oder Singularitätsfehler analysieren.
- Tool/Base, S/T, Orientierung, Approximation oder Bahnfolge prüfen.
- EKI-, Vision-, IL-, QR- oder Stringfehler untersuchen.
- Greifer-, Paletten-, SPS- oder CNC-Handshakes entwerfen oder absichern.
- Testprogramme, Wiederanlauf, Fehlerreaktion oder Inbetriebnahmeplan bewerten.

## Voraussetzungen

- Ziel-KSS, Robotertyp, Controller, TechPackages und WorkVisual-Stand kennen.
- Aktuellen Maschinenstand, KUKA-Archiv und relevantes Zielrepository verfügbar haben.
- Aktives Tool, Last, Base, Betriebsart, Startpose und realen Teststatus bestimmen.
- Für reale Tests qualifiziertes Personal, freie Sicht, geräumte Zelle, sichere Rückzugsstrategie und gültiges Schutzkonzept voraussetzen.

## Eingaben

- Konkreter Arbeitsauftrag und betroffene KRL-, DAT-, XML-, I/O- oder Dokumentationsdateien.
- Vorgänger- und Nachfolgerbewegungen sowie vollständige Posen einschließlich S/T und externer Achsen.
- Reale Tool-/Base-/Lastdaten, I/O-Vertrag, Betriebsart und Anlagenzustand.
- Fehlertexte, Meldungsnummern, `$POS_ACT`, `$AXIS_ACT` oder geeignete Diagnosewerte.
- Evidenzstatus: nur dokumentiert, offline geprüft, simuliert, in T1 oder real in Automatik bestätigt.

## Ausgaben

- Kleine, ursachenbezogene KRL- oder Konfigurationsänderungen.
- Review mit Befunden, Risiken, offenen Annahmen und betroffenen Schnittstellen.
- Statischer, Offline-, WorkVisual-, T1- und Automatik-Testplan.
- Rollback- und Wiederanlaufbeschreibung.
- Klar gekennzeichneter Evidenz- und Freigabestatus.

## Vorgehensweise

1. Die Referenz [KRC4-Wissensbasis](references/kuka-krc4-roboterprogrammierung-wissensbasis.md) passend zur Aufgabe lesen. Bei übergreifenden Änderungen die Referenz vollständig lesen.
2. Repository-Anweisungen, Git-Status, aktuelle Dateien und vorhandene Änderungen prüfen. Fremde Änderungen erhalten.
3. Zielsystem und Evidenz feststellen: KSS, Roboter, Tool, Base, Last, Betriebsart, Maschinenstand und reale Testbestätigung.
4. Quellen bei Widersprüchen so priorisieren: realer freigegebener Maschinenstand und KUKA-Archiv, aktuelles `R1`, Änderungslog und Modul-READMEs, aktuelle Tests, Root-Dokumente, Archive, historische Ordner.
5. Unsichere oder historische Werte als offen markieren. Keine Positionen, S/T-Werte, I/O, M-Codes, Geschwindigkeiten oder Zeitgrenzen erfinden.
6. Den kleinsten ursachenbezogenen Änderungsumfang bestimmen. Geometrie, S/T, Geschwindigkeit und Prozesslogik nicht gleichzeitig ohne zwingenden Grund ändern.
7. Bei Bewegungen die komplette Kette prüfen: aktives Tool/Base/Last, Start- und Zielachsen, S/T, externe Achsen, Bahnart, Orientierung, Singularität, Achsgrenzen, Approximation, Advance Run, Prozesspunkt und sicheren Rückweg.
8. Große Orientierungsänderungen nicht als LIN erzwingen. Eine bestätigte sichere Zwischenpose und geeignete PTP-Orientierung verwenden, anschließend linear zustellen.
9. Nach Toolwechseln oder `BAS(#INITMOV,0)` Tool und Base explizit wiederherstellen. Eine Zielpose bevorzugt aus der aktuellen, passenden Referenz aufbauen und nur beabsichtigte Komponenten ändern.
10. KRL-Struktur prüfen: lokale Deklarationen vor ausführbaren Anweisungen, Scope bewusst wählen, externe Signaturen exakt halten, neue Namen auf höchstens 24 Zeichen begrenzen und Zielkodierung/Zeilenenden erhalten.
11. An I/O- und Handshakepunkten Genauhalt verlangen. Keine Approximation an Punkten zulassen, die Türen, Greifer, Magnet, Startimpulse oder Zustandsübernahmen freigeben.
12. Handshakes als kausale Zustandsfolge mit Flanken-/Quittierungslogik, Timeout, Fehlerzustand und Wiederanlauf behandeln. Gehaltenes HIGH darf keinen Mehrfachstart auslösen.
13. Bauteildaten sofort dem richtigen Slot zuordnen. QR, Maße, Greifer, Ort und Aufspannung nicht nur in globalen Arbeitspuffern halten.
14. EKI- und Stringpfade auf Kanalnamen, XML-Größe, Arraygrenzen, Nullterminierung, EOS, Pufferlöschung, Empfangsreihenfolge, Timeout sowie Close/Clear nach Fehler prüfen.
15. Testprogramme nur orchestrieren lassen und produktive Module aufrufen. Keine konkurrierende Ersatz-Prozesslogik in Tests erzeugen.
16. Stufenweise prüfen: statisch und Diff, KRL-/WorkVisual-Übersetzung, isolierte Logiktests, Simulation/OfficeLite soweit geeignet, kontrollierter T1-Einzeltest, T1-Kettentest und erst nach menschlicher Freigabe Automatik.
17. Ergebnis mit geändertem Umfang, Evidenz, offenen Punkten, Rollback, Teststatus und ausdrücklich noch fehlender realer Abnahme dokumentieren.

## Entscheidungsregeln

- Eine Bewegung nie isoliert von Tool, Base, Last, S/T, Achsstellung sowie Vorgänger und Nachfolger bewerten.
- S/T niemals entfernen oder zufällig ändern, nur um eine Pose erreichbar zu machen.
- Vollständige bestätigte Anfahrtspose verwenden, wenn XYZ und Orientierung aus unterschiedlichen Kontexten stammen würden.
- Bei Prozess- und I/O-Punkten Genauhalt vor Taktzeitoptimierung priorisieren.
- Bei unbekannten realen Signalen, Positionen oder Maschinenzuständen fail-closed stoppen.
- Physische Recovery zuerst sicherstellen; Softwarefehler nicht vor sicherer Teileentnahme oder Maschinenräumung priorisieren.
- „Kompiliert“, „simuliert“ und „einmal funktioniert“ niemals mit Produktionsfreigabe gleichsetzen.
- Anlagenwerte aus der Referenz nur für das dort beschriebene Zielsystem verwenden und am aktuellen Maschinenstand verifizieren.

## Fehlerbehandlung

- Bei A6-Drehung Toolwechsel, Herkunft der Pose, Orientierung, S/T und Start-/Ziel-A6 vergleichen.
- Bei unerreichbarer Pose Tool/Base, S/T, Achsgrenzen, Singularität, Einheiten, Vorzeichen und externe Achsen prüfen; keine Zufallskorrektur anwenden.
- Bei Arbeitsraumfehlern Stations-Base, Richtung, Lastdaten, reale Achsstellung und sicheren PTP-Vorpunkt prüfen.
- Bei EKI-Fehlern Kanalname, RECEIVE/RAW, globale String-Signatur, Puffergröße, EOS, Close und Clear prüfen.
- Bei falschen Mess- oder QR-Daten Semantik früh normalisieren, Puffer leeren, Daten bauteilbezogen sichern und Mess-/Greifkoordinaten trennen.
- Bei endlosem CNC-Warten Betriebsart, Zustandsflags, I/O-Vertrag, M-Code-Konflikte und Flankenverarbeitung prüfen.
- Bei sicherheitsrelevanter Unsicherheit Änderung stoppen und qualifiziertes Anlagenpersonal einbeziehen.

## Qualitätskriterien

- Änderung ist klein, begründet und auf eine nachgewiesene Ursache zurückgeführt.
- Tool, Base, Last, S/T, Approximation und Wiederanlauf sind für jede geänderte Bewegung bewertet.
- Keine unbestätigten Positions-, Signal- oder Zeitwerte wurden erfunden.
- KRL-Scope, Datentypen, Arraygrenzen, externe Signaturen und Zielkodierung bleiben gültig.
- Handshakes besitzen eindeutige Zustände, Quittierung, Timeout und fehlersicheren Wiederanlauf.
- Tests verwenden produktive Module und decken Normal-, Grenz-, Fehler- und Neustartfälle ab.
- Dokumentation unterscheidet offline, simuliert, T1 und real bestätigte Ergebnisse.
- Produktionsfreigabe bleibt an vollständige Anlagen-, SPS/CNC- und PC-Gates gebunden.

## Sicherheits- und Einschränkungsregeln

- Normale KRL-I/O niemals als Sicherheitsfunktion behandeln oder Schutzfunktionen umgehen.
- Keine reale Bewegung, Ausgangsforcierung, WorkVisual-Aktivierung oder Automatikfreigabe selbst ausführen.
- Erste reale Bahnprüfung ausschließlich durch qualifiziertes Personal in T1, mit niedrigem Override, freier Sicht und sicherem Rückweg planen.
- T2 und Automatik nicht für erste Bahnvalidierung verwenden.
- Kein `$config.dat`, Safety-Projekt oder vollständige Tool-/Base-Konfiguration pauschal auf einen unbekannten Maschinenstand kopieren.
- Vor Änderungen Git-Stand, KUKA-Archiv, WorkVisual-Projekt und bei Schnittstellen SPS-/NC-Archiv sichern.
- Remotezugänge, Passwörter, Schlüssel und produktive Lizenzen nicht lesen, protokollieren oder in das Repository übernehmen.
- Offizielle Handbücher exakt passend zu KSS, Roboter, Controller und TechPackage als maßgeblich behandeln.

## Beispiele

```text
Prüfe diese LIN-Bewegung mit 180° C-Änderung. Bewerte Tool/Base, S/T,
Start- und Zielachsen, sicheren Zwischenpunkt und T1-Testplan.
```

```text
Analysiere, warum A6 nach dem Wechsel vom IL- zum Kamera-Tool unerwartet dreht.
Ändere keine Pose, bevor Herkunft, aktuelle Achsstellung und S/T geklärt sind.
```

```text
Prüfe den CNC-Türhandshake auf gehaltenes HIGH, Mehrfachstart, Timeout,
Fehlerentladen und sicheren Wiederanlauf.
```

## Bekannte Grenzen

- Die Referenz enthält anlagenspezifisches Wissen aus RoboMan-KRL; es ist nicht automatisch auf andere KRC4-Zellen übertragbar.
- Statische Lints erkennen keine Kinematik-, Scope-, Typ-, S/T- oder realen Handshakefehler vollständig.
- Simulation und Softwaretests ersetzen keine WorkVisual-Übersetzung, T1-Prüfung und reale Maschinenabnahme.
- Ohne aktuellen Maschinen-, SPS- und NC-Stand kann keine Produktionsfreigabe abgeleitet werden.

## Abhängigkeiten

- [KRC4-Roboterprogrammierung – Wissensbasis](references/kuka-krc4-roboterprogrammierung-wissensbasis.md)
- Passende KUKA-Betriebs- und Programmieranleitungen für Ziel-KSS, Roboter, Controller und TechPackages.
- Für reale Projekte: aktuelles KUKA-Archiv, WorkVisual-Projekt sowie relevante SPS-/NC-Artefakte.
