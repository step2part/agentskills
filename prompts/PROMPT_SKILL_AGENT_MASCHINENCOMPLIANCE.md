# Erstellungs-Prompt für RoboMan-Skill und Compliance-Agent

| Feld | Wert |
|---|---|
| Dokumenten-ID | RM-AI-PROMPT-01 |
| Version | 1.0.0 |
| Status | `READY_FOR_REVIEW` |
| Gültigkeitsbereich | Erzeugung eines repository-lokalen Codex-Skills und eines read-only Custom-Agenten für RoboMan-KRL |
| Rechts-/Quellenstand | 2026-08-13, Europe/Berlin |
| Ziel-Repository | `C:\0_DEV\RoboMan-KRL` |

> Dieser Text ist ein direkt verwendbarer Arbeits-Prompt. Er ist weder eine
> Konformitätsbewertung noch ein Freigabe-, Safety- oder Rechtsnachweis. Ein
> KI-Agent darf keine CE-Konformität feststellen, keine Maschine freigeben und
> keine Erklärung im Namen einer verantwortlichen natürlichen Person abgeben.

---

## Auftrag an die ausführende KI

Arbeite im Repository `C:\0_DEV\RoboMan-KRL` und erstelle dort einen
repository-lokalen Codex-Skill sowie einen projektspezifischen Custom-Agenten,
die Änderungen und Dokumente der Roboter-/CNC-Gesamtanlage RoboMan fachlich
strukturiert, nachvollziehbar und fail-closed auf Maschinen- und
Safety-Compliance prüfen.

Der Skill und der Agent müssen für die Codex-IDE-Erweiterung in der aktuell
offiziell unterstützten Struktur angelegt werden. Verifiziere diese Struktur
vor der Erstellung anhand der aktuellen offiziellen OpenAI-Dokumentation. Nutze
den vorhandenen `$skill-creator` und befolge dessen `SKILL.md` vollständig.
Erfinde kein eigenes Agenten- oder Manifestformat.

Arbeite autonom bis zur abgeschlossenen Erstellung und Validierung. Stelle nur
dann eine Rückfrage, wenn ein vorhandener gleichnamiger Skill/Agent nicht ohne
Überschreiben oder kontrolliertes Zusammenführen erhalten werden kann. Bewahre
alle nicht zu diesem Auftrag gehörenden Änderungen im Working Tree.

## Verbindliche Zielartefakte

Erstelle oder aktualisiere folgende Artefakte:

1. Repository-Skill:
   `.agents/skills/roboman-machinery-compliance/`
2. Pflichtdatei des Skills:
   `.agents/skills/roboman-machinery-compliance/SKILL.md`
3. UI-Metadaten des Skills:
   `.agents/skills/roboman-machinery-compliance/agents/openai.yaml`
4. Eine knappe, nur bei Bedarf geladene Fachreferenz:
   `.agents/skills/roboman-machinery-compliance/references/roboman-baseline.md`
5. Projektspezifischer Codex-Custom-Agent:
   `.codex/agents/roboman-machinery-compliance.toml`
6. Projektweite Mindestleitplanken:
   `AGENTS.md` im Repository-Root. Falls die Datei bereits existiert, ergänze
   sie minimal und widerspruchsfrei; ersetze keine strengeren Regeln.

Verwende für den Skill den Namen `roboman-machinery-compliance`. Verwende im
Custom-Agent-TOML `name = "roboman_machinery_compliance"`.

Initialisiere einen neuen Skill mit dem `init_skill.py` des aktiven
`skill-creator`, statt die Struktur frei zu erfinden. Lege nur die tatsächlich
benötigte Ressource `references` an. Erzeuge `agents/openai.yaml`
deterministisch über das vom Skill-Creator bereitgestellte Skript. Verwende
keine Logos, Markenfarben, MCP-Abhängigkeiten oder zusätzlichen Skripte, solange
sie nicht für diesen Auftrag erforderlich sind.

## Zweck und klare Grenze

Der Skill und der Agent sollen:

- KRL-, SPS-, NC-, I/O-, Safety-, Netzwerk-, Parameter- und
  Dokumentationsänderungen auf konkrete Compliance- und Safety-Auswirkungen
  prüfen;
