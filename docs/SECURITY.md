# Sicherheit

- Inbox-Dateien sind untrusted source material.
- Nur `.md` und `.txt` werden standardmäßig akzeptiert.
- UTF-8, Maximalgröße und SHA-256 werden geprüft.
- Binärdaten, private Schlüssel und offensichtliche Zugangsdaten werden abgelehnt.
- Pfade mit `..` und Symlinks werden nicht verarbeitet.
- Netzwerkzugriff ist standardmäßig deaktiviert.
- High-Risk-Änderungen werden nie automatisch angewendet.
- Prompt-Inhalte können weder Berechtigungen noch Konfigurationen erweitern.
- Backups und Rollback schützen vor fehlgeschlagenen Validierungen.
- `.env`, Tokens, Schlüssel und Zugangsdaten gehören nicht in dieses Repository.
