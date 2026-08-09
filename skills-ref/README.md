# skills-ref

Referenzbibliothek für Agent Skills.

> **Hinweis:** Diese Bibliothek dient ausschließlich zu Demonstrationszwecken und ist nicht für den produktiven Einsatz vorgesehen.

## Installation

### macOS / Linux

Mit pip:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Oder mit [uv](https://docs.astral.sh/uv/):

```bash
uv sync
source .venv/bin/activate
```

### Windows

Mit pip (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
```

Mit pip (Eingabeaufforderung):

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
pip install -e .
```

Oder mit [uv](https://docs.astral.sh/uv/):

```powershell
uv sync
.venv\Scripts\Activate.ps1
```

Nach der Installation ist die ausführbare Datei `skills-ref` im `PATH` der aktivierten virtuellen Umgebung verfügbar.

## Verwendung

### CLI

```bash
# Einen Skill validieren
skills-ref validate path/to/skill

# Skill-Eigenschaften lesen (gibt JSON aus)
skills-ref read-properties path/to/skill

# <available_skills>-XML für Agent-Prompts erzeugen
skills-ref to-prompt path/to/skill-a path/to/skill-b
```

### Python-API

```python
from pathlib import Path
from skills_ref import validate, read_properties, to_prompt

# Ein Skill-Verzeichnis validieren
problems = validate(Path("my-skill"))
if problems:
    print("Validierungsfehler:", problems)

# Skill-Eigenschaften lesen
props = read_properties(Path("my-skill"))
print(f"Skill: {props.name} – {props.description}")

# Prompt für verfügbare Skills erzeugen
prompt = to_prompt([Path("skill-a"), Path("skill-b")])
print(prompt)
```

## Integration in Agent-Prompts

Verwende `to-prompt`, um den empfohlenen `<available_skills>`-XML-Block für den System-Prompt deines Agenten zu erzeugen. Dieses Format wird für Anthropic-Modelle empfohlen; Skill-Clients können es abhängig vom verwendeten Modell auch anders formatieren.

```xml
<available_skills>
<skill>
<name>
my-skill
</name>
<description>
Was dieser Skill tut und wann er verwendet werden soll
</description>
<location>
/path/to/my-skill/SKILL.md
</location>
</skill>
</available_skills>
```

Das Element `<location>` teilt dem Agenten mit, wo die vollständigen Skill-Anweisungen zu finden sind.

## Lizenz

Apache 2.0