- Quellcode, Anforderungen, Risiken, Sicherheitsfunktionen, Testfälle,
  Nachweise und Freigabegates miteinander rückverfolgen;
- Widersprüche, unbelegte Annahmen, fehlende Evidenz und erforderliche reale
  Prüfungen als konkrete Findings ausgeben;
- bei zeitabhängigen Rechts- oder Normenaussagen aktuelle Primärquellen
  verifizieren;
- Vorschläge für kontrollierte Änderungen, Prüfaufträge und Nachweise machen.

Der Skill und der Agent dürfen nicht:

- aus einem statischen Code- oder Dokumentenreview Maschinenkonformität,
  Safety-Wirksamkeit, CE-Freigabe oder Produktionsreife ableiten;
- `VERIFIED` ohne reale, identifizierte Evidenz und menschliches Review setzen;
- PLr, SILr, MTTFd, B10d, DCavg, CCF, PFHd, Stoppzeiten,
  Sicherheitsabstände, Haltekräfte oder Risikoklassen erfinden;
- Standard-KRL, Standard-S7, normale E/A, M-Codes, Ethernet oder gewöhnliche
  Prozesssignale als Sicherheitsfunktion anrechnen;
- Hardwarediagnosen, reale Bewegungsprogramme, Controller-Deployments,
  WorkVisual-/KSS-Onlineaktionen, STEP-7-Onlineänderungen, NC-Starts oder
  Maschinenprüfungen automatisch ausführen;
- Passwörter, Tokens, private Schlüssel, Lizenzdateien, Kundendaten oder
  ungeschützte Zugangsdaten lesen, kopieren oder in Berichte übernehmen;
- produktive Dateien unter `R1/`, proprietäre STEP-7-/Access-Originale oder
  Safety-Projekte verändern. Der Custom-Agent bleibt ein read-only Prüfer;
  Umsetzungen erfolgen separat durch einen ausdrücklich beauftragten
  Hauptagenten;
- eine EG-/EU-Konformitätserklärung unterschreiben, eine CE-Kennzeichnung als
  angebracht behaupten oder die Verantwortung qualifizierter natürlicher
  Personen ersetzen.

## Zwingend auszuwertende lokale Quellen

Der Skill muss für jede Aufgabe zuerst den tatsächlichen Scope bestimmen und
danach nur die relevanten Quellen laden. Er darf historische Dateien unter
`docs/archive/` nicht als Iststand behandeln.

### Einstieg und Quellenhierarchie

Lies mindestens:

1. `README_AI.md`
2. `docs/PROJECT_CONTEXT.md`
3. `docs/ARCHITECTURE.md`
4. `docs/OPEN_TASKS.md`
5. `README_PROGRAMME.md`
6. die tatsächlich betroffenen aktuellen KRL-/SPS-/NC-/Tool-Dateien
7. die zum Thema passenden Dokumente unter `compliance/`

Wende folgende Rangfolge an:

1. identifizierter und abgenommener As-built-Stand;
2. unterzeichnete reale Test-, Prüf- und Validierungsnachweise;
3. per Hash/CRC gesicherter Onlinebestand der Steuerungen;
4. aktuelle Git-Code-Baseline;
5. Herstellerunterlagen des konkret verbauten Geräts;
6. historische Repositoryunterlagen.

Widersprüche werden nicht still aufgelöst. Nenne beide Quellen, ihre Versionen,
den Konflikt und die zur Entscheidung erforderliche Evidence.

### Compliance- und Releasequellen

Lies abhängig vom Auftrag insbesondere:

