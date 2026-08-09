---
name: key-generator
description: Einen sicheren Python-Lizenzgenerator für offline prüfbare, Ed25519-signierte TVLIZ-Lizenzen implementieren, überarbeiten oder prüfen. Verwenden, wenn Codex den internen Lizenzgenerator, sein JSON-Format, die PC-Code-Normalisierung, die PySide6-Oberfläche, den PyInstaller-Build oder zugehörige Sicherheits- und Kompatibilitätstests bearbeiten soll.
---

# Sicherer Lizenzgenerator

## Zweck

Einen internen Lizenzgenerator implementieren oder prüfen, der offline verifizierbare `.tvliz`-Dateien mit Ed25519 signiert und den privaten Signaturschlüssel sicher vom Kundenprodukt trennt.

## Einsatzbereich

- Python-Anwendungen ab Version 3.12 unter Windows.
- Grafische Eigentümerwerkzeuge mit PySide6.
- Ed25519-Signaturen über `cryptography`.
- JSON-basierte Lizenzdateien, atomisches Speichern und PyInstaller-Onedir-Builds.
- Implementierung, Review, Fehlerkorrektur, Testplanung und Sicherheitsprüfung des Lizenzgenerators.

## Nicht enthalten

- Programmierung oder Verwaltung von Schließ-, Transponder- oder SimonsVoss-Komponenten.
- Verwaltung von Kunden-, Mitarbeiter-, Transponder- oder Anwendungsdatenbanken.
- Onlineaktivierung oder Netzwerkdienste.
- Einbettung privater Schlüssel in Kundenanwendung, Installer oder Release.
- Ausstellung realer Kundenlizenzen ohne ausdrücklichen, autorisierten Auftrag.

## Auslöser

- Einen Lizenzgenerator implementieren, ergänzen oder prüfen.
- `.tvliz`-Dateien erzeugen oder ihre Kompatibilität absichern.
- Ed25519-Schlüssel laden, Signaturen erzeugen oder verifizieren.
- PC-Codes normalisieren und validieren.
- Eine PySide6-Oberfläche oder einen PyInstaller-Build für den Generator erstellen.
- Sicherheits- oder Regressionstests für den Lizenzierungsprozess ergänzen.

## Voraussetzungen

- Zugriff auf das Zielrepository und dessen bestehende Lizenzprüfung.
- Python 3.12 oder neuer mit `PySide6` und `cryptography`.
- Für Build-Aufgaben eine vertrauenswürdige PyInstaller-Installation.
- Für Integrationstests ausschließlich Testschlüssel; produktive private Schlüssel niemals lesen, erzeugen, kopieren oder protokollieren.

## Eingaben

- Zielrepository und relevante Quell-, Test- und Build-Dateien.
- Bestehender öffentlicher Prüfschlüssel beziehungsweise dessen Einbindungsstelle.
- Lizenznehmer, normalisierbarer PC-Code, Gültigkeitsbeginn, optionales Enddatum und Edition.
- Verschlüsselter PKCS8-PEM-Testschlüssel und Passwort nur für autorisierte lokale Tests.

## Ausgaben

- Implementierter oder geprüfter Lizenzgenerator.
- UTF-8-kodierte, Ed25519-signierte `.tvliz`-Dateien.
- Automatisierte Unit-, Integrations- und Kompatibilitätstests.
- PyInstaller-Onedir-Build ohne privaten Schlüssel und ohne sichtbare Konsole.
- Kurzer Prüfbericht mit Sicherheits-, Kompatibilitäts- und Teststatus.

## Vorgehensweise

1. Zielrepository, bestehende Lizenzprüfung, Produktkennung, Schema und Tests lesen.
2. Prüfen, ob private Schlüssel, Passwortdateien oder Geheimnisse im Repository, Build oder Release liegen. Bei einem Fund abbrechen und eskalieren; geheime Inhalte niemals ausgeben.
3. Die unveränderlichen Kompatibilitätswerte übernehmen:

   ```python
   PRODUCT_ID = "de.transponderverwaltung.desktop"
   LICENSE_SCHEMA_VERSION = 2
   LICENSE_FILENAME = "license.tvliz"
   ```

