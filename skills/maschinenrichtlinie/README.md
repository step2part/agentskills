# Maschinenrichtlinie

Setzt ausdrücklich beauftragte RoboMan-Änderungen um und prüft Code,
Parameter und Nachweise findings-first und fail-closed.
Verknüpft Gefährdungen, Requirements, Safety-Funktionen, Tests, Evidence und Gates.
Der Snapshot in `references/roboman-baseline.md` muss bei jeder Anwendung neu verifiziert werden.

Globaler Aufruf: `$maschinenrichtlinie Prüfe <Datei oder Änderung>.`
Installation aus GitHub: `scripts/install-global.ps1` im Repository `step2part/agentskills` ausführen.

Produktive Dateien unter `R1/` dürfen bei einem eindeutigen, ausdrücklichen
Benutzerauftrag geändert und offline geprüft werden. Der Skill unterstützt die
Nachweisführung, stellt aber keine Maschinenkonformität oder Freigabe her und
autorisiert keine automatische Steuerungsverbindung, Bewegung oder Deployment.
