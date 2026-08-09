# Skill-Sammlung

Dieser Ordner enthält portable Skills. Ein Prompt darf zunächst in einem eigenen Entwurfsordner liegen. Als fertiger, verwalteter Skill gilt ein direkter Unterordner mit `skill.yaml` und `SKILL.md`.

## Struktur

```text
skills/
├── <skill-id>/        # Fertiger Skill mit skill.yaml und SKILL.md
├── <entwurf>/         # Optionaler Ordner mit einem neuen Prompt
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

Für die zentrale Skillrepo-Engine ist zusätzlich `skill.yaml` das validierbare Manifest. Ein vollständiger, portabler Skill kann direkt als kompletter Ordner kopiert werden.

## Einen Skill erstellen

1. `templates/skill/` vollständig kopieren und den Ordner nach `skill-name` umbenennen.
2. Den neuen Skill in die passende Kategorie unter `skills/` verschieben.
3. In `SKILL.md` mindestens `name`, `description` und die konkreten Arbeitsanweisungen ausfüllen.
4. Den Skill mit `skills-ref validate skills/<kategorie>/<skill-name>` prüfen.

Skill-Namen verwenden nur Kleinbuchstaben, Ziffern und Bindestriche, zum Beispiel `review-api-design`.

## Skills erweitern

Für neue Skills kannst du direkt einen eigenen Entwurfsordner unter `skills/` anlegen und dort eine Prompt-Datei speichern. Für Erweiterungen bestehender, verwalteter Skills bleibt zusätzlich die technische Inbox-Verarbeitung verfügbar, ist aber nicht erforderlich.

Der Prompt darf beliebig heißen, zum Beispiel `prompt.md` oder `Promt_key_generator.md`. Bei der direkten Bearbeitung wird er in den fertigen Skill eingearbeitet. Danach kannst du den Entwurfsordner selbst archivieren oder behalten. Die technische Inbox-Verarbeitung ist nur für den optionalen automatischen Erweiterungsworkflow nötig.

## Portabilität

Zum Einsatz in einem anderen Repository den gesamten fertigen Skill-Ordner kopieren, nicht nur `SKILL.md`. Verweise innerhalb des Skills müssen relativ zum Skill-Ordner sein. Der Entwurfsordner, Kategorien, diese Sammlung und technische Inbox-Ordner müssen nicht mitkopiert werden.
