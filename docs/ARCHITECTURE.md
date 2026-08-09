# Architektur

## Ziel

Das Repository ist eine dateibasierte, Git-kompatible Wissensbasis. Skills und Agents bestehen aus einem Manifest, einer Einstiegspunkt-Datei und optionalen Ressourcen. Laufzeitdaten liegen unter `.system/`.

## Schichten

- `src/skillrepo/models.py`: serialisierbare Fachmodelle
- `config.py`: sichere Standardkonfiguration und Pfade
- `scanner.py`: Inbox-Erkennung, Stabilität, Hashing und Sicherheitsprüfung
- `providers/`: austauschbare Analyzer-Provider
- `proposals.py`: strukturierte Vorschläge und Berichte
- `updater.py`: gezielte Abschnittsänderungen, Backups und Rollback
- `validator.py`: Manifeste, Einstiegspunkte und Abhängigkeiten
- `catalog.py`: `catalog.yaml` und `CATALOG.md`
- `renderer.py`: konsolidierte Markdown-Ausgabe
- `watcher.py`: kontrollierter Polling-Watcher

## Datenfluss

```text
Inbox → Scanner → Analysepaket/Provider → Proposal → Risikoentscheidung
      → Auto-Apply oder Review → Validierung/Test → Version/Changelog/Katalog → Archiv
```

Der IDE-Provider erzeugt nur ein Analysepaket. Semantische KI-Verarbeitung ist ohne ausdrücklich konfigurierten Provider nicht automatisiert.
