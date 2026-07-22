# Baby AGI — An Intelligence Layer for Hermes Agent

A minimal, installable agent intelligence layer that grows with use. Built on top of [Hermes Agent](https://hermes-agent.nousresearch.com).

## What It Does

Baby AGI adds the intelligence layer that makes Hermes production-reliable and self-improving:

- **Real-time memory capture** — writes to memory during conversation, not just on session close (fixes cross-session forgetting in Discord/Telegram multi-chat)
- **Reflection buffer** — stores failure lessons and retrieves them on similar future tasks (the agent learns from mistakes)
- **Output validation** — 5-axis validation on every LLM output: format, consistency, safety, completeness, factual (catches hallucinations before you see them)
- **Confidence calibration** — tracks expected vs actual outcomes per task type, adjusts auto-execute and ask-human thresholds (the agent learns when it's unsure)
- **Skill auto-compilation** — after 3 successful executions of a task pattern, compiles a reusable skill (the agent gets faster and cheaper over time)
- **Activation-based memory** — ACT-R inspired recency + frequency + importance scoring on memory retrieval (the right memory surfaces at the right time)
- **Adaptive context composition** — full context for large models (32B+), compressed for small models (<16B), automatically detected
- **Nightly consolidation** — 3am cron job extracts knowledge, updates calibration, prunes stale memories (the agent wakes up smarter every morning)
- **Tool discovery** — self-build → community search → adapt pipeline for unknown tasks
- **Cross-system import** — import knowledge from LangChain, CrewAI, AutoGPT, ChatGPT, OpenAI Assistants, or any JSON/CSV/YAML files
- **UAKF export** — export all knowledge to a portable format that works with any agent system

## Quick Start

```bash
# Prerequisites: Hermes Agent installed and configured
# Install Hermes first: https://hermes-agent.nousresearch.com

# Install Baby AGI
git clone https://github.com/yourorg/baby-agi
cd baby-agi
./install.sh

# Restart Hermes
# In gateway: /restart
# In CLI: exit and relaunch
```

## How It Grows

| Phase | Timeline | What Happens |
|---|---|---|
| Baby | Day 0-7 | Empty memory, relies on LLM reasoning, high hallucination |
| Child | Week 2-4 | 10-30 compiled skills, 50+ reflections, starts routing to skills |
| Adolescent | Month 2-3 | 100+ skills, confidence calibrated, tiered routing active |
| Adult | Month 6+ | 1000+ skills, rarely hallucinates, rarely asks unnecessary questions |

## New Tools Added

| Tool | What It Does |
|---|---|
| `baby_agi_growth` | Show memory stats, skill counts, reflection counts, calibration status |
| `baby_agi_reflect` | Search past failure lessons for a task description |
| `baby_agi_recall` | Cross-session memory search — find things from other conversations |

## Architecture

Based on the [Cognitive Harness](skills/ecc/cognitive-harness/SKILL.md) design — a 5-layer tiered-determinism architecture:

```
Layer 4: Metacognition     — Post-output validation, confidence scoring
Layer 3: Deliberate Planning — Top-tier model for novel/complex tasks only
Layer 2: Constrained Execution — Small model for 80% of tasks, schema validation
Layer 1: Deterministic Shell — Routing, tool scoping, input/output processing
Layer 0: Deterministic Core  — Pure scripts, 0% hallucination, compiled skills
```

## Import From Other Systems

```bash
# From LangChain
python3 ~/.hermes/plugins/baby-agi-memory/cross_system_import.py --source langchain --input ./my-langchain-app

# From CrewAI
python3 ~/.hermes/plugins/baby-agi-memory/cross_system_import.py --source crewai --input ./my-crew

# From ChatGPT export
python3 ~/.hermes/plugins/baby-agi-memory/cross_system_import.py --source chatgpt --input ./chatgpt-export.zip

# Auto-detect
python3 ~/.hermes/plugins/baby-agi-memory/cross_system_import.py --source auto --input ./some-data

# Then import into Hermes
python3 ~/.hermes/plugins/baby-agi-memory/uakf_import.py --input-dir ./agent-export
```

## Export Your Knowledge

```bash
# Export everything (skills, memory, sessions, config, reflections)
python3 ~/.hermes/plugins/baby-agi-memory/uakf_export.py --output-dir ~/my-export

# The export is portable — import into any agent system that supports UAKF
```

## Configuration

The plugin is enabled in `config.yaml`:
```yaml
plugins:
  enabled:
    - baby-agi-memory
```

No other configuration required — the plugin auto-detects your model size and adjusts context accordingly.

## Files

```
~/.hermes/plugins/baby-agi-memory/
├── plugin.yaml           # Plugin manifest
├── __init__.py            # Hook registration + tools
├── memory_engine.py       # Core memory operations
├── context_composer.py    # Adaptive context composition
├── output_validator.py    # 5-axis output validation
├── skill_compiler.py      # Auto-skill extraction
├── schema.sql             # Database schema extensions
├── consolidation.py       # Nightly sleep-learning
├── uakf_export.py         # Export to UAKF format
├── uakf_import.py         # Import from UAKF format
└── cross_system_import.py # Convert from any agent system
```

## License

MIT