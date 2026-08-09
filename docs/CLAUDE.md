# CLAUDE.md

Diese Datei enthält Hinweise für Claude Code (claude.ai/code) bei der Arbeit mit dem Code in diesem Repository. Das Projekt definiert ein offenes Format, mit dem sich KI-Agenten über `SKILL.md`-Dateien spezialisierte Arbeitsabläufe vermitteln lassen.

## Dokumentation

Die im Verzeichnis `docs/` definierte Agent-Skills-Dokumentationsseite wird mit [Mintlify](https://mintlify.com) erstellt.

### Schnellstartbefehle

```bash
# Mintlify-CLI installieren (für die lokale Entwicklung erforderlich)
npm i -g mint

# Lokalen Entwicklungsserver starten (aus dem Verzeichnis /docs ausführen)
cd docs && mint dev

# Mintlify-CLI aktualisieren, wenn Probleme mit dem Entwicklungsserver auftreten
mint update
```

Die lokale Vorschau ist unter `http://localhost:3000` verfügbar.

### Hinweise zur Entwicklung

- **Navigation**: In `docs/docs.json` im Array `navigation.pages` definiert
- **Seiten hinzufügen**: Eine neue `.mdx`-Datei in `/docs` erstellen und den Dateinamen ohne Erweiterung zur Navigation hinzufügen
- **Deployment**: Erfolgt automatisch beim Push in den Branch `main`
- **Fehlerbehebung**: Wenn eine Seite 404 anzeigt, stelle sicher, dass `mint dev` aus dem Verzeichnis mit `docs.json` ausgeführt wird
