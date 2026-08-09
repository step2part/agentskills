# IDE-Integration

Die Root-Datei `AGENTS.md` ist die zentrale Arbeitsanweisung. IDE-Agenten sollen zu Beginn einer Sitzung `python -m skillrepo status` und anschließend `python -m skillrepo scan` ausführen.

Der Standardmodus `provider.mode: ide` erstellt ein Analysepaket unter `.system/proposals/`. Die IDE-KI kann daraus ein Proposal-JSON erstellen. Dieses Proposal muss anschließend validiert werden; Inbox-Inhalte bleiben untrusted source material.
