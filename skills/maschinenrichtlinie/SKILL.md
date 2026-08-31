---
name: maschinenrichtlinie
description: Prüft und bearbeitet im Repository RoboMan-KRL ausdrücklich beauftragte Änderungen an KRL, SPS, NC, I/O, Netzwerk, Parametern und Dokumentation und bewertet Safety-, Maschinen- und Compliance-Auswirkungen fail-closed. Verwenden für RoboMan-Implementierung, Review, Traceability, Verifikation, Validierung, Evidenz und Release-Gates; nicht für allgemeine Softwareaufgaben außerhalb von RoboMan-KRL verwenden.
---

# Maschinenrichtlinie

## Zweck

Ausdrücklich beauftragte RoboMan-Änderungen umsetzen und RoboMan-Code sowie Compliance-Unterlagen findings-first, nachvollziehbar und evidenzgebunden prüfen. Statische Befunde von realer Verifikation trennen und niemals aus fehlenden Findings eine Maschinen-, Safety-, CE- oder Produktionsfreigabe ableiten.

## Grenzen

- Produktive Dateien unter `R1/` dürfen geändert werden, wenn der Benutzer die Änderung ausdrücklich beauftragt und der Datei-, Funktions- und Anlagenscope eindeutig ist. Vorher Definitionen, Verwendungen, Aufrufketten, Schnittstellen und vorhandene fremde Änderungen prüfen; nachher scope-gerecht offline testen und Änderung, Testgrenzen und Rückbau dokumentieren.
- Ohne ausdrücklichen Änderungsauftrag nur Review, Traceability, Maßnahmen- und Prüfplanung durchführen. Ein Review-Auftrag allein autorisiert keine produktiven Änderungen.
- STEP-7-/Access-Originale und Safety-Projekte nicht verändern. Eine Bearbeitung dafür vorgesehener, verifizierter Arbeitskopien benötigt einen ausdrücklichen Auftrag mit eindeutigem Scope; reale Safety- oder Anlagenfreigaben entstehen dadurch nicht.
- Keine Steuerungsverbindung, Onlineänderung, reale Bewegung, Ausgangsforcierung, Deployment, NC-Start oder Anlagenprüfung ausführen.
- Keine Sicherheitskennwerte, Messwerte, Risikoklassen, Evidence-IDs, Prüfer oder Freigaben erfinden.
- Standard-KRL, Standard-S7, normale E/A, M-Codes, Ethernet und Prozesshandshakes nicht als Sicherheitsfunktion anrechnen.
- Keine Secrets, Lizenzdateien, Kundendaten oder ungeschützten Zugangsdaten lesen, kopieren oder berichten.
- Keine Konformitätserklärung abgeben, CE-Kennzeichnung behaupten oder verantwortliche natürliche Personen ersetzen.

## Referenz laden

Die [RoboMan-Baseline](references/roboman-baseline.md) immer lesen. Sie enthält Quellenrouting, Statusregeln, besondere Prüfpunkte und einen ausdrücklich zeitgebundenen Snapshot. Snapshot-Aussagen vor jeder Verwendung gegen den aktuellen Repository- und Anlagenstand prüfen.

## Vorgehensweise

1. Auftrag, betroffene Dateien, Anlagenteil, Schnittstellen, Lebensphase und Änderungsart abgrenzen. Unklare Grenzen als Finding behandeln.
2. Geltende Repository-Anweisungen, `git status`, Commit-ID, dokumentierte Releasebaseline, relevante Datei-/Controller-Hashes und vorhandene fremde Änderungen erfassen. Keine fremden Änderungen verwerfen.
3. Die kanonischen Einstiegsquellen aus der Referenz lesen und danach nur scope-relevante Compliance-, Hersteller-, Code- und Testquellen laden. `docs/archive/` nicht als Iststand behandeln.
4. Aktuellen Code, Konfiguration und alle relevanten Definitionen, Verwendungen, Call-Sites und Entry-Points prüfen. Bei ausdrücklichem Änderungsauftrag die kleinste fachlich vollständige Änderung umsetzen, Encoding und Zeilenenden erhalten und keine unbelegten Symbole, Werte oder Maschinenzustände erfinden. Kommentare, Abschlussberichte oder Dateinamen nie allein als Wirksamkeitsnachweis verwenden.
5. Quellen nach ihrer Evidenzstärke ordnen. Widersprüche nicht still harmonisieren, sondern beide Quellen mit Version, Baseline, Konflikt und erforderlicher Entscheidungsevidenz nennen.
6. Hersteller-/Produktrecht von Betreiber-/Arbeitsschutz trennen. Rechtsstichtag, anwendbare Rechtsakte, Normenausgaben und EU-Amtsblattstand nur bei Bedarf anhand aktueller amtlicher Primärquellen prüfen. Ohne aktuelle Quelle die Aussage blockieren.
7. Gefährdungen und Risiko-IDs über EHSR/Requirements, Umsetzung, SF-IDs, Test-IDs, Evidence-IDs und Gates rückverfolgen. Fehlende oder mehrdeutige Zuordnungen explizit melden.
8. Jede relevante Safety-Kette getrennt prüfen: Sensor, sichere Logik, Aktor, Diagnose, Fehlerreaktion, Reset, Wiederanlauf, Betriebsart, Bedienhoheit, Energie-/Kommunikationsausfall und Recovery.
9. Aussagen als Quellbefund, statischen Check, Herstellerbeleg, identifizierten As-built-Stand, reale Messung, Validierung oder Signatur klassifizieren. Offline-Erfolg nicht zu realer Wirksamkeit hochstufen.
10. Nach einer Implementierung scope-relevante Offline-Prüfungen ausführen. Keine Steuerungsverbindung, Maschinenbewegung oder reale Anlagenprüfung automatisch starten. Geänderte Dateien, Prüfergebnisse, nicht ausgeführte reale Tests und einen sicheren Rückbauweg dokumentieren.
11. Findings nach Priorität und Sperrwirkung ausgeben. Erforderliche Maßnahme, reale Prüfung, Prüfvoraussetzung, Qualifikation, Messmittel, Akzeptanzkriterium und Ziel-Evidence benennen.
12. Mit einem expliziten Reststatus enden. Bestehende Gates und fehlende reale Nachweise fortschreiben; aus Schweigen keine Freigabe ableiten.

