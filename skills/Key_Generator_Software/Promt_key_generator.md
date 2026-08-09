# Lizenzgenerator – vollständige technische Spezifikation

Dieses Dokument beschreibt ausschließlich den grafischen `key_generator` beziehungsweise das Eigentümerwerkzeug **Lizenzgenerator** der Anwendung „Transponderverwaltung“.

Der Lizenzgenerator ist ein internes Werkzeug des Softwareanbieters. Er erzeugt digital signierte `.tvliz`-Lizenzdateien, die von der Kundenanwendung offline geprüft werden. Er programmiert keine SimonsVoss-Komponenten und verwaltet keine Kunden-, Mitarbeiter- oder Transponderdaten.

## 1. Vertraulichkeit und Sicherheitsgrenzen

Der Lizenzgenerator und der private Signaturschlüssel dürfen niemals an Kunden weitergegeben werden.

Der private Schlüssel darf niemals:

- in die Kundenanwendung kopiert werden,
- in die Kunden-EXE eingebettet werden,
- im Repository veröffentlicht werden,
- in `dist`, `release` oder einem Kundenordner liegen,
- per E-Mail an Kunden versendet werden,
- in Logs, Diagnosepaketen oder Fehlermeldungen erscheinen.

Die Kundenanwendung enthält ausschließlich den öffentlichen Prüfschlüssel. Aus dem öffentlichen Schlüssel darf der private Schlüssel nicht ableitbar sein.

Wer privaten Schlüssel und Schlüsselpasswort besitzt, kann gültige Lizenzen ausstellen. Beide Informationen müssen daher getrennt, verschlüsselt und mit restriktiven Zugriffsrechten gesichert werden.

Bei Verlust des produktiven privaten Schlüssels können keine kompatiblen Lizenzen für bestehende Programmstände mehr ausgestellt werden. Bei einer Kompromittierung muss ein neues Schlüsselpaar erzeugt, die Kundenanwendung mit dem neuen öffentlichen Schlüssel gebaut und jede betroffene Kundenlizenz ersetzt werden.

## 2. Speicherorte

Typische Speicherorte im Projekt:

```text
Kunden-Setup:
release\Transponderverwaltung_Setup_1.4.0.exe

Eigentümerwerkzeug:
owner-tools\Lizenzgenerator\Lizenzgenerator.exe

Privater Signaturschlüssel:
license-authority\private_key.pem

Schlüsselpasswort:
license-authority\private_key.password.txt
```

Der vollständige Ordner `owner-tools\Lizenzgenerator` muss erhalten bleiben. Die EXE benötigt den zugehörigen `_internal`-Ordner.

Das initiale produktive Schlüsselpaar darf nicht versehentlich neu erzeugt oder überschrieben werden. Ein neues Schlüsselpaar würde bestehende Programmstände und bereits ausgelieferte Lizenzen inkompatibel machen.

## 3. Technologievorgaben

Der Generator verwendet:

- Python 3.12 oder neuer,
- PySide6 für die grafische Oberfläche,
- `cryptography` für Ed25519-Signaturen,
- JSON als Lizenzdateiformat,
- PEM für Schlüsseldateien,
- UTF-8 für Textdateien,
- Windows als Zielplattform,
- PyInstaller für die eigenständige Onedir-Anwendung.

Die Anwendung startet ohne sichtbare Konsole.

## 4. Kryptografie

Es darf ausschließlich **Ed25519** verwendet werden.

Der private Schlüssel wird als verschlüsselter PKCS8-PEM-Schlüssel gespeichert. Das Passwort muss mindestens 12 Zeichen lang sein. Beim Laden ist ausschließlich ein Objekt vom Typ `Ed25519PrivateKey` zulässig.

Der öffentliche Schlüssel wird als PEM im Format `SubjectPublicKeyInfo` gespeichert.

Das Schlüsselpasswort darf nicht dauerhaft im Eingabefeld verbleiben. Nach erfolgreicher Lizenzerstellung und erfolgreichem Speichern wird das Passwortfeld geleert.

## 5. Unveränderliche Kompatibilitätswerte

Diese Werte dürfen nicht verändert werden:

```python
PRODUCT_ID = "de.transponderverwaltung.desktop"
LICENSE_SCHEMA_VERSION = 2
LICENSE_FILENAME = "license.tvliz"
```

Auch die Feldnamen, die PC-Code-Normalisierung, die Signaturdarstellung und die kanonische JSON-Darstellung sind Teil des Kompatibilitätsvertrags.