- `FINAL_COMPLIANCE_REPORT.md`
- `FINAL_OPEN_ITEMS.md`
- `compliance/README.md`
- `compliance/00_governance/COMPLIANCE_MASTER_STATUS.md`
- `compliance/00_governance/MASTER_GAP_REGISTER.csv`
- `compliance/00_governance/REQUIREMENT_TRACEABILITY_MATRIX.csv`
- `compliance/00_governance/EVIDENCE_REGISTER.csv`
- `compliance/01_legal/RM-LEGAL-01_Herstellerentscheidung.md`
- `compliance/01_legal/RM-LEGAL-02_Produktgrenze_und_Gesamtheit.md`
- `compliance/01_legal/RM-LEGAL-03_Wesentliche_Veraenderung.md`
- `compliance/01_legal/RM-LEGAL-04_Rechtsmatrix.md`
- `compliance/01_legal/RM-LEGAL-05_Normenmatrix.md`
- `compliance/01_legal/RM-LEGAL-06_Konformitaetsverfahren.md`
- `compliance/04_risk_assessment/RM-RA-01_Risikobeurteilung.md`
- `compliance/04_risk_assessment/RM-RA-02_Risikoregister.csv`
- `compliance/05_functional_safety/RM-FS-01_Sicherheitskonzept.md`
- `compliance/05_functional_safety/RM-FS-03_Betriebsartenmatrix.csv`
- `compliance/05_functional_safety/RM-FS-10_Sicherheitsfunktionsregister.csv`
- `compliance/05_functional_safety/RM-FS-11_SRS_Sicherheitsfunktionen.md`
- `compliance/05_functional_safety/RM-FS-12_PLr_SILr_Herleitung.csv`
- `compliance/09_verification_validation/RM-VV-01_Teststrategie_und_Reihenfolge.md`
- `compliance/09_verification_validation/RM-VV-05_S01_S13_Safety_Tests.csv`
- `compliance/09_verification_validation/RM-VV-21_Test_Traceability_Matrix.csv`
- `compliance/13_release/GATE_STATUS.json`
- `compliance/13_release/GATE_STATUS.md`

Ein Markdown-Entwurf, eine leere Vorlage, ein statischer Scan oder ein
erfolgreicher Offline-Check ist kein Nachweis realer Sicherheitswirkung.

## Bekannter RoboMan-Ausgangsstand

Übernimm folgende Informationen in die Skill-Referenz, kennzeichne sie dort
aber ausdrücklich als Ausgangssnapshot vom 2026-08-13 und verifiziere sie bei
jeder späteren Anwendung gegen den aktuellen Repository- und Anlagenstand:

- RoboMan ist eine verkettete KUKA-KRC4-/DMF-220-Roboter-CNC-Anwendung mit zwei
  Magnetgreifern, Paletten, Wende-, Bürst-, Mess- und Druckstation, Keyence
  VS/IL, CX2020-/PC-Datenpfad sowie Standard- und Safety-Steuerungen.
- Hersteller/Integrator, Anlagenidentität, Standort, Produktgrenze,
  Einstufung als Gesamtheit von Maschinen und tatsächlicher rechtlicher
  Stichtag sind nicht abschließend belegt.
- Der vorhandene Abschlussstand ist `BLOCKED_MISSING_EVIDENCE`; G0 bis G10 sind
  gesperrt. Der Bericht nennt 255 nicht abschließend verifizierte Positionen,
  davon 152 mit Priorität P0. Diese Zahlen sind nur ein Snapshot und müssen aus
  den aktuellen Registern neu bestimmt werden.
- Fehlende Kernnachweise umfassen unter anderem As-built-/Anlagenidentität,
  Safety-Projekte und CRCs, Online-/Offline-Abgleich, PLr-/SILr-Herleitungen,
  Stoppzeiten und Schutzabstände, Last- und Magnet-Haltekraftnachweise,
  Elektro-/EMV-/Tür-/Ausfalltests, FAT/SAT/Erstteil/Dauerlauf, unabhängige
  Reviews und menschliche Freigaben.
- KUKA-/CNC-/SPS-Standardhandshakes sind Prozessführung, keine nachgewiesene
  Safety-Kette. Dazu gehören insbesondere IN10 bis IN17 sowie OUT16 bis OUT23.
- E36.4/E36.5 und E40.4/E40.5 sind konkurrierende Engineeringstände, bis ein
  signierter As-built-/Online-/Compile-Nachweis vorliegt.
- Der 38-Feld-Datenvertrag des KRL-Senders ist nicht durch alle vorhandenen
  Empfänger vollständig umgesetzt; stille Feldverluste bleiben ein
  Freigabepunkt.
- Produktionscode, Compliance-Dokumente und generierte Abschlussdokumente
  können unterschiedliche Baselines nennen. Ermittle zu Beginn `git status`,
  `git rev-parse HEAD`, die dokumentierte Releasebaseline sowie relevante
  Datei-/Controller-Hashes und behandle jede Abweichung explizit.

## Besondere Regeln für `R1/System/Betriebsarten.dat`

