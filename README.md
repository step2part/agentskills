# Zentrale Skill- und Agent-Sammlung

Dieses Repository ist eine dateibasierte, versionskontrollierte Wissens- und Automatisierungsbasis für wiederverwendbare Skills und Agents in Software-, Automatisierungs-, CNC-, Robotik-, ERP- und Unternehmensprojekten.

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

## Erkenntnisse verarbeiten

Eine Datei direkt in `skills/<id>/prompts/inbox/` oder `agents/<id>/prompts/inbox/` legen oder sicher kopieren:

```powershell
python -m skillrepo feedback skill cnc-program-analysis --file "C:\Projekt\erkenntnisse.md" --source-project "DMF 220 Roboterzelle"
python -m skillrepo scan
python -m skillrepo process --all --dry-run
python -m skillrepo process --all
```

`scan` prüft Dateityp, UTF-8, Größe, Stabilität, offensichtliche Geheimnisse und SHA-256-Duplikate. `process --dry-run` erzeugt JSON- und Markdown-Proposals unter `.system/proposals/`, ohne Änderungen anzuwenden.

## Risiko und Review

- **Low**: Beispiele, Erläuterungen und nicht destruktive Qualitätsverbesserungen. Bei Konfiguration `auto_apply_max_risk: low` automatisch möglich.
- **Medium**: Entscheidungsregeln, Abläufe, Tools, Abhängigkeiten oder Berechtigungen. Standardmäßig `review`.
- **High**: Löschen, Überschreiben, Sicherheits- und Berechtigungsänderungen, Mehrziel- oder Breaking Changes. Niemals automatisch.

Review-Eingaben liegen im jeweiligen `prompts/review/`, abgelehnte Eingaben in `prompts/rejected/`. Verarbeitete Eingaben werden zusammen mit Bericht, Proposal und Diff unter `prompts/processed/` archiviert.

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

## Praxisbeispiel

1. `python -m skillrepo new skill cnc-handshake-review` ausführen.
2. Eine Erkenntnis in `skills/cnc-handshake-review/prompts/inbox/` legen.
3. `python -m skillrepo scan` ausführen.
4. Mit `python -m skillrepo process --target cnc-handshake-review --dry-run` ein Proposal erzeugen.
5. Proposal prüfen und mit `python -m skillrepo process --target cnc-handshake-review` übernehmen.
6. Die betroffene `SKILL.md` wird abschnittsweise erweitert.
7. Version und `CHANGELOG.md` werden aktualisiert.
8. Die Eingabe wird unter `prompts/processed/` archiviert.
9. `catalog.yaml` und `CATALOG.md` werden neu erzeugt.
10. Mit `python -m skillrepo render skill cnc-handshake-review` den aktualisierten Skill ausgeben.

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