## 6. Lizenzdateiformat

Eine Lizenz wird als UTF-8-JSON mit der Endung `.tvliz` gespeichert:

```json
{
  "customer": "Beispiel GmbH",
  "edition": "Vollversion",
  "issuer_key_fingerprint": "...",
  "issued_at": "2026-08-09T12:34:56+00:00",
  "license_id": "TVL-...",
  "machine_id": "PC-XXXXX-XXXXX-XXXXX-XXXXX-XXXXX-X",
  "product": "de.transponderverwaltung.desktop",
  "schema_version": 2,
  "signature": "...",
  "valid_from": "2026-08-09",
  "valid_until": null
}
```

Felder:

- `schema_version`: immer `2`.
- `product`: immer `de.transponderverwaltung.desktop`.
- `license_id`: eindeutige Lizenznummer mit dem Präfix `TVL-`.
- `customer`: rechtlich vorgesehener Name des Lizenznehmers.
- `machine_id`: normalisierter PC-Code des Kunden.
- `issued_at`: Ausstellungszeitpunkt in UTC als ISO-8601-Zeitstempel.
- `valid_from`: Beginn der Lizenz als ISO-Datum.
- `valid_until`: Ablaufdatum als ISO-Datum oder `null` bei unbefristeter Lizenz.
- `edition`: standardmäßig `Vollversion`, aber bearbeitbar.
- `issuer_key_fingerprint`: SHA-256-Fingerabdruck des verwendeten öffentlichen Ed25519-Schlüssels.
- `signature`: URL-sichere Base64-Ed25519-Signatur ohne unnötige Padding-Zeichen.

## 7. Signatur und kanonische Darstellung

Signiert werden alle Lizenzdaten ohne das Feld `signature`.

Die zu signierenden Daten müssen exakt so kanonisiert werden:

```python
canonical_payload = json.dumps(
    payload,
    ensure_ascii=False,
    sort_keys=True,
    separators=(",", ":"),
).encode("utf-8")
```

Danach wird signiert:

```python
signature = private_key.sign(canonical_payload)
```

Die Signatur wird gespeichert als:

```python
base64.urlsafe_b64encode(signature).decode("ascii").rstrip("=")
```

Erst danach wird das Feld `signature` in das Dokument aufgenommen. Die Datei wird lesbar formatiert geschrieben:

```python
json.dumps(
    document,
    ensure_ascii=False,
    indent=2,
    sort_keys=True,
) + "\n"
```

## 8. PC-Code

Der PC-Code hat das Format:

```text
PC-XXXXX-XXXXX-XXXXX-XXXXX-XXXXX-X
```

Nach dem Präfix `PC` enthält er 26 Codezeichen. Zulässig sind ausschließlich die Zeichen `A-Z` und `2-7`.

Der Generator muss den eingegebenen Code:

1. an den Rändern trimmen,
2. in Großbuchstaben umwandeln,
3. Bindestriche, Leerzeichen und sonstige Formatierungszeichen entfernen,
4. ein vorhandenes `PC`-Präfix berücksichtigen,
5. auf exakt 26 Codezeichen prüfen,
6. auf ungültige Zeichen prüfen,
7. wieder im Standardformat speichern.

Eine Lizenz darf ausschließlich für den vom Kunden übermittelten PC-Code erstellt werden. Eine rohe Windows-Hardwarekennung darf weder gespeichert noch angezeigt werden.

## 9. Benutzeroberfläche

Fenstertitel:

```text
Lizenzgenerator – Eigentümerwerkzeug
```

Mindestbreite: `690` Pixel.

Die Oberfläche enthält die Überschrift:

```text
Signierte Lizenz erstellen
```

Zusätzlich wird eine deutlich sichtbare Sicherheitswarnung angezeigt:

```text
Dieses Werkzeug und der private Schlüssel dürfen niemals an Kunden
weitergegeben oder in die Kundeninstallation kopiert werden.
```

### Eingabefelder

#### Privater Schlüssel *

- `QLineEdit`
- automatischer Standardpfad
- Button `Auswählen …`
- Dateifilter `PEM-Schlüssel (*.pem);;Alle Dateien (*)`

#### Schlüsselpasswort *

- `QLineEdit`
- Passwortmodus
- Platzhalter `Passwort des privaten Schlüssels`

#### Lizenznehmer *