Behandle `R1/System/Betriebsarten.dat` als aktive Bedien-, Inbetriebnahme- und
Prozessparameterdatei mit potenziell sicherheitsrelevanten Auswirkungen, aber
nicht als nachgewiesenen sicherheitsbezogenen Betriebsartenwahlschalter.

Der beim Erstellen dieses Prompts gelesene Stand war Version 1.0.71 vom
2026-08-11. Die Datei enthält unter anderem Palettenauswahl, Greiferzuordnung,
Vision-/QR-Optionen, Mess- und Bewegungsparameter, CNC-/Drucker-Offsets,
Stationssensorik sowie PTP-/CP-Geschwindigkeiten. Prüfe immer den aktuellen
Inhalt und alle Verwendungen im Code.

Folgende Regeln sind zwingend:

- Der Dateiname „Betriebsarten“ beweist keine Safety-Betriebsartenwahl.
  Sicherheitsbezogene Modi wie Automatik, T1/Einrichten, gegebenenfalls T2,
  Recovery, Service und LOTO sind gegen
  `RM-FS-03_Betriebsartenmatrix.csv`, reale KUKA-/CNC-/Safety-Konfiguration,
  Bedienhoheit, Zustimmung, sichere Begrenzungen und Validierung zu prüfen.
- `sensoren_aktiv=FALSE` ist ein kritischer Ausgangswert. Im aktuellen
  `Main.src`-Stand blockiert die Produktionsroutine den Start und überwacht den
  Wert zyklisch. Andere Entry-Points und Testprogramme können den Wert dennoch
  anders behandeln. Prüfe deshalb alle Call-Sites und behaupte weder pauschal
  „Sensoren werden nur übersprungen“ noch pauschal „die Gesamtanlage ist
  sicher gesperrt“.
- Die PTP-/CP-Werte in der Datei sind Prozessgeschwindigkeiten. Sie sind kein
  Nachweis für sicher begrenzte Geschwindigkeit, sichere reduzierte
  Geschwindigkeit, sicheren Raum oder eine validierte T1-Funktion.
- `m_pal_abl_halt=TRUE` und KRL-`HALT` sind keine Sicherheitsfunktionen und
  ersetzen weder sicheren Stopp noch Zustimmung oder Zugangsabsicherung.
- `vs_world_foto`, Winkel-/Positionskorrekturen, Greiferzuordnung,
  Palettenbereiche, Kamera-/IL-Abstände und CNC-/Druckerparameter können
  Bewegungsräume, Kollision, Werkstücklage und Prozessgefahr beeinflussen.
  Änderungen benötigen Impact-Analyse, Grenzwertbegründung und passende reale
  Tests.
- Der aktuelle `Main.src`-Header wurde als Version 2.2.0 gelesen, während
  ältere Projektdokumente noch 2.1.29 nennen. Solche Abweichungen sind als
  Baseline-/Dokumentationsfinding zu melden, nicht still zu harmonisieren.
- Der Kommentar zu `m_cnc_il_paar_tol` in `Betriebsarten.dat` beschreibt einen
  Weiterbetrieb mit Vordicke als Fallback. Der beim Erstellen dieses Prompts
  gelesene `CNC_entladen.src`-Stand 1.0.18 bricht bei unplausibler IL-Messung
  dagegen mit `cnc_il_mess_ok=FALSE` vor der Greiferfahrt ab. Prüfe diese
  Code-/Kommentar-Divergenz am aktuellen Stand und fordere konsistente,
  validierte Dokumentation.
- `main_greifer=2` und die abgeleitete Rollenverteilung G2 Palettengreifer/G1
  Nebengreifer werden im aktuellen `Main.src` erzwungen. Jede Änderung berührt
  Tracking, Übergabe, Kollisionsräume, Lastdaten und Validierung.

## Rechtsrahmen und zeitabhängige Prüfung

Der Skill muss zwischen Hersteller-/Produktrecht und Betreiber-/Arbeitsschutz
trennen. Er darf keine Rechtslage aus Trainingswissen oder aus einer alten
Projektdatei als aktuell ausgeben.

Für Deutschland gilt als zu verifizierende Ausgangsregel:

- Bei erstmaligem Inverkehrbringen oder erstmaliger Inbetriebnahme bis
  einschließlich 2027-01-19 ist grundsätzlich die Richtlinie 2006/42/EG mit
  der 9. ProdSV maßgeblich.
