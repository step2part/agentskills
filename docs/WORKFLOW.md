# Arbeitsablauf

## Standardablauf

```powershell
python -m skillrepo init
python -m skillrepo status
python -m skillrepo scan
python -m skillrepo process --all --dry-run
python -m skillrepo process --all
python -m skillrepo validate
python -m skillrepo render agent repository-curator --output build/repository-curator.md
```

Low-Risk-Änderungen werden abhängig von `config/skillrepo.yaml` automatisch angewendet. Medium- und High-Risk-Änderungen gehen in den jeweiligen `review`-Ordner.

## Archivierung

Nach erfolgreicher Verarbeitung enthält der Zielordner unter `prompts/processed/` Quelle, Bericht, Proposal und Diff. Der SHA-256-Hash verhindert die erneute Verarbeitung derselben Eingabe.