- `QLineEdit`
- Platzhalter `Beispiel GmbH`

#### PC-Code *

- `QLineEdit`
- Platzhalter `PC-XXXXX-XXXXX-XXXXX-XXXXX-XXXXX-X`

#### Gültig ab

- `QDateEdit`
- Standardwert aktuelles Datum
- Kalender-Popup
- Format `dd.MM.yyyy`

#### Laufzeit

- Checkbox `Zeitlich unbegrenzt`
- standardmäßig aktiviert
- Enddatum als `QDateEdit`
- Standardwert aktuelles Datum plus ein Jahr
- Enddatum bei unbefristeter Lizenz deaktiviert

#### Edition

- `QLineEdit`
- Standardwert `Vollversion`

### Hauptaktion

Die Standardschaltfläche lautet:

```text
Lizenzdatei erstellen …
```

## 10. Standardpfad des privaten Schlüssels

Bei Ausführung als PyInstaller-EXE werden diese Pfade in dieser Reihenfolge geprüft:

```text
Verzeichnis_der_EXE\private_key.pem
Verzeichnis_der_EXE\..\license-authority\private_key.pem
Verzeichnis_der_EXE\..\..\license-authority\private_key.pem
```

Bei direkter Python-Ausführung ist der Standardpfad:

```text
Projektverzeichnis\license-authority\private_key.pem
```

Der gefundene Pfad wird automatisch im Eingabefeld angezeigt. Fehlt die Datei, darf die Anwendung starten, muss aber beim Erstellen eine verständliche Fehlermeldung anzeigen.

## 11. Ablauf der Lizenzerstellung

Beim Klick auf `Lizenzdatei erstellen …`:

1. Prüfe, dass Passwort und Lizenznehmer nicht leer sind.
2. Lade den privaten PEM-Schlüssel.
3. Prüfe Passwort und Schlüsseltyp.
4. Normalisiere und validiere den PC-Code.
5. Ermittle Startdatum und gegebenenfalls Enddatum.
6. Prüfe, dass das Enddatum nicht vor dem Startdatum liegt.
7. Erzeuge eine eindeutige Lizenznummer.
8. Erzeuge den UTC-Ausstellungszeitpunkt.
9. Berechne den öffentlichen Schlüssel-Fingerabdruck.
10. Erzeuge das Payload.
11. Signiere das kanonische Payload mit Ed25519.
12. Ergänze das Feld `signature`.
13. Öffne den Speichern-Dialog.
14. Schlage `Lizenz_<Kunde>_<YYYY-MM-DD>.tvliz` als Dateinamen vor.
15. Ergänze `.tvliz`, falls die Endung fehlt.
16. Schreibe die Datei atomar.
17. Leere das Passwortfeld.
18. Zeige Lizenznummer, Laufzeit, Zielpfad und Fingerabdruck an.

Wird der Speichern-Dialog abgebrochen, darf keine Datei geschrieben werden. Die Formularwerte bleiben erhalten.

## 12. Dateinamen

Für den vorgeschlagenen Dateinamen dürfen Buchstaben, Ziffern, deutsche Umlaute, `ß`, Unterstrich und Bindestrich erhalten bleiben. Andere Zeichen werden durch `_` ersetzt.

Beispiel:

```text
Lizenz_Beispiel_GmbH_2026-08-09.tvliz
```

Wenn nach der Bereinigung kein Name übrig bleibt, wird `Kunde` verwendet.

## 13. Erfolgsmeldung

Beispiel für eine unbefristete Lizenz:

```text
Die Lizenz wurde erfolgreich erstellt:

<Pfad zur Lizenzdatei>

Lizenznummer: <Lizenznummer>
Laufzeit: zeitlich unbegrenzt
Prüfschlüssel: <Fingerabdruck>
```

Bei einer befristeten Lizenz wird beispielsweise angezeigt:

```text
Laufzeit: bis 2027-12-31
```

## 14. Fehlermeldungen

Fehlermeldungen müssen verständlich und auf Deutsch sein. Das Passwort und private Schlüsselmaterial dürfen niemals in ihnen erscheinen.

Beispiele:

- `Bitte füllen Sie alle Pflichtfelder aus.`
- `Der Lizenznehmer darf nicht leer sein.`
- `Der PC-Code muss 26 Codezeichen enthalten.`
- `Der PC-Code enthält ungültige Zeichen.`
- `Das Gültigkeitsende liegt vor dem Gültigkeitsbeginn.`
- `Der private Schlüssel konnte nicht geöffnet werden. Bitte prüfen Sie Datei und Passwort.`
- `Die Datei enthält keinen Ed25519-Lizenzschlüssel.`
- `Die Lizenz konnte nicht gespeichert werden.`

