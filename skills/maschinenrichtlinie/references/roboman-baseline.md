# RoboMan-Baseline und Quellenrouting

## Verwendungsregel

Diese Referenz ist kein Konformitäts-, Safety- oder Freigabenachweis. Den Snapshot vom 2026-08-13 vor jeder Anwendung gegen den aktuellen Repository-, As-built- und Anlagenstand verifizieren. Abweichungen als Findings behandeln; historische Zahlen und Versionen nicht ungeprüft fortschreiben.

## Kanonischer Einstieg

Nach dem tatsächlichen Scope mindestens diese aktuellen Quellen lesen, sofern vorhanden:

1. `README_AI.md`
2. `docs/PROJECT_CONTEXT.md`
3. `docs/ARCHITECTURE.md`
4. `docs/OPEN_TASKS.md`
5. `README_PROGRAMME.md`
6. betroffene aktuelle KRL-, SPS-, NC-, I/O-, Netzwerk-, Parameter- und Tool-Dateien
7. passende aktuelle Unterlagen unter `compliance/`

Fehlende Pflichtquellen nennen. Dateien unter `docs/archive/` nur als historische Hinweise verwenden.

## Quellenhierarchie

1. Identifizierten und abgenommenen As-built-Stand verwenden.
2. Unterzeichnete reale Test-, Prüf- und Validierungsnachweise verwenden.
3. Per Hash oder CRC gesicherten Onlinebestand der Steuerungen verwenden.
4. Aktuelle Git-Codebaseline verwenden.
5. Herstellerunterlagen des konkret verbauten Geräts verwenden.
6. Historische Repositoryunterlagen nur ergänzend verwenden.

Bei Konflikten beide Quellen, ihre Versionen, den Konflikt und die zur Entscheidung erforderliche Evidence nennen.

## Compliance-Routing

Abhängig vom Scope insbesondere prüfen:

- Abschluss und Governance: `FINAL_COMPLIANCE_REPORT.md`, `FINAL_OPEN_ITEMS.md`, `compliance/README.md`, `compliance/00_governance/COMPLIANCE_MASTER_STATUS.md`, `MASTER_GAP_REGISTER.csv`, `REQUIREMENT_TRACEABILITY_MATRIX.csv`, `EVIDENCE_REGISTER.csv`.
- Recht und Normen: `RM-LEGAL-01_Herstellerentscheidung.md` bis `RM-LEGAL-06_Konformitaetsverfahren.md` unter `compliance/01_legal/`.
- Risiko: `compliance/04_risk_assessment/RM-RA-01_Risikobeurteilung.md` und `RM-RA-02_Risikoregister.csv`.
- Functional Safety: `RM-FS-01_Sicherheitskonzept.md`, `RM-FS-03_Betriebsartenmatrix.csv`, `RM-FS-10_Sicherheitsfunktionsregister.csv`, `RM-FS-11_SRS_Sicherheitsfunktionen.md` und `RM-FS-12_PLr_SILr_Herleitung.csv` unter `compliance/05_functional_safety/`.
- Verifikation und Validierung: `RM-VV-01_Teststrategie_und_Reihenfolge.md`, `RM-VV-05_S01_S13_Safety_Tests.csv` und `RM-VV-21_Test_Traceability_Matrix.csv` unter `compliance/09_verification_validation/`.
- Release: `compliance/13_release/GATE_STATUS.json` und `GATE_STATUS.md`.

## Ausgangssnapshot 2026-08-13

Folgende Angaben stammen aus dem Erstellungs-Prompt und sind nur zu verifizierende Hinweise:

