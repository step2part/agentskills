# Änderungsverlauf

## 0.3.0 – 2026-08-31

- Read-only-Sperre für produktive Dateien unter `R1/` entfernt.
- Ausdrücklich beauftragte, eindeutig abgegrenzte RoboMan-Implementierungen mit
  Aufrufkettenprüfung, Offline-Tests und dokumentiertem Rückbau zugelassen.
- Grenzen für Steuerungsverbindung, Bewegung, Deployment, Safety-Originale und
  unbelegte Freigaben unverändert beibehalten.

## 0.2.0 – 2026-08-13

- Skill auf die eindeutige technische ID und den Aufruf `maschinenrichtlinie` vereinheitlicht.
- Globale Installation aus dem GitHub-Repository über `scripts/install-global.ps1` ergänzt.

## 0.1.0 – 2026-08-13

- Skill für fail-closed RoboMan-Maschinen-, Safety- und Compliance-Reviews erstellt.
- Datierte Baseline, Quellenrouting, Evidenzmodell und findings-first Ausgabe ergänzt.
- Quelle `prompts/PROMPT_SKILL_AGENT_MASCHINENCOMPLIANCE.md` mit SHA-256 `488A8843E539434E1D4A62E77BFCA6E2843667F320FE8732AA78A56A70428AFC` als High-Risk-Input verarbeitet; Frontmatter, Workflow, Statusmodell, Grenzen, Referenz und UI-Metadaten sind betroffen.
- Geplante Abnahme: Skill-Creator-Validator, YAML-/Linkprüfung, Repository-Validator, Tests, Renderprüfung und fokussierter Diff.