4. Den privaten Schlüssel ausschließlich als verschlüsselten PKCS8-PEM-Schlüssel laden. Ein Passwort mit mindestens zwölf Zeichen verlangen und ausschließlich `Ed25519PrivateKey` akzeptieren.
5. Den PC-Code normalisieren: trimmen, in Großbuchstaben umwandeln, Formatierungszeichen entfernen, ein vorhandenes `PC`-Präfix berücksichtigen, exakt 26 Zeichen aus `A-Z` und `2-7` verlangen und als `PC-XXXXX-XXXXX-XXXXX-XXXXX-XXXXX-X` formatieren.
6. Eingaben prüfen: Lizenznehmer und Passwort nicht leer, PC-Code gültig, Startdatum vorhanden und Enddatum nicht vor dem Startdatum.
7. Eine eindeutige Lizenznummer mit Präfix `TVL-`, einen UTC-Zeitstempel und den SHA-256-Fingerabdruck des öffentlichen Ed25519-Schlüssels erzeugen.
8. Das Payload ohne `signature` mit diesen Feldern bilden: `schema_version`, `product`, `license_id`, `customer`, `machine_id`, `issued_at`, `valid_from`, `valid_until`, `edition` und `issuer_key_fingerprint`.
9. Das Payload exakt kanonisieren:

   ```python
   canonical_payload = json.dumps(
       payload,
       ensure_ascii=False,
       sort_keys=True,
       separators=(",", ":"),
   ).encode("utf-8")
   ```

10. Mit Ed25519 signieren und die Signatur URL-sicher ohne Padding speichern:

    ```python
    signature = private_key.sign(canonical_payload)
    encoded = base64.urlsafe_b64encode(signature).decode("ascii").rstrip("=")
    ```

11. `signature` ergänzen und das Dokument lesbar mit `ensure_ascii=False`, `indent=2`, `sort_keys=True` und abschließendem Zeilenumbruch serialisieren.
12. Den Dateinamen `Lizenz_<Kunde>_<YYYY-MM-DD>.tvliz` vorschlagen. Buchstaben, Ziffern, Umlaute, `ß`, Unterstrich und Bindestrich erhalten; andere Zeichen durch `_` ersetzen. Bei leerem Ergebnis `Kunde` verwenden.
13. Die Datei atomar im gewählten Ziel speichern. Beim Abbruch des Dialogs oder bei Fehlern keine unvollständige Datei hinterlassen.
14. Nach erfolgreichem Speichern das Passwortfeld leeren und Lizenznummer, Laufzeit, Zielpfad und Fingerabdruck anzeigen.
15. GUI, Kommandozeilenweg, Signaturprüfung, Kundenkompatibilität und Negativfälle automatisiert testen.
16. Beim Build `console=False`, eine Onedir-Ausgabe und den Namen `Lizenzgenerator` verwenden. Den privaten Schlüssel und Passwortdateien ausdrücklich vom Build ausschließen.

## Entscheidungsregeln

- Ausschließlich Ed25519 verwenden; keine austauschbaren oder schwächeren Signaturalgorithmen zulassen.
- Bestehende Produktkennung, Schema-Version, Feldnamen, PC-Code-Regeln, Signaturkodierung und JSON-Kanonisierung als Kompatibilitätsvertrag behandeln.
- Das produktive Schlüsselpaar niemals automatisch neu erzeugen oder überschreiben.
- Bei fehlendem Schlüssel darf die GUI starten, aber keine Lizenz erzeugen.
- `valid_until` auf `null` setzen, wenn die Lizenz unbefristet ist.
- Speichern erst nach erfolgreicher vollständiger Validierung und Signatur zulassen.
- Nur den öffentlichen Prüfschlüssel in Kundenanwendung oder Kunden-Build aufnehmen.
- Bei Unterschieden zwischen Generator und Kundenprüfung zuerst den bestehenden Kompatibilitätsvertrag untersuchen; keine Seite still ändern.

## Fehlerbehandlung

