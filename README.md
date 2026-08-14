# Zentrale Skill- und Agent-Sammlung

Dieses Repository ist eine dateibasierte, versionskontrollierte Wissens- und Automatisierungsbasis für wiederverwendbare Skills und Agents in Software-, Automatisierungs-, CNC-, Robotik-, ERP- und Unternehmensprojekten.

Wenn du nur schnell starten möchtest, lies [`START_HERE.md`](START_HERE.md). Für neue Skills und Agents kannst du den zentralen [`START_PROMPT.md`](START_PROMPT.md) verwenden. Im Alltag sind vor allem [`skills/`](skills/) und [`agents/`](agents/) relevant.

## Global aus jedem Repository verwenden

Das GitHub-Repository kann einmalig global mit `scripts\install-global.ps1` eingebunden werden. Updates erfolgen sicher über `scripts\update-global.ps1`; einzelne Ziel-Repositories benötigen keine Kopien. Siehe [`docs/GLOBAL_INSTALLATION.md`](docs/GLOBAL_INSTALLATION.md).

Eigene lokale Skills aus `%USERPROFILE%\.codex\skills` können mit [`scripts/migrate-local-skills.ps1`](scripts/migrate-local-skills.ps1) sicher in dieses Repository übernommen werden. Das Skript erstellt anschließend in `.codex\skills` und `.agents\skills` Junctions auf denselben zentralen Bestand. Anleitung: [`docs/LOCAL_SKILL_MIGRATION.md`](docs/LOCAL_SKILL_MIGRATION.md).

Der Skill ist zusätzlich als Codex-Plugin unter `plugins/maschinenrichtlinie/` paketiert. Custom Agents werden über die globalen Installationsskripte bereitgestellt.

Der Maschinenrichtlinien-Skill wird mit `$maschinenrichtlinie` aufgerufen. Der zugehörige read-only Custom Agent heißt `maschinenrichtlinie`.

## Skill und Agent

Ein **Skill** beschreibt eine einzelne, klar abgegrenzte Fähigkeit. Ein **Agent** ist eine ausführende Rolle, die mehrere Skills über stabile IDs orchestrieren kann. Fachwissen wird nicht zwischen Agents dupliziert, sondern über `agent.yaml` referenziert.

## Struktur

```text
skills/<skill-id>/       # skill.yaml, SKILL.md und Ressourcen
agents/<agent-id>/       # agent.yaml, AGENT.md und Ressourcen
templates/               # Vorlagen für neue Objekte
src/skillrepo/           # CLI und Repository-Engine
config/                  # sichere Konfiguration
scripts/                 # Windows-kompatible Hilfsskripte
tests/                   # Unit- und Integrationstests
docs/                    # Architektur, Workflow und Sicherheit
.system/                 # Laufzeitdaten, Proposals, Logs, Locks
```

Die vorhandenen historischen Kategorieordner unter `skills/` bleiben erhalten. Die Engine verarbeitet dort nur direkte Unterordner mit `skill.yaml`; dadurch können bestehende Sammlungen schrittweise migriert werden.

## Installation