Bei einem Fehler darf keine unvollständige Lizenzdatei entstehen. Formularwerte bleiben erhalten.

## 15. Trennung von der Kundenanwendung

Der Generator:

- öffnet keine Datenbank,
- lädt keine Mitarbeiter- oder Transponderdaten,
- importiert keine Kundenlizenz,
- benötigt keine Onlineverbindung,
- prüft ausschließlich den privaten Ausgabeschlüssel,
- erstellt und signiert ausschließlich `.tvliz`-Dateien.

Die Kundenanwendung enthält nur den öffentlichen Schlüssel und prüft die Lizenz offline auf Produkt, Signatur, PC-Code und Gültigkeitszeitraum.

## 16. PyInstaller-Build

Der Einstiegspunkt ist:

```text
tools/license_generator.py
```

Die PyInstaller-Spezifikation muss:

- `src` als `pathex` verwenden,
- `cryptography.hazmat.primitives.asymmetric.ed25519` als Hidden Import berücksichtigen,
- `console=False` verwenden,
- die EXE `Lizenzgenerator` nennen,
- eine Onedir-Ausgabe erzeugen,
- den privaten Schlüssel nicht in die Ausgabe kopieren.

Erwartete Ausgabe:

```text
owner-tools\Lizenzgenerator\Lizenzgenerator.exe
owner-tools\Lizenzgenerator\_internal\...
```

## 17. Kommandozeilenalternative

Alternativ kann eine Lizenz aus dem Projektordner erstellt werden:

```powershell
.\.venv\Scripts\python.exe tools\license_admin.py issue `
  --private-key license-authority\private_key.pem `
  --password-file license-authority\private_key.password.txt `
  --customer "Beispiel GmbH" `
  --machine-id "PC-XXXXX-XXXXX-XXXXX-XXXXX-XXXXX-X" `
  --valid-until "2027-12-31" `
  --output issued-licenses\Beispiel_GmbH.tvliz
```

Eine unbefristete Lizenz wird ohne `--valid-until` erstellt.

## 18. Tests

Mindestens folgende Fälle müssen automatisiert getestet werden:

1. Erstellung einer unbefristeten Lizenz.
2. Erstellung einer befristeten Lizenz.
3. Falsches Schlüsselpasswort.
4. Fehlende Schlüsseldatei.
5. Ungültige PEM-Datei.
6. Falscher Schlüsseltyp.
7. Leerer Lizenznehmer.
8. Leerer PC-Code.
9. Ungültiger PC-Code.
10. PC-Code mit Kleinbuchstaben.
11. PC-Code mit Leerzeichen oder zusätzlichen Bindestrichen.
12. Enddatum vor Startdatum.
13. Eindeutige Lizenznummer.
14. Erfolgreiche Ed25519-Signatur.
15. Ablehnung manipulierter Lizenzdaten.
16. Ablehnung fehlender Signatur.
17. Ablehnung falscher Produktkennung.
18. Ablehnung falscher Schema-Version.
19. Korrekte `.tvliz`-Dateiendung.
20. Atomisches Speichern.
21. Leeren des Passwortfeldes nach erfolgreicher Erstellung.
22. Keine Passwortausgabe in Fehlern oder Logs.
23. Akzeptanz der erzeugten Lizenz durch die Kundenanwendung.
24. Ablehnung einer Lizenz für einen anderen PC-Code.

## 19. Sicherheits- und Betriebscheckliste

Vor jeder Weitergabe:

- Ist der richtige produktive private Schlüssel ausgewählt?
- Wurde das richtige Schlüsselpasswort verwendet?
- Wurde der PC-Code exakt aus der Kundenanforderung übernommen?
- Ist der Lizenznehmer rechtlich korrekt geschrieben?
- Stimmen Start- und Enddatum?
- Wurde die erzeugte `.tvliz`-Datei testweise geprüft?
- Wird ausschließlich die `.tvliz`-Datei an den Kunden gesendet?
- Bleiben EXE, `_internal`, privater Schlüssel und Passwort beim Anbieter?

An Kunden darf ausschließlich die fertige `.tvliz`-Datei übermittelt werden.