- Fehler auf Deutsch, verständlich und ohne Schlüsselmaterial oder Passwort ausgeben.
- Falsches Passwort und nicht lesbare Schlüsseldatei ohne interne Kryptografiedetails melden.
- Falschen Schlüsseltyp ausdrücklich als nicht zulässigen Ed25519-Lizenzschlüssel ablehnen.
- Ungültige PC-Codes nach Länge und Zeichensatz unterscheiden.
- Abgebrochene Dialoge ohne Dateiänderung behandeln und Formularwerte erhalten.
- Bei Schreibfehlern temporäre Dateien entfernen und vorhandene Zieldateien unverändert lassen.
- Bei Schlüsselverlust oder Kompromittierungsverdacht Arbeit stoppen und eine kontrollierte Schlüsselrotation eskalieren.

## Qualitätskriterien

- Unbefristete und befristete Lizenzen werden korrekt erzeugt und von der Kundenanwendung akzeptiert.
- Manipulierte Daten, fehlende Signaturen, falsches Produkt, falsches Schema und fremde PC-Codes werden abgelehnt.
- Lizenznummern sind eindeutig; Zeitstempel verwenden UTC und ISO 8601.
- PC-Codes werden unabhängig von Kleinbuchstaben, Leerzeichen und zusätzlichen Bindestrichen identisch normalisiert.
- Passwortfeld wird nach erfolgreichem Speichern geleert.
- Logs, Meldungen, Tests und Build-Ausgaben enthalten kein Passwort und kein privates Schlüsselmaterial.
- Atomisches Speichern verhindert unvollständige oder teilweise überschriebene Lizenzdateien.
- Der Onedir-Build startet ohne Konsole und enthält alle Laufzeitdateien, aber keine Geheimnisse.

## Sicherheits- und Einschränkungsregeln

- Den Lizenzgenerator, seinen `_internal`-Ordner, private Schlüssel und Passwortdateien niemals an Kunden weitergeben.
- Produktive private Schlüssel niemals lesen, kopieren, anzeigen, protokollieren, testen, committen oder in Builds aufnehmen.
- Test- und Produktivschlüssel strikt trennen; Passwörter und Schlüssel getrennt, verschlüsselt und zugriffsbeschränkt lagern.
- Keine rohen Hardwarekennungen speichern oder anzeigen; nur den übermittelten PC-Code verwenden.
- Keine Netzwerkzugriffe ergänzen.
- Keine Lizenz für einen anderen als den ausdrücklich angegebenen PC-Code erzeugen.
- Bei Kompromittierung keine improvisierte Reparatur durchführen: neues Schlüsselpaar, aktualisierte Kundenanwendung und Ersatz betroffener Lizenzen planen.

## Beispiele

Implementierungsauftrag:

```text
Implementiere den PySide6-Lizenzgenerator im Zielrepository. Erhalte Produktkennung,
Schema 2, PC-Code-Normalisierung und kanonische Ed25519-Signatur unverändert.
Verwende ausschließlich Testschlüssel und ergänze Kompatibilitätstests.
```

Review-Auftrag:

```text
Prüfe den vorhandenen Lizenzgenerator auf Schlüssel-Leaks, nicht atomare Schreibvorgänge,
abweichende JSON-Kanonisierung und unvollständige Negativtests.
```

## Bekannte Grenzen

- Der Skill verwaltet keine Schlüssel-Infrastruktur und ersetzt kein Hardware Security Module oder organisatorisches Berechtigungskonzept.
- Er automatisiert keine reale Lizenzverteilung an Kunden.
- Die Kompatibilitätswerte sind auf das beschriebene Produkt und Schema zugeschnitten; eine Übertragung auf andere Produkte erfordert einen ausdrücklich neuen Vertrag.
- Plattformübergreifende Builds außerhalb von Windows sind nicht Bestandteil des definierten Zielbilds.

## Abhängigkeiten

- Python 3.12 oder neuer.
- `PySide6` für die Oberfläche.
- `cryptography` für Ed25519 und PEM-Verarbeitung.
- `pytest` für automatisierte Tests.
- `PyInstaller` für den Windows-Onedir-Build.
