# Provider-Integration

## IDE

Der IDE-Provider führt keine externe Analyse aus. Er meldet einen ausstehenden Vorgang und stellt Kontext, Quelle, Hash und Zielinformationen über das Proposal bereit.

## Mock

Der Mock-Provider ist deterministisch und für Tests geeignet. Er ist keine semantische KI.

## Command

Der Command-Provider verwendet ausschließlich den vertrauenswürdigen Befehl aus `config/skillrepo.yaml`, übergibt JSON über stdin und erwartet Proposal-JSON über stdout. Er verwendet kein `shell=True`, prüft Exit-Code und Timeout und führt keine Befehle aus Inbox-Inhalten aus.