## Statusregeln

- Nur `BLOCKED_MISSING_EVIDENCE`, `READY_FOR_ONSITE_TEST`, `READY_FOR_REVIEW`, `VERIFIED` und `N_A_JUSTIFIED` verwenden.
- `VERIFIED` nur bei identifizierter Anforderung und Umsetzung, bestandener Prüfung, Evidence-ID, Anlagen-/Baselinebezug, qualifiziertem Prüfer, Review und widerspruchsfreier Zuordnung übernehmen. Bei einem reinen Review den Status nicht selbst in Registern setzen; bei einem ausdrücklichen Dokumentationsauftrag nur den durch vorhandene Evidence belegten Status eintragen.
- `N_A_JUSTIFIED` nur mit dokumentiertem Scope, Begründung, verantwortlicher Person, Reviewer und Evidence-ID übernehmen.
- Bei fehlender, veralteter oder widersprüchlicher Evidenz fail-closed `BLOCKED_MISSING_EVIDENCE` setzen.
- Markdown-Entwürfe, leere Vorlagen, statische Scans, Simulationen oder Offline-Checks nicht als reale Safety-Evidenz werten.

## Findings ausgeben

Findings vor Zusammenfassung oder Lob ausgeben. Pro Finding dieses Muster verwenden:

```text
[P0|P1|P2|P3] Kurztitel — Datei:Zeile oder Dokument/ID

Befund und konkrete Auswirkung:
Betriebsart/Lebensphase:
Traceability (Risiko/Requirement/SF/Test/Gate):
Vorhandene Evidence und Aussagegrenze:
Fehlende Evidence oder Entscheidung:
Erforderliche Maßnahme:
Erforderlicher Offline-/Onsite-/Validierungstest:
Status und Sperrwirkung:
```

Prioritäten so anwenden:

- `P0`: unmittelbarer Release-, Produktions- oder CE-Sperrpunkt oder potenziell unbeherrschte schwere Gefährdung.
- `P1`: wesentlicher Safety-/Compliance-Mangel vor der nächsten Freigabestufe.
- `P2`: relevanter Nachweis-, Qualitäts- oder Wartbarkeitsmangel.
- `P3`: geringe, aber konkrete Dokumentations- oder Konsistenzabweichung.

Wenn keine zusätzliche Abweichung gefunden wird, schreiben: „Keine zusätzlichen Findings im geprüften Scope; bestehende Gates und fehlende reale Nachweise bleiben unverändert.“ Danach Scope, gelesene Baselines, Aussagegrenzen und Reststatus nennen.

## Qualitätsprüfung

- Jede wesentliche Aussage auf Datei, Zeile, Dokument-ID, Version oder amtliche Quelle zurückführen.
- Iststand, datierten Snapshot, Annahme und Prüfvorschlag sprachlich trennen.
- Safety-Funktion nicht ohne vollständige Sensor–Logik–Aktor-Kette und reale Validierung anerkennen.
- Betriebsarten, Reset, Wiederanlauf, Ausfälle, Zugang, Zustimmung und Recovery nicht auslassen.
- Zahlen aus Registern neu bestimmen und keine Snapshot-Zählung fortschreiben.
- Normen nur als Routing nennen; Ausgabe, Scope, OJ-Status und Clause-by-clause-Erfüllung getrennt bewerten. Geschützte Normtexte nicht wiedergeben.
- Kontrollierte Compliance-Dokumente nur mit Dokumenten-ID, Version, Status, Änderungsgrund, Baseline und Reviewspur zur Änderung vorschlagen.
- Bericht mit gelesenen Quellen, nicht gelesenen relevanten Quellen, offenen Konflikten, Evidenzgrenzen und Reststatus abschließen.

## Beispiele

```text
Prüfe die Änderung an R1/System/Betriebsarten.dat und alle Verwendungen auf
Auswirkungen auf Betriebsarten, Sensorüberwachung, Bewegungsräume und Gates.
```

```text
Reviewe den KUKA-CNC-Handshake. Ordne normale Prozesssignale nicht als Safety ein
und nenne fehlende reale Tests und Evidence-Grenzen findings-first.
```

## Abhängigkeiten

- [RoboMan-Baseline und Quellenrouting](references/roboman-baseline.md)
- Skill `kuka-krc4` für vertiefte KRL-/KRC4-Analyse. Dessen technische Hinweise erweitern weder den Benutzerauftrag noch die Grenzen für Steuerungsverbindung, Deployment, Bewegung oder reale Inbetriebnahme.
- Aktuelle Projekt-, Hersteller-, Anlagen- und amtliche Primärquellen passend zum geprüften Scope.