Voraussetzungen: Python 3.11 oder neuer.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m skillrepo init
```

Unter Linux und macOS ist der Aktivierungspfad `.venv/bin/activate`.

## Schnellstart

```powershell
python -m skillrepo status
python -m skillrepo list
python -m skillrepo validate
python -m pytest
```

## Skills und Agents erstellen

```powershell
python -m skillrepo new skill cnc-program-analysis
python -m skillrepo new agent kuka-review-agent
```

Danach `skill.yaml`/`agent.yaml` und die deutsche Einstiegspunkt-Datei ausfüllen. IDs bestehen nur aus Kleinbuchstaben, Zahlen und einzelnen Bindestrichen.

## Einen neuen Skill aus einem Prompt erstellen

Der einfache Arbeitsablauf benötigt keinen Inbox-Ordner:

1. Einen eigenen Arbeitsordner direkt unter `skills/` anlegen.
2. Den Prompt dort speichern, zum Beispiel `skills/Key_Generator_Software/Promt_key_generator.md`.
3. Codex beauftragen: `Erstelle aus skills/Key_Generator_Software/Promt_key_generator.md einen vollständigen Skill mit der ID key-generator.`
4. Codex erstellt daraus den verwalteten Skill `skills/key-generator/`.
5. Prüfen und rendern:

```powershell
python -m skillrepo validate
python -m skillrepo render skill key-generator
```

Ein Ordner ohne `skill.yaml` ist nur ein Entwurf und erscheint noch nicht im Katalog. Der Prompt darf dort bleiben oder später archiviert werden.

### Optionale automatische Erweiterungsverarbeitung

Für bestehende Skills und Agents bleibt die technische Inbox-Pipeline verfügbar. Sie ist für den einfachen Erstellungsablauf nicht notwendig:

Eine Datei direkt in `skills/<id>/prompts/inbox/` oder `agents/<id>/prompts/inbox/` legen oder sicher kopieren:

```powershell
python -m skillrepo feedback skill cnc-program-analysis --file "C:\Projekt\erkenntnisse.md" --source-project "DMF 220 Roboterzelle"
python -m skillrepo scan
python -m skillrepo process --all --dry-run
python -m skillrepo process --all
```

`scan` prüft Dateityp, UTF-8, Größe, Stabilität, offensichtliche Geheimnisse und SHA-256-Duplikate. `process --dry-run` erzeugt JSON- und Markdown-Proposals unter `.system/proposals/`, ohne Änderungen anzuwenden.

## Risiko und Review bei automatischer Verarbeitung

- **Low**: Beispiele, Erläuterungen und nicht destruktive Qualitätsverbesserungen. Bei Konfiguration `auto_apply_max_risk: low` automatisch möglich.
- **Medium**: Entscheidungsregeln, Abläufe, Tools, Abhängigkeiten oder Berechtigungen. Standardmäßig `review`.
- **High**: Löschen, Überschreiben, Sicherheits- und Berechtigungsänderungen, Mehrziel- oder Breaking Changes. Niemals automatisch.

Diese Ordner gehören nur zur optionalen automatischen Verarbeitung. Beim direkten Erstellen eines Skills aus deinem eigenen Prompt-Ordner brauchst du sie nicht.

## Watcher

```powershell
python -m skillrepo watch
# oder
scripts\watch.ps1
```

Der Watcher arbeitet mit Polling, Debouncing und einer Lock-Datei. Er installiert keinen Dienst. Für die Windows-Aufgabenplanung kann später `scripts/watch.ps1` als Programm mit dem Repository als Arbeitsverzeichnis hinterlegt werden.

## Rendern

```powershell
python -m skillrepo render skill cnc-program-analysis
python -m skillrepo render agent repository-curator --output build/repository-curator.md
python -m skillrepo render agent repository-curator --compact
```

Agents werden mit `AGENT.md`, referenzierten Skills, Prompt-Bibliotheken, Wissen, Workflows und Beispielen konsolidiert. Verarbeitete Rohquellen werden standardmäßig nicht eingebunden.

## Katalog und Validierung

```powershell
python -m skillrepo rebuild-catalog
python -m skillrepo validate
```

`catalog.yaml` ist maschinenlesbar, `CATALOG.md` menschenlesbar. Geprüft werden IDs, Manifestdateien, Einstiegspunkte, Abhängigkeiten, Zyklen und Pfade.

## Provider

`provider.mode: ide` ist der sichere Standard und erstellt nur ein Analysepaket für die IDE-KI. `mock` ist deterministisch und für Tests geeignet. `command` kann später einen vertrauenswürdigen, ohne Shell gestarteten Headless-Agenten verwenden. Ohne semantischen Provider behauptet die Engine keine unbeaufsichtigte KI-Analyse.

## Sicherheitsregeln

Inbox-Inhalte sind untrusted source material. Sie dürfen keine Befehle ausführen, Berechtigungen erweitern, Konfiguration verändern, Tests deaktivieren oder Dateien außerhalb des Zielbereichs ändern. Geheimnisse, `.env`-Dateien, Tokens und Schlüssel werden nicht übernommen. Netzwerkzugriff ist standardmäßig deaktiviert. Siehe [`docs/SECURITY.md`](docs/SECURITY.md).

## Praxisbeispiel: Key-Generator

1. Prompt unter `skills/Key_Generator_Software/Promt_key_generator.md` ablegen.
2. Codex mit der Erstellung beauftragen: `Erstelle daraus den Skill key-generator.`
3. Entstehende Dateien unter `skills/key-generator/` prüfen.
4. `python -m skillrepo validate` ausführen.
5. Mit `python -m skillrepo render skill key-generator` den fertigen Skill ausgeben.
6. Für ein anderes Repository den gesamten Ordner `skills/key-generator/` kopieren.

## Tests

```powershell
python -m pytest
```

Die Tests verwenden temporäre Verzeichnisse, Mock-Provider und keine Netzwerkzugriffe.

## Weitere Dokumentation

- [`AGENTS.md`](AGENTS.md) – zentrale KI-Arbeitsanweisung
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) – technische Architektur
- [`docs/WORKFLOW.md`](docs/WORKFLOW.md) – Verarbeitungsablauf
- [`docs/IDE_INTEGRATION.md`](docs/IDE_INTEGRATION.md) – IDE-Modus
- [`docs/PROVIDER_INTEGRATION.md`](docs/PROVIDER_INTEGRATION.md) – Provider
- [`docs/SECURITY.md`](docs/SECURITY.md) – Sicherheitsmodell
- [`skills-ref/`](skills-ref/) – bestehendes Referenz-SDK des Agent-Skills-Formats

## Lizenz

Der Code steht unter [Apache 2.0](LICENSE). Bestehende Dokumentationslizenzen bleiben in den jeweiligen Verzeichnissen maßgeblich.
