# Persönliche Skill-Sammlung

Dieser Ordner enthält portable Skills. Jeder Unterordner unter einer Kategorie ist ein eigenständiger Skill und kann vollständig in ein anderes Repository kopiert werden.

## Struktur

```text
skills/
├── development/     # Programmierung, Code-Reviews, Tests
├── documents/       # Dokumente, PDFs, Präsentationen
├── data/            # Tabellen, Datenanalyse, Datenbanken
├── research/        # Recherche, Quellenarbeit, Auswertung
├── automation/      # Wiederkehrende Abläufe und Skripte
├── integrations/    # APIs, SaaS- und Tool-Integrationen
├── operations/      # Deployment, Infrastruktur, Monitoring
└── creative/        # Bilder, Texte und andere kreative Workflows
```

Ein Skill liegt immer in einem eigenen Ordner:

```text
skills/<kategorie>/<skill-name>/
├── SKILL.md          # Pflicht: Metadaten und Arbeitsanweisungen
├── agents/           # Optional: UI-Metadaten, z. B. openai.yaml
├── scripts/          # Optional: ausführbare Hilfsskripte
├── references/       # Optional: ausführliche, bedarfsgeladene Referenzen
└── assets/           # Optional: Vorlagen und andere Ausgabedateien
```

Nur `SKILL.md` ist erforderlich. Die Skill-Datei sollte schlank bleiben; ausführliche Details gehören nach `references/`, wiederverwendbare Logik nach `scripts/` und kopierbare Dateien nach `assets/`.

## Einen Skill erstellen

1. `templates/skill/` vollständig kopieren und den Ordner nach `skill-name` umbenennen.
2. Den neuen Skill in die passende Kategorie unter `skills/` verschieben.
3. In `SKILL.md` mindestens `name`, `description` und die konkreten Arbeitsanweisungen ausfüllen.
4. Den Skill mit `skills-ref validate skills/<kategorie>/<skill-name>` prüfen.

Skill-Namen verwenden nur Kleinbuchstaben, Ziffern und Bindestriche, zum Beispiel `review-api-design`.

## Skills erweitern

Neue Erweiterungsprompts kommen nach [`prompts/pending/`](../prompts/pending/). Verwende das Format aus [`prompts/_template.md`](../prompts/_template.md) und benenne die Datei nach folgendem Muster:

```text
<skill-name>--YYYY-MM-DD--<kurzer-slug>.md
```

Bei der Bearbeitung wird der Prompt in den betroffenen Skill eingearbeitet, der Skill erneut validiert und der erledigte Prompt nach `prompts/applied/` verschoben. So bleiben offene Wünsche sichtbar und bereits umgesetzte Erweiterungen nachvollziehbar.

## Portabilität

Zum Einsatz in einem anderen Repository den gesamten Skill-Ordner kopieren, nicht nur `SKILL.md`. Verweise innerhalb des Skills müssen relativ zum Skill-Ordner sein. Kategorien, diese Sammlung und der Prompt-Posteingang sind Verwaltungsstruktur und müssen nicht mitkopiert werden.