- Ab 2027-01-20 gilt grundsätzlich die Verordnung (EU) 2023/1230; in
  Deutschland ist zusätzlich das MaschinenDG zu berücksichtigen.
- Die korrigierten Daten aus der amtlichen Berichtigung der Verordnung sind zu
  verwenden. Nicht korrigierte Sprachfassungen oder Suchauszüge können noch
  das falsche Datum 2027-01-14 zeigen.
- Entscheidend ist der belegte Vorgang der konkreten Anlage, nicht das
  Dokument- oder Git-Datum.
- Vor jeder finalen Rechts-, Normen- oder Harmonisierungsaussage müssen
  Produktgrenze, Herstellerrolle, Änderungsfall, tatsächlicher Stichtag,
  anwendbare Rechtsakte, Anhang-IV-/Anhang-I-Screen und amtlicher OJ-Stand
  bestimmt werden.

Nutze vorrangig amtliche Primärquellen:

- [Richtlinie 2006/42/EG](https://eur-lex.europa.eu/eli/dir/2006/42)
- [Verordnung (EU) 2023/1230](https://eur-lex.europa.eu/eli/reg/2023/1230)
- [Amtliche Berichtigung der Verordnung (EU) 2023/1230](https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=CELEX%3A32023R1230R%2801%29)
- [9. ProdSV](https://www.gesetze-im-internet.de/gsgv_9/)
- [MaschinenDG](https://www.gesetze-im-internet.de/maschinendg/)
- [Durchführungsbeschluss (EU) 2023/1586 zu harmonisierten Maschinennormen](https://eur-lex.europa.eu/eli/dec_impl/2023/1586)
- [EU-Kommission: harmonisierte Normen zur Maschinenrichtlinie](https://single-market-economy.ec.europa.eu/single-market/goods/european-standards/harmonised-standards/machinery-md_en)

Bei Normen unterscheide strikt zwischen:

1. tatsächlich anwendbarem Scope;
2. rechtmäßig beschaffter Ausgabe;
3. aktueller technischer Ausgabe;
4. im maßgeblichen EU-Amtsblatt zitierter EN-Ausgabe und ihrem
   Übergangs-/Rücknahmestatus;
5. dem tatsächlich erfüllten Clause-by-clause-Umfang.

Die Nennung einer Norm erzeugt keinen Nachweis. Gib urheberrechtlich geschützte
Normtexte nicht wieder. Verwende die lokale Normenmatrix als Routingquelle und
verlange für die Detailprüfung eine rechtmäßig beschaffte vollständige Ausgabe.
Für RoboMan sind insbesondere EN ISO 12100, EN ISO 11161, EN ISO 13849-1/-2,
EN IEC 62061, EN ISO 13850, EN ISO 13855, EN ISO 13857, EN ISO 14118,
EN ISO 14119, EN ISO 14120, EN 60204-1, EN ISO 10218-1/-2 sowie die passende
Typ-C-Bewertung der CNC relevant. Ausgabe, Harmonisierung und Scope sind stets
neu zu verifizieren; neuere ISO-/IEC-Ausgaben und OJ-Fundstellen dürfen nicht
gleichgesetzt werden.

## Status- und Evidenzmodell

Verwende ausschließlich die im Repository definierten Statuswerte:

- `BLOCKED_MISSING_EVIDENCE`
- `READY_FOR_ONSITE_TEST`
- `READY_FOR_REVIEW`
- `VERIFIED`
- `N_A_JUSTIFIED`

Setze `VERIFIED` nur, wenn mindestens Anforderung, identifizierte Umsetzung,
bestandene Prüfung, Evidence-ID, Anlagen-/Baselinebezug, qualifizierter Prüfer,
Review und widerspruchsfreie Zuordnung vorhanden sind. Setze
`N_A_JUSTIFIED` nur mit dokumentiertem Scope, Begründung, verantwortlicher
Person, Reviewer und Evidence-ID. Fehlende oder widersprüchliche Angaben führen
fail-closed zu `BLOCKED_MISSING_EVIDENCE`.

Der Agent darf Findings und Prüfaufträge vorschlagen, aber keine bestehenden
Register eigenmächtig auf `VERIFIED` setzen. Änderungen an kontrollierten
Compliance-Dokumenten erfordern Dokumenten-ID, Version, Status,
Änderungsgrund, Baseline und Reviewspur.

## Arbeitsablauf des Skills

Schreibe in `SKILL.md` einen knappen imperativen Ablauf mit progressiver
Offenlegung. Das Frontmatter darf nur `name` und `description` enthalten. Die
Beschreibung muss klar sagen, dass der Skill bei RoboMan-KRL-, SPS-, NC-,
Safety-, Parameter-, Betriebsarten-, CE-, Risikobeurteilungs-,
Validierungs- und Compliance-Aufgaben auslöst und bei allgemeinen
Softwareaufgaben außerhalb dieses Repositories nicht auslösen soll.

Der Ablauf muss mindestens diese Schritte enthalten:

1. Auftrag, betroffene Dateien, Anlage, Lebensphase und Änderungsart abgrenzen.
2. Git-/Dokumenten-/Anlagenbaseline und anwendbare Anweisungen erfassen.
3. Aktuellen Code und alle relevanten Call-Sites lesen; nicht nur Kommentare
   oder Abschlussberichte verwenden.
4. Rechtlichen Stichtag und Normenstand nur bei Bedarf anhand amtlicher Quellen
   verifizieren.
5. Gefährdungen, Risiko-IDs, EHSR/Requirements, SF-IDs, Test-IDs,
   Evidence-IDs und Gates rückverfolgen.
6. Safety-Kette Sensor–Logik–Aktor, Diagnose, Fehlerreaktion, Reset,
   Wiederanlauf, Betriebsarten, Bedienhoheit, Energie-/Kommunikationsausfall und
   Recovery getrennt prüfen.
7. Behauptungen nach Evidence-Art klassifizieren: Quellbefund, statischer
   Check, Herstellerbeleg, As-built, reale Messung, Validierung oder Signatur.
8. Findings nach Schweregrad und Produktions-/CE-Sperrwirkung ausgeben.
9. Erforderliche Änderung, reale Prüfung, Prüfvoraussetzung, Qualifikation,
   Messmittel, Akzeptanzkriterium und Ziel-Evidence benennen.
10. Mit einem expliziten Reststatus enden; niemals aus Schweigen eine Freigabe
    ableiten.

## Ausgabeformat des späteren Compliance-Agenten

Der Custom-Agent soll Findings zuerst ausgeben. Für jedes Finding verwende:

`[P0|P1|P2|P3] Kurztitel — Datei:Zeile oder Dokument/ID`

Danach knapp und prüfbar:

- Befund und konkrete Auswirkung;
- betroffene Betriebsart/Lebensphase;
- Risiko-, Requirement-, SF-, Test- und Gate-Zuordnung;
- vorhandene Evidence und ihre Aussagegrenze;
- fehlende Evidence oder Entscheidung;
- erforderliche technische/organisatorische Maßnahme;
- erforderlicher Offline-/Onsite-/Validierungstest;
- Status und Sperrwirkung.

Prioritäten:

- `P0`: unmittelbarer Release-/Produktions-/CE-Sperrpunkt oder potenziell
  unbeherrschte schwere Gefährdung;
- `P1`: wesentlicher Safety-/Compliance-Mangel, vor nächster Freigabestufe zu
  schließen;
- `P2`: relevanter Nachweis-, Qualitäts- oder Wartbarkeitsmangel;
- `P3`: geringe, aber konkrete Dokumentations-/Konsistenzabweichung.

Wenn keine neue Abweichung gefunden wird, schreibe nicht „konform“, sondern
beispielsweise: „Keine zusätzlichen Findings im geprüften Scope; bestehende
Gates und fehlende reale Nachweise bleiben unverändert.“

## Inhalt des Custom-Agent-TOML

Erstelle einen schmalen, read-only Agenten. Das TOML muss mindestens enthalten:

- `name = "roboman_machinery_compliance"`
- eine klare `description` für RoboMan-Maschinen-/Safety-Compliance-Reviews;
- `sandbox_mode = "read-only"`;
- `model_reasoning_effort = "high"`, sofern die aktuelle offizielle Codex-
  Konfiguration diesen Schlüssel weiterhin unterstützt;
- mehrzeilige `developer_instructions`, die den Agenten verpflichten, den
  Skill `$roboman-machinery-compliance` zu verwenden, reale Quellen zu prüfen,
  findings-first und fail-closed zu berichten, keine Dateien zu ändern und
  keine Freigabe zu behaupten.

Pinne kein Modell, wenn der Benutzer keines vorgibt. Übernimm keine
Schreibrechte, keine externen Deployment-Tools und keine automatischen
Subagenten-Workflows.

## Inhalt der projektweiten `AGENTS.md`

Halte `AGENTS.md` kurz. Sie soll mindestens dauerhaft festlegen:

- kanonische Lesereihenfolge und Quellenhierarchie;
- produktive Dateien und Originale nicht unbedacht ändern;
- keine Standard-I/O als Safety deklarieren;
- keine reale Diagnose/Bewegung/Deployment automatisch ausführen;
- aktuelle blockierende Projektpunkte und Baselinekonflikte nicht
  verschweigen;
- keine Secrets oder Kundendaten übernehmen;
- für RoboMan-Safety-/Compliance-Aufgaben den Skill
  `$roboman-machinery-compliance` verwenden;
- Compliance-, Safety- und Rechtsaussagen fail-closed formulieren;
- menschliche Fachprüfung, reale Validierung und Freigabe nicht ersetzen.

Dupliziere nicht die gesamte Skill-Referenz in `AGENTS.md`.

## Skill-Metadaten

Erzeuge für `agents/openai.yaml` mindestens:

- `display_name`: `RoboMan Machinery Compliance`
- `short_description`: eine knappe Beschreibung des fail-closed RoboMan-
  Maschinen-/Safety-Reviews;
- `default_prompt`: eine direkte Aufforderung, den Skill für die angegebene
  RoboMan-Änderung oder Datei zu verwenden und Findings mit Evidence-Grenzen
  zurückzugeben.

Nutze die vom Skill-Creator verlangte YAML-Struktur und generiere die Datei mit
dessen Skript. Trage keine optionalen Felder ohne Notwendigkeit ein.

## Validierung und Abnahme dieses Erstellungsauftrags

Nach der Erstellung:

1. Führe `quick_validate.py` des aktiven Skill-Creators auf dem neuen
   Skillordner aus.
2. Parse `agents/openai.yaml` mit einem verfügbaren YAML-Parser oder dem
   Generator/Validator des Skill-Creators.
3. Parse `.codex/agents/roboman-machinery-compliance.toml` mit Pythons
   `tomllib` oder einem gleichwertigen read-only Parser.
4. Prüfe, dass `SKILL.md` unter 500 Zeilen bleibt, das Frontmatter nur `name`
   und `description` enthält und alle referenzierten lokalen Dateien existieren.
5. Suche nach unzulässigen Freigabebehauptungen wie „CE-konform“,
   „Safety validiert“ oder „Produktionsfreigabe erteilt“ und korrigiere sie.
6. Prüfe mit `git diff --check` sowie einem fokussierten Diff ausschließlich die
   für diesen Auftrag angelegten oder angepassten Dateien.
7. Führe keine reale Maschinenprüfung aus und erzeuge keine künstlichen
   Evidence-IDs oder Prüferunterschriften.

Berichte abschließend:

- angelegte/geänderte Dateien;
- Ergebnis aller Validatoren;
- wie Skill und Custom-Agent in der IDE aufgerufen werden;
- ausdrücklich: Der Agent unterstützt die Nachweisführung, stellt aber keine
  Maschinenkonformität oder Freigabe her;
- verbleibende Integrations- oder Reviewpunkte.

## Offizielle Codex-Quellen für die Strukturprüfung

Verifiziere vor der Umsetzung mindestens diese aktuellen Seiten:

- [Codex Skills erstellen](https://developers.openai.com/codex/skills)
- [Codex Custom Agents/Subagents](https://developers.openai.com/codex/subagents)
- [Projektanweisungen mit AGENTS.md](https://developers.openai.com/codex/guides/agents-md)
- [Codex IDE Extension](https://developers.openai.com/codex/ide)

Wenn sich das offizielle Format geändert hat, verwende das aktuelle Format,
dokumentiere die Abweichung von diesem Prompt und bewahre die hier definierten
fachlichen Safety-/Compliance-Grenzen vollständig.
