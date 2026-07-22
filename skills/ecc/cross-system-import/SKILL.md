---
name: cross-system-import
description: Import knowledge from any AI agent system into Hermes. Supports LangChain, CrewAI, AutoGPT, OpenAI assistants, Claude projects, ChatGPT exports, and any system that can produce JSON/CSV/YAML knowledge files. Auto-detects source format and converts to UAKF for import.
metadata:
  origin: baby-agi
---

# Cross-System Import

When a user wants to bring knowledge from another agent system into Hermes:

## Step 1: Detect Source System

Ask the user what system they're coming from, or auto-detect from file structure:

```
LangChain → look for chains/, tools/, vector stores (ChromaDB, Pinecone, FAISS)
CrewAI → look for agent definitions, crew configs, memory files
AutoGPT → look for ai_settings.yaml, workspace/, auto_gpt_workspace/
OpenAI Assistants → export via API (assistants.list, messages.list)
ChatGPT → user can export chat history from Settings
Claude → user can export conversation history
Custom → any JSON/CSV/YAML files with knowledge
```

## Step 2: Export from Source

Guide the user through exporting their data:

### LangChain
```bash
# Export chains as JSON
python -c "from langchain.chains import load_chain; import json; print(json.dumps(load_chain('path/to/chain').dict()))"

# Export vector store contents
python -c "
from langchain.vectorstores import Chroma
db = Chroma(persist_directory='./chroma')
docs = db.similarity_search('', k=1000)
import json
for d in docs: print(json.dumps({'content': d.page_content, 'metadata': d.metadata}))
"
```

### CrewAI
```bash
# Export crew memory and agent definitions
python -c "
import json, glob
agents = [json.load(open(f)) for f in glob.glob('**/agent*.json', recursive=True)]
memory = [json.load(open(f)) for f in glob.glob('**/memory*.json', recursive=True)]
print(json.dumps({'agents': agents, 'memory': memory}))
"
```

### OpenAI Assistants (API)
```bash
# Export assistant definitions + messages
python -c "
from openai import OpenAI
import json
client = OpenAI()
assistants = client.beta.assistants.list()
for a in assistants.data:
    print(json.dumps({'id': a.id, 'name': a.name, 'instructions': a.instructions, 'tools': a.tools}))
"
```

### ChatGPT Export
```
Settings → Data Controls → Export Data → download .zip
Unzip → extract chat HTML files → convert to JSON
```

### Generic JSON/CSV/YAML
```
Any file with knowledge content works — just point the import script at it.
```

## Step 3: Convert to UAKF

Run the converter:
```bash
python3 ~/.hermes/plugins/baby-agi-memory/cross_system_import.py --source langchain --input ./exported-data --output ./agent-export
```

## Step 4: Import into Hermes

```bash
python3 ~/.hermes/plugins/baby-agi-memory/uakf_import.py --input-dir ./agent-export
```

## Supported Sources

| Source | What Gets Imported | Detection Method |
|---|---|---|
| LangChain | Chains, tools, vector store docs, conversation memory | Look for langchain/ in path or imports |
| CrewAI | Agent definitions, crew memory, task results | Look for crewai/ in path or crew config files |
| AutoGPT | Agent config, workspace files, memory | Look for ai_settings.yaml |
| OpenAI Assistants | Assistant instructions, tool definitions, message history | API export |
| ChatGPT | Conversation history, custom instructions | Export zip from Settings |
| Claude Projects | Conversation history, project instructions | Export from claude.ai |
| Mem0 | Memory entries | JSON export |
| Letta/MemGPT | Memory blocks, agent config | JSON export |
| Zep | Session history, memory | API/JSON export |
| Custom JSON | Any JSON files with content fields | Direct conversion |
| Custom CSV | Any CSV with text/content columns | Direct conversion |
| Custom YAML | Any YAML with knowledge structure | Direct conversion |