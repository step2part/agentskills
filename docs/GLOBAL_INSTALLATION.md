# Globale Installation aus GitHub

Dieses Repository ist die versionierte Quelle für Skills und Custom Agents. Nach einer einmaligen Installation stehen die freigegebenen Komponenten in jedem lokalen Repository zur Verfügung.

Der Skill ist zusätzlich als offizielles Codex-Plugin unter `plugins/maschinenrichtlinie/` paketiert. Vor einer Veröffentlichung hält `scripts/sync-maschinenrichtlinie-plugin.ps1` die Plugin-Kopie mit dem verwalteten Skill synchron. Das Custom-Agent-TOML wird separat installiert, weil Custom Agents benutzerweit aus `.codex/agents/` geladen werden.

Es gibt zwei Installationswege. Für Skill **und** Agent ist das PowerShell-Skript empfohlen. Die optionale Plugin-Installation stellt nur den Skill bereit; beide Skill-Installationswege sollten nicht gleichzeitig aktiviert werden.

## Ersteinrichtung

```powershell
git clone https://github.com/step2part/agentskills.git C:\0_DEV\agentskills
Set-Location C:\0_DEV\agentskills
.\scripts\install-global.ps1
```

Der Installer erstellt eine Junction von `%USERPROFILE%\.agents\skills\maschinenrichtlinie` zur GitHub-Arbeitskopie und kopiert das geprüfte Custom-Agent-TOML nach `%USERPROFILE%\.codex\agents\maschinenrichtlinie.toml`. Vorhandene abweichende Ziele werden ohne `-Force` nicht überschrieben; mit `-Force` werden sie zuerst gesichert.

## Alternative: Skill als Codex-Plugin installieren

Nach dem Klonen kann dieses Repository als lokaler Marketplace registriert und das Plugin installiert werden:

```powershell
codex plugin marketplace add C:\0_DEV\agentskills
codex plugin add maschinenrichtlinie@personal
```

Dieser Weg installiert nur den Skill aus `plugins/maschinenrichtlinie/`. Wer auch den Custom Agent benötigt, verwendet stattdessen den empfohlenen Skriptweg. Bereits vorhandene doppelte Skill-Installationen sollten vermieden werden.

## Verwendung

Skill explizit aufrufen:

```text
$maschinenrichtlinie Prüfe diese RoboMan-Änderung findings-first.
```

Custom Agent über die Agentenauswahl beziehungsweise durch Anforderung des Agenten `maschinenrichtlinie` verwenden. Codex verwendet keine offiziellen Präfixe `.skill` oder `.agent`; Skills werden mit `$name` aufgerufen, Custom Agents über ihren Namen.

## Aktualisieren

```powershell
.\scripts\update-global.ps1
```

Das Update wird bei lokalen Änderungen abgebrochen und verwendet ausschließlich `git pull --ff-only`. Anschließend wird das Agent-Profil aktualisiert; die Skill-Junction zeigt bereits auf den neuen Git-Stand.

## Entfernen

```powershell
.\scripts\uninstall-global.ps1
```

Die Deinstallation entfernt nur die eindeutig zu dieser Arbeitskopie gehörende Junction und die unveränderte Agent-Datei. Mit `-WhatIf` lassen sich alle drei Skripte vorab prüfen.
