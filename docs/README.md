# Agent-Skills-Dokumentation

Dieses Verzeichnis enthält die Quelldateien der Agent-Skills-Dokumentationsseite, die mit [Mintlify](https://mintlify.com) erstellt wird.

## Entwicklung

Installiere die [Mintlify-CLI](https://www.npmjs.com/package/mint), um Änderungen an der Dokumentation lokal zu prüfen. Verwende zur Installation den folgenden Befehl:

```
npm i -g mint
```

Führe den folgenden Befehl im Stammverzeichnis deiner Dokumentation aus, in dem sich `docs.json` befindet:

```
mint dev
```

Die lokale Vorschau ist unter `http://localhost:3000` verfügbar.

## Änderungen veröffentlichen

Änderungen werden nach dem Push in den Standard-Branch automatisch in die Produktionsumgebung deployed.

## Hilfe

### Fehlerbehebung

- Wenn die Entwicklungsumgebung nicht läuft: Führe `mint update` aus, um sicherzustellen, dass du die aktuellste CLI-Version verwendest.
- Wenn eine Seite mit 404 geladen wird: Stelle sicher, dass du dich in einem Verzeichnis mit einer gültigen `docs.json` befindest.

### Ressourcen

- [Mintlify-Dokumentation](https://mintlify.com/docs)
