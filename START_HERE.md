# Hier starten

## Global aus GitHub installieren

```powershell
.\scripts\install-global.ps1
```

Danach ist `$maschinenrichtlinie` aus jedem Repository verfügbar; der zugehörige Custom Agent heißt `maschinenrichtlinie`. Details: [`docs/GLOBAL_INSTALLATION.md`](docs/GLOBAL_INSTALLATION.md).

Für die tägliche Arbeit brauchst du im Wesentlichen nur diese beiden Ordner:

```text
skills/    # alle Skills
agents/    # alle Agents
```

## Einen Skill aus einem Prompt anlegen

Verwende für den vollständigen Ablauf den [START_PROMPT.md](START_PROMPT.md). Dort musst du nur den Quellordner und die Skill-ID einsetzen.

Du kannst selbst einen beliebig benannten Arbeitsordner unter `skills/` anlegen und dort deinen Prompt speichern:

```text
skills/Key_Generator_Software/Promt_key_generator.md
```

Dann Codex mit folgendem Auftrag starten:

```text
Erstelle aus skills/Key_Generator_Software/Promt_key_generator.md
einen vollständigen Skill mit der ID key-generator.
```

Codex erstellt daraus den eigentlichen verwalteten Skill:

```text
skills/key-generator/
├── skill.yaml
├── SKILL.md
└── CHANGELOG.md
```

Danach prüfen:

```powershell
python -m skillrepo validate
python -m skillrepo render skill key-generator
```

## Einen Agent anlegen

```powershell
python -m skillrepo new agent repository-curator-2
```

## Was muss ich wirklich bearbeiten?

| Bereich | Bedeutung |
|---|---|
| `skills/<id>/SKILL.md` | Arbeitsanweisungen des fertigen Skills |
| `skills/<id>/skill.yaml` | Metadaten, Version und Status |
| `agents/<id>/AGENT.md` | Arbeitsablauf des Agents |
| `agents/<id>/agent.yaml` | Metadaten und verwendete Skills |

Ein Ordner unter `skills/`, der nur einen Prompt enthält, ist zunächst ein Entwurfsordner und wird noch nicht im Katalog angezeigt. Alles andere ist technische Unterstützung. Für einen portablen Skill kopierst du später den fertigen Ordner `skills/<id>/` in das Zielrepository.