- RoboMan wurde als verkettete KUKA-KRC4-/DMF-220-Roboter-CNC-Anwendung mit zwei Magnetgreifern, Paletten, Wende-, Bürst-, Mess- und Druckstation, Keyence VS/IL, CX2020-/PC-Datenpfad sowie Standard- und Safety-Steuerungen beschrieben.
- Hersteller-/Integratorrolle, Anlagenidentität, Standort, Produktgrenze, Einstufung als Gesamtheit von Maschinen und rechtlicher Stichtag waren nicht abschließend belegt.
- Der dokumentierte Status war `BLOCKED_MISSING_EVIDENCE`; G0 bis G10 waren gesperrt. Genannt wurden 255 nicht abschließend verifizierte Positionen, davon 152 P0. Diese Zahlen aus den aktuellen Registern neu bestimmen.
- Als fehlend galten unter anderem As-built-/Identitätsnachweise, Safety-Projekte und CRCs, Online-/Offline-Abgleich, PLr-/SILr-Herleitungen, Stoppzeiten, Schutzabstände, Last- und Magnet-Haltekraftnachweise, Elektro-/EMV-/Tür-/Ausfalltests, FAT, SAT, Erstteil, Dauerlauf, unabhängige Reviews und menschliche Freigaben.
- KUKA-/CNC-/SPS-Standardhandshakes, insbesondere IN10 bis IN17 und OUT16 bis OUT23, waren nur Prozessführung und keine nachgewiesene Safety-Kette.
- E36.4/E36.5 sowie E40.4/E40.5 galten als konkurrierende Engineeringstände, bis signierte As-built-, Online- und Compile-Nachweise vorliegen.
- Der 38-Feld-Datenvertrag des KRL-Senders war nicht durch alle Empfänger vollständig umgesetzt; stille Feldverluste blieben ein Freigabepunkt.
- Produktionscode, Compliance-Dokumente und generierte Abschlussdokumente konnten unterschiedliche Baselines nennen. Deshalb Git-Stand, Commit, Releasebaseline und relevante Datei-/Controller-Hashes vergleichen.

## `R1/System/Betriebsarten.dat`

Die Datei als Bedien-, Inbetriebnahme- und Prozessparameterdatei mit potenziell sicherheitsrelevanten Auswirkungen behandeln, nicht als nachgewiesenen Safety-Betriebsartenwahlschalter.

Der gelesene Snapshot war Version 1.0.71 vom 2026-08-11. Immer den aktuellen Inhalt und alle Verwendungen prüfen.

- Automatik, T1/Einrichten, gegebenenfalls T2, Recovery, Service und LOTO gegen Betriebsartenmatrix, reale KUKA-/CNC-/Safety-Konfiguration, Bedienhoheit, Zustimmung, sichere Begrenzungen und Validierung prüfen.
- `sensoren_aktiv=FALSE` als kritisch behandeln. Der Snapshot von `Main.src` blockierte den Produktionsstart und überwachte den Wert zyklisch; alle anderen Entry-Points und Testprogramme trotzdem prüfen.
- PTP-/CP-Werte nur als Prozessgeschwindigkeiten behandeln, nicht als Nachweis sicher begrenzter Geschwindigkeit, sicheren Raums oder validierter T1-Funktion.
- `m_pal_abl_halt=TRUE` und KRL-`HALT` nicht als Sicherheitsfunktionen behandeln.
- Vision-, Winkel-, Positions-, Greifer-, Paletten-, Kamera-/IL-, CNC- und Druckparameter auf Bewegungsraum, Kollision, Werkstücklage und Prozessgefahr prüfen. Änderungen benötigen Grenzwertbegründung und reale Tests.
- Den Snapshot-Konflikt `Main.src` 2.2.0 gegenüber Dokumentation 2.1.29 als Baselinefinding prüfen.
- Die Divergenz zwischen dem Fallback-Kommentar zu `m_cnc_il_paar_tol` und dem im Snapshot abbrechenden `CNC_entladen.src` 1.0.18 aktuell nachprüfen.
- `main_greifer=2` und die Rollen G2 Palettengreifer/G1 Nebengreifer waren im Snapshot durch `Main.src` erzwungen. Änderungen auf Tracking, Übergabe, Kollisionsräume, Lastdaten und Validierung prüfen.

## Zeitabhängiges Rechts- und Normenrouting

