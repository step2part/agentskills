# Lokale Codex-Skills zentralisieren

Das Skript `scripts/migrate-local-skills.ps1` uebernimmt eigene Skills aus
`%USERPROFILE%\.codex\skills` in die GitHub-Arbeitskopie und erstellt pro Skill
Junctions in beiden globalen Skill-Verzeichnissen:

- `%USERPROFILE%\.codex\skills`
- `%USERPROFILE%\.agents\skills`

Die eigentlichen Dateien liegen danach nur noch unter `agentskills\skills`.
Codex und andere kompatible Agents greifen ueber Verzeichnisverknuepfungen auf
denselben Bestand zu.

## Sicherheitsmodell

- Verwaltete Ordner wie `.system`, `oai`, `builtins`, `plugins`, `cache` und
  `remote-skills` werden nicht importiert.
- Importiert werden nur direkte Unterordner mit einer `SKILL.md`.
- Vorhandene abweichende Inhalte werden ohne `-Force` nicht veraendert.
- Mit `-Force` werden ersetzte Inhalte zuerst unter
  `%USERPROFILE%\.agents\skill-migration-backups\<Zeitstempel>` gesichert.
- Typische Schluessel-, Zertifikats- und Tokenmuster blockieren die Migration.
- Das Repository muss vor Beginn frei von lokalen Aenderungen sein.

Wichtig: `step2part/agentskills` ist ein oeffentliches Repository. Skills duerfen
keine Zugangsdaten, Kundendaten oder vertraulichen Projektdaten enthalten.

## Einmalige Ausfuehrung

```powershell
git clone https://github.com/step2part/agentskills.git C:\0_DEV\agentskills
Set-Location C:\0_DEV\agentskills

# Zuerst nur anzeigen, was passieren wuerde
.\scripts\migrate-local-skills.ps1 -Force -Publish -WhatIf

# Danach wirklich migrieren, verknuepfen und zu GitHub uebertragen
.\scripts\migrate-local-skills.ps1 -Force -Publish
```

`-Publish` ist bewusst optional. Ohne diesen Schalter migriert und verknuepft
das Skript nur lokal. Mit `-Publish` werden ausschliesslich Aenderungen unter
`skills/` committet und auf den aktuell ausgecheckten Branch uebertragen.

Falls die Zielordner abweichend liegen, koennen sie explizit angegeben werden:

```powershell
.\scripts\migrate-local-skills.ps1 `
    -SourceRoot 'C:\Users\carsten\.codex\skills' `
    -AgentsRoot 'C:\Users\carsten\.agents\skills' `
    -Force -Publish
```

Ist das Repository bereits geklont, entfallen `git clone` und die Wahl eines
neuen Zielpfads. Das Skript verwendet automatisch die Arbeitskopie, in der es
liegt.

## Ergebnis pruefen

```powershell
Get-ChildItem "$env:USERPROFILE\.codex\skills" -Force |
    Select-Object Name, LinkType, Target

Get-ChildItem "$env:USERPROFILE\.agents\skills" -Force |
    Select-Object Name, LinkType, Target

git status
```

Jeder uebernommene Skill soll in beiden Listen als `Junction` auf denselben
Ordner unter `C:\0_DEV\agentskills\skills\<skill-name>` zeigen.

Die gesicherten Originalordner bleiben unter
`%USERPROFILE%\.agents\skill-migration-backups\<Zeitstempel>` erhalten. Erst
nach erfolgreicher Kontrolle sollten diese Sicherungen manuell entfernt werden.

## Spaetere Aktualisierung

Da beide globalen Verzeichnisse auf die GitHub-Arbeitskopie zeigen, reicht:

```powershell
Set-Location C:\0_DEV\agentskills
git pull --ff-only
```

Neue Repository-Skills koennen durch eine erneute Ausfuehrung ohne `-Publish`
global verknuepft werden:

```powershell
.\scripts\migrate-local-skills.ps1 -Force
```