Vor einer finalen Aussage Produktgrenze, Herstellerrolle, Änderungsfall, tatsächlichen Vorgang/Stichtag, anwendbare Rechtsakte, Anhang-Screening und aktuellen EU-Amtsblattstand bestimmen. Ausgangsannahmen niemals allein aus Git- oder Dokumentdatum ableiten.

Amtliche Primärquellen bevorzugen:

- Richtlinie 2006/42/EG: <https://eur-lex.europa.eu/eli/dir/2006/42>
- Verordnung (EU) 2023/1230: <https://eur-lex.europa.eu/eli/reg/2023/1230>
- Amtliche Berichtigung: <https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=CELEX%3A32023R1230R%2801%29>
- 9. ProdSV: <https://www.gesetze-im-internet.de/gsgv_9/>
- MaschinenDG: <https://www.gesetze-im-internet.de/maschinendg/>
- Durchführungsbeschluss (EU) 2023/1586: <https://eur-lex.europa.eu/eli/dec_impl/2023/1586>
- EU-Kommission zu harmonisierten Maschinennormen: <https://single-market-economy.ec.europa.eu/single-market/goods/european-standards/harmonised-standards/machinery-md_en>

Für neue Maschinen, die in Deutschland vor dem 2027-01-20 in Verkehr gebracht oder erstmals in Betrieb genommen werden, grundsätzlich die Richtlinie 2006/42/EG und ihre Umsetzung durch die 9. ProdSV als Ausgangspunkt prüfen. Ab 2027-01-20 grundsätzlich die Verordnung (EU) 2023/1230 prüfen. Einzelne Vorschriften der Verordnung gelten bereits vorher. Das MaschinenDG trat bereits am 2025-12-06 in Kraft; zentrale Vorschriften werden nach seiner gestaffelten Regelung erst ab 2027-01-20 angewendet. Die amtliche Berichtigung ersetzte in mehreren Vorschriften das ursprünglich veröffentlichte Datum 2027-01-14 durch 2027-01-20. Übergangs-, Sonder- und Änderungstatbestände immer aktuell verifizieren.

Produkte, die nachweislich richtlinienkonform vor dem 2027-01-20 in Verkehr gebracht wurden, können Übergangsregeln unterliegen. Diese Regeln nicht auf eine Anlage übertragen, deren rechtzeitiges Inverkehrbringen und Identität nicht belegt sind.

Fail-closed formulieren: „Der anwendbare Rechtsrahmen ist noch nicht abschließend bestimmt. Bis Produktgrenze, Herstellerrolle, tatsächliches Inverkehrbringen beziehungsweise erste Inbetriebnahme, Änderungsfall und weitere Rechtsakte durch belastbare Evidence geklärt sind, bleibt die Bewertung `BLOCKED_MISSING_EVIDENCE`. Daraus folgt weder eine CE-, Konformitäts- noch Produktionsfreigabe.“

Bei Normen getrennt bestimmen:

1. tatsächlichen Anwendungsbereich;
2. rechtmäßig beschaffte Ausgabe;
3. aktuelle technische Ausgabe;
4. im maßgeblichen EU-Amtsblatt zitierte EN-Ausgabe einschließlich Übergangs- und Rücknahmestatus;
5. nachgewiesenen Clause-by-clause-Erfüllungsumfang.

Die lokale Normenmatrix nur als Routingquelle verwenden. Insbesondere EN ISO 12100, EN ISO 11161, EN ISO 13849-1/-2, EN IEC 62061, EN ISO 13850, EN ISO 13855, EN ISO 13857, EN ISO 14118, EN ISO 14119, EN ISO 14120, EN 60204-1, EN ISO 10218-1/-2 und eine passende Typ-C-Bewertung der CNC auf Ausgabe, Scope und OJ-Status neu prüfen.

Eine Konformitätsvermutung nicht ansetzen, solange exakt angewandte EN-Ausgabe, Fundstelle im maßgeblichen EU-Amtsblatt, Einschränkungen, Rücknahmedaten und tatsächlich abgedeckte Anforderungen nicht belegt sind. Die informative Übersicht der EU-Kommission nicht mit der rechtswirksamen Amtsblattveröffentlichung gleichsetzen.
