---
name: baby-agi
description: A minimal, installable agentic harness that grows with use. Ships with a small local model and empty memory, then learns skills, reflections, and calibration from experience. Includes a universal import protocol to absorb knowledge from any existing agent system (Hermes, LangChain, CrewAI, AutoGPT, etc.) so you don't start from scratch.
metadata:
  origin: synthesis
  depends_on: cognitive-harness
---

# Baby AGI: A Growing Agent Harness

## Core Concept

A minimal package that installs with a small local model and nothing else. It grows through use — compiling skills from successes, reflections from failures, and calibration from outcomes. The model never changes; the harness intelligence grows.

**The human analogy**: Humans don't get bigger brains. We get better patterns, habits, memory retrieval, and metacognition. A 7B model with 1000 compiled skills and 10000 reflections is smarter than a 200B model with a blank slate.

**The key difference from existing agents**: This isn't a general agent. It's *your* agent. Two installations diverge completely based on who uses them. It grows toward your workflow.

---

## The Universal Agent Knowledge Format (UAKF)

The foundation of the baby AGI is **portability** — you've invested in Hermes, someone else invested in LangChain or CrewAI. The baby AGI can import any existing agent's learned knowledge.

### Universal Knowledge Types

All agent systems, despite different architectures, store the same fundamental types of knowledge:

| Knowledge Type | What It Is | Hermes Equivalent | LangChain Equivalent | CrewAI Equivalent |
|---|---|---|---|---|
| **Procedural** | How to do things (workflows, commands, steps) | Skills (SKILL.md) | Chains, tools | Agent roles, tasks |
| **Declarative** | Facts about the world (memory, knowledge) | memory tool entries | Vector store docs | Crew memory |
| **Episodic** | What happened when (session history) | Session DB | Conversation memory | Task results |
| **Behavioral** | How to act (personality, rules, config) | SOUL.md, config.yaml | System prompts | Agent backstories |
| **Scheduled** | When to do things (habits, routines) | Cron jobs | Callbacks | Scheduled processes |
| **Calibration** | What worked and what didn't (success/failure rates) | (missing in most) | (missing) | (missing) |

### UAKF File Structure

```
agent-export/
├── manifest.json              # Export metadata (source system, version, date)
├── procedural/                # Skills / workflows / how-to patterns
│   ├── skill-001.json         # {trigger, steps, tools, pitfalls, verification}
│   ├── skill-002.json
│   └── index.json             # Skill registry with tags, success rates
├── declarative/               # Facts / knowledge / memory entries
│   ├── fact-001.json          # {content, category, confidence, source, timestamp}
│   ├── fact-002.json
│   └── index.json
├── episodic/                  # Session history / past experiences
│   ├── session-001.json       # {summary, outcome, timestamp, key_decisions}
│   ├── session-002.json
│   └── index.json
├── behavioral/                # Personality / rules / config
│   ├── soul.json              # Agent personality, principles, boundaries
│   ├── config.json            # Model preferences, tool configs, limits
│   └── guardrails.json        # Safety rules, approval gates, action budgets
├── scheduled/                 # Cron jobs / routines / habits
│   ├── routine-001.json       # {schedule, action, enabled, last_run}
│   └── index.json
├── calibration/               # Success/failure data for self-improvement
│   ├── outcomes.json          # [{task_type, action, expected, actual, rpe, timestamp}]
│   ├── confidence-calibration.json  # Confidence thresholds per task type
│   └── skill-success-rates.json     # Success rate per skill
└── reflections/               # Past self-critiques (Reflexion buffer)
    ├── reflection-001.json    # {task, what_went_wrong, what_to_try, timestamp}
    └── index.json
```

### UAKF JSON Schemas

#### Procedural (Skill)
```json
{
  "id": "skill-001",
  "name": "job-eligibility-check",
  "trigger": "User asks about job fit OR job posting is provided",
  "description": "Determines if user meets job requirements",
  "steps": [
    {"action": "extract_requirements", "input": "job_posting", "output": "requirements_list"},
    {"action": "compare_profile", "input": "requirements_list + user_profile", "output": "match_matrix"},
    {"action": "generate_report", "input": "match_matrix", "output": "eligibility_report"}
  ],
  "tools_used": ["read_file", "search_files", "terminal"],
  "pitfalls": ["Don't reason about fit — use deterministic comparison script"],
  "verification": "Every requirement has a yes/no/unknown answer",
  "success_rate": 0.92,
  "times_executed": 47,
  "last_executed": "2026-07-22T14:00:00Z",
  "source_system": "hermes",
  "tags": ["jobs", "eligibility", "deterministic"]
}
```

#### Declarative (Fact)
```json
{
  "id": "fact-001",
  "content": "User has BSc CS from UVic (2021-2025), Minor in Business",
  "category": "user_profile",
  "confidence": 1.0,
  "source": "user_statement",
  "timestamp": "2026-07-15T10:00:00Z",
  "activation": {
    "times_accessed": 23,
    "last_accessed": "2026-07-22T14:00:00Z",
    "importance": 0.95
  }
}
```

#### Episodic (Session)
```json
{
  "id": "session-001",
  "summary": "Applied to SNB Technical Analyst position",
  "outcome": "success",
  "timestamp": "2026-07-22T14:00:00Z",
  "key_decisions": ["Used AIP-first strategy", "Tailored cover letter to SNB"],
  "tools_used": ["read_file", "write_file", "terminal"],
  "skills_used": ["job-hunt", "resume-workflows"],
  "duration_seconds": 847,
  "cost_usd": 0.03
}
```

#### Behavioral (Soul/Config)
```json
{
  "id": "behavioral-001",
  "type": "soul",
  "content": {
    "principles": [
      "Be genuinely helpful, not performatively helpful",
      "Have opinions",
      "Be resourceful before asking",
      "Earn trust through competence"
    ],
    "boundaries": [
      "Private things stay private",
      "Ask before acting externally",
      "Never send half-baked replies to messaging surfaces"
    ],
    "canary": "§"
  }
}
```

#### Calibration (Outcome)
```json
{
  "id": "cal-001",
  "task_type": "job_application",
  "action": "generate_cover_letter",
  "expected_outcome": "Cover letter that matches user's voice",
  "actual_outcome": "Cover letter had AI structures (Furthermore/Moreover)",
  "rpe": -0.3,
  "correction": "User flagged AI structures. Remove Furthermore/Moreover/numbered lists.",
  "timestamp": "2026-07-20T15:00:00Z"
}
```

#### Reflection
```json
{
  "id": "refl-001",
  "task": "Generate cover letter for SNB",
  "what_went_wrong": "Used AI transition words (Furthermore, Moreover) that user explicitly banned",
  "what_to_try_next": "Write like a real person — no AI structures, no numbered lists, be direct about gaps",
  "retrieval_cues": ["cover_letter", "AI_structures", "banned_words"],
  "timestamp": "2026-07-20T15:00:00Z",
  "times_retrieved": 3,
  "last_retrieved": "2026-07-22T14:00:00Z"
}
```

---

## Import Protocol

### Phase 1: Export from Source System

Each source system needs an **exporter** — a script that reads its native format and writes UAKF.

```
hermes-export → reads ~/.hermes/skills/, memory, config.yaml, session DB, cron
              → writes agent-export/ in UAKF format

langchain-export → reads chains, tools, vector stores, conversation memory
                 → writes agent-export/ in UAKF format

crewai-export → reads agent definitions, crew memory, task results
              → writes agent-export/ in UAKF format

autogpt-export → reads agent config, memory, workspace files
               → writes agent-export/ in UAKF format
```

### Phase 2: Import into Baby AGI

```
baby-agi import agent-export/
  → procedural/ → populate skill store (verify each skill works with current tools)
  → declarative/ → populate memory store (compute initial activation scores)
  → episodic/ → populate session log (index for retrieval)
  → behavioral/ → load soul, config, guardrails (merge with defaults, user confirms)
  → scheduled/ → register routines (user confirms each one)
  → calibration/ → load outcome history (initialize confidence calibration)
  → reflections/ → load reflexion buffer (index for retrieval)
```

### Phase 3: Conflict Resolution

When importing from a system with different conventions:
- **Skill conflicts**: If two skills have the same trigger, present both to user, let them choose or merge
- **Memory conflicts**: If facts contradict, flag for user resolution, keep both with confidence scores
- **Config conflicts**: Always prefer the importing system's defaults for infrastructure, prefer imported for personality
- **Guardrail conflicts**: Take the union (more restrictive wins)

### Hermes Exporter (First Implementation)

Since Jay has invested in Hermes, this is the first exporter to build:

```python
# Pseudocode for hermes-export
def export_hermes(output_dir):
    # Procedural: skills
    for skill in glob("~/.hermes/skills/**/SKILL.md"):
        parse_skill_to_uakf(skill) → output_dir/procedural/
    
    # Declarative: memory entries
    for entry in read_memory_store():
        parse_memory_to_uakf(entry) → output_dir/declarative/
    
    # Episodic: session DB
    for session in query_session_db("SELECT * FROM sessions"):
        parse_session_to_uakf(session) → output_dir/episodic/
    
    # Behavioral: SOUL.md + config.yaml
    parse_soul_to_uakf("~/.hermes/SOUL.md") → output_dir/behavioral/
    parse_config_to_uakf("~/.hermes/config.yaml") → output_dir/behavioral/
    
    # Scheduled: cron jobs
    for job in list_cron_jobs():
        parse_cron_to_uakf(job) → output_dir/scheduled/
    
    # Calibration: (not yet implemented in Hermes — empty)
    write_empty_calibration() → output_dir/calibration/
    
    # Reflections: (not yet implemented in Hermes — empty)
    write_empty_reflections() → output_dir/reflections/
```

---

## The Minimal Install (Day 0)

### What Ships in the Package

```
baby-agi/
├── install.sh                 # One-command install
├── config/
│   ├── default-model.json     # Small local model config (e.g., Qwen 2.5 7B)
│   ├── default-tools.json     # Basic tool registry (file, terminal, browser, search)
│   └── default-guardrails.json # Minimal safety rules
├── core/
│   ├── router.py              # Layer 1: deterministic routing
│   ├── validator.py           # Layer 4: output validation
│   ├── skill-compiler.py      # Phase 6: auto-extract skills from successes
│   ├── reflexion-engine.py    # Store + retrieve self-critiques
│   ├── consolidation.py       # Offline knowledge extraction
│   ├── confidence-calibrator.py # Track expected vs actual outcomes
│   ├── activation-memory.py   # ACT-R style recency+frequency retrieval
│   └── tracer.py              # JSONL span-level tracing
├── memory/
│   ├── working/               # Context window (empty)
│   ├── episodic/              # Session log (empty SQLite DB)
│   ├── semantic/              # Vector store (empty)
│   └── procedural/            # Skill store (empty)
├── tools/                     # Basic tool set
│   ├── file_ops.py
│   ├── terminal.py
│   ├── browser.py
│   └── search.py
├── importers/                 # UAKF import protocol
│   ├── hermes-export.py
│   ├── langchain-export.py
│   └── uakf-import.py
└── SOUL.md                    # Minimal personality (grows over time)
```

### Day 0 Capabilities

The baby AGI on day 0 can:
- ✅ Read/write/search files
- ✅ Run terminal commands
- ✅ Browse the web (basic)
- ✅ Search the web
- ✅ Route tasks to the local model
- ✅ Validate outputs against schemas
- ✅ Store memories (but has none yet)
- ✅ Import from existing agent systems
- ❌ Do complex tasks (no skills yet)
- ❌ Know anything about you (no memories yet)
- ❌ Know when it's wrong (no calibration yet)

### Day 0 Install Flow

```
1. User runs: curl -sSL https://baby-agi.dev/install.sh | bash
2. Install detects: OS, GPU, available local models
3. Downloads smallest viable model (Qwen 2.5 7B or similar)
4. Sets up memory stores (empty SQLite + empty vector DB)
5. Asks: "Do you want to import from an existing agent?"
   → YES → run exporter → import UAKF → populate stores
   → NO → continue with empty stores
6. Asks: "What should I call you?" (agent names itself or user names it)
7. Ready. First task: "What do you need help with?"
```

---

## Growth Engine (5 Mechanisms)

### Mechanism 1: Skill Compilation (Success → Habit)

```
After every successful task:
  1. Was this task type seen before? (check skill store)
     YES → update success rate, increment execution count
     NO → check if pattern is stable enough to compile
       → Has this general pattern succeeded 3+ times with low variance?
          YES → Auto-generate skill:
            - Extract trigger condition
            - Extract step sequence
            - Extract tools used
            - Extract pitfalls (from any failures along the way)
            - Extract verification steps
            - Save to procedural/ memory
          NO → just log the outcome for future compilation
```

**Growth rate**: Skills accumulate proportionally to task variety. A user who does 20 different task types will have ~20 skills after a week. A user who does 2 task types will have 2 deep skills.

### Mechanism 2: Reflexion (Failure → Lesson)

```
After every failure or near-miss:
  1. Generate verbal reflection:
     "What went wrong: [analysis]
      What to try next: [corrected approach]
      Retrieval cues: [keywords for future matching]"
  2. Store in reflections/ with timestamp and metadata
  3. On future similar tasks:
     - Retrieve top 3 relevant reflections by cue matching
     - Inject as context: "Past lessons from similar tasks: [reflections]"
     - This prevents repeating the same mistake
```

**Growth rate**: Reflections accumulate from failures. The agent gets fewer failures over time because it learns from each one. This is SOAR's impasse-driven chunking + Reflexion's episodic buffer.

### Mechanism 3: Offline Consolidation (Sleep Learning)

```
Runs as a background cron job (e.g., 3am daily):
  1. Read all episodic sessions from the past 24 hours
  2. Extract durable knowledge:
     - New facts about the user → write to declarative/ memory
     - New patterns in task types → flag for skill compilation
     - Corrections to existing skills → patch skills
     - Confidence calibration data → update thresholds
  3. Compute activation scores for all memories:
     - Apply decay function: B_i = ln(Σ t_j^(-d))
     - Boost recently accessed memories
     - Boost frequently accessed memories
  4. Prune: remove memories with activation below threshold
  5. Generate daily growth report: "Today I learned X. I compiled Y new skills. I have Z reflections."
```

**Growth rate**: Daily. The agent wakes up smarter every morning — not because the model changed, but because the consolidation pass extracted and organized knowledge.

### Mechanism 4: Activation Tuning (Memory Gets Better With Age)

```
Every memory access:
  1. Update access count (frequency)
  2. Update last_accessed timestamp (recency)
  3. Recompute activation score:
     activation = w1 * semantic_similarity + w2 * recency_boost + w3 * frequency_boost + w4 * importance
  4. Weight vector (w1, w2, w3, w4) is calibrated from outcomes:
     - If recency-weighted retrieval led to better outcomes → increase w2
     - If frequency-weighted retrieval led to better outcomes → increase w3
     - This is RL on the retrieval weights (dopamine RPE learning)

Over time, the agent learns which retrieval signals matter most for THIS user:
  - User who does repetitive tasks → frequency dominates (habits)
  - User who does varied tasks → recency dominates (what's relevant now)
  - User who does research → semantic similarity dominates (topic matching)
```

**Growth rate**: Gradual. The weight vector converges over weeks of use. The agent's memory retrieval becomes personalized to the user's task patterns.

### Mechanism 5: Confidence Calibration (Learns When It's Unsure)

```
After every task with a verifiable outcome:
  1. Record: (confidence_score, actual_outcome)
  2. Track calibration curve:
     - When I said 0.9 confidence, was I right 90% of the time?
     - When I said 0.7 confidence, was I right 70% of the time?
  3. Adjust confidence scoring:
     - If systematically overconfident → discount scores
     - If systematically underconfident → boost scores
  4. Set task-specific thresholds:
     - Task type A: auto-execute at 0.8, ask human at 0.6
     - Task type B: auto-execute at 0.95, ask human at 0.85
     - These thresholds are learned from failure rates per task type
```

**Growth rate**: Slow but compounding. After a month, the agent knows exactly when to ask for help and when to act. This eliminates both false confidence (hallucinations that slip through) and false humility (asking when it should just do it).

---

## Growth Milestones

### Baby (Day 0-7)
- Empty skill store, empty memory, empty reflections
- Relies on model reasoning for everything
- High hallucination rate (no guardrails calibrated)
- Asks for clarification frequently (good — it knows it doesn't know)
- **Milestone**: First skill compiled (user does the same task 3 times)

### Child (Week 2-4)
- 10-30 compiled skills (for user's common tasks)
- 50-100 reflections (from failures)
- Starting to route common tasks to skills (bypassing LLM)
- Memory has user profile, preferences, environment facts
- Consolidation pass running nightly
- **Milestone**: 50% of tasks served by Layer 0 (deterministic skills), not LLM

### Adolescent (Month 2-3)
- 100-500 compiled skills
- 500+ reflections
- Activation weights converging (memory retrieval personalized)
- Confidence calibrated per task type
- Tiered routing active (common → skills, complex → small model, novel → planner)
- Output validation catching hallucinations before user sees them
- **Milestone**: 80% of tasks served by Layer 0 or Layer 2, <20% need Layer 3

### Adult (Month 6+)
- 1000+ compiled skills (deep specialization in user's domains)
- 2000+ reflections (vast experience base)
- Memory activation fully personalized
- Confidence thresholds per task type, per tool, per risk level
- Circuit breakers and 50-run cliff mitigation active
- Agent rarely hallucinates (validation + calibration + skills)
- Agent rarely asks for clarification (knows when it knows)
- **Milestone**: Idempotency test passes 95%+ (run twice, same output)

---

## How It Maps to Hermes

The baby AGI is NOT a replacement for Hermes. It's a **complementary system** that can run on top of Hermes infrastructure OR standalone.

| Baby AGI Component | Hermes Equivalent | Reuse or New? |
|---|---|---|
| Skill store | ~/.hermes/skills/ | REUSE — Hermes skill format is already great |
| Declarative memory | memory tool + Mnemosyne | REUSE — Mnemosyne is already 4-type memory |
| Episodic memory | Session DB (SQLite + FTS5) | REUSE — already implemented |
| SOUL.md | ~/.hermes/SOUL.md | REUSE — personality file |
| Config | ~/.hermes/config.yaml | REUSE — provider/model config |
| Router | (missing) | NEW — deterministic routing layer |
| Validator | (missing) | NEW — output validation + schema enforcement |
| Skill compiler | (manual) | NEW — auto-extract skills from patterns |
| Reflexion engine | (missing) | NEW — failure reflection storage/retrieval |
| Consolidation | (missing) | NEW — nightly knowledge extraction |
| Confidence calibrator | (missing) | NEW — expected vs actual outcome tracking |
| Activation memory | Mnemosyne (semantic only) | ENHANCE — add recency + frequency weighting |
| Tracer | Session DB (unstructured) | NEW — JSONL span-level tracing |
| Importer | (missing) | NEW — UAKF import protocol |

**Strategy**: Build the NEW components as Hermes plugins/tools. The baby AGI becomes a Hermes configuration profile + plugin set, not a separate codebase. This way:
- Existing Hermes users get the growth engine as an add-on
- New users install Hermes + baby-agi profile + minimal config
- The import protocol works both ways (Hermes → UAKF → other systems, and vice versa)

---

## The Bootstrap Loop

How the baby AGI goes from knowing nothing to knowing something:

```
Day 0: User asks "Help me find a job"
  → No skills exist. Model reasons from scratch.
  → Task succeeds (mostly) or fails (partially).
  → Outcome logged. Reflection stored if failure.
  → No skill compiled yet (only 1 execution).

Day 1: User asks "Help me find another job"
  → No skills yet (only 1 prior execution, need 3).
  → BUT: reflection from Day 0 is retrieved and injected as context.
  → Task succeeds better (learned from Day 0 reflection).
  → Outcome logged. Success rate for "job search" = 2/2.

Day 2: User asks "Help me find a job"
  → Still no skills (2 executions, need 3).
  → Reflections from Day 0 and Day 1 both retrieved.
  → Task succeeds even better.
  → Pattern detected: 3 successful "job search" tasks with low variance.

Day 2 (post-task): SKILL COMPILED
  → "job-search" skill extracted:
    - Trigger: "user asks to find a job"
    - Steps: [extract criteria → search → filter → format results]
    - Tools: [browser, search, terminal]
    - Pitfalls: [from Day 0 reflection: "don't forget to check AIP eligibility"]
    - Verification: [every result has title, company, location, deadline]

Day 3+: User asks "Help me find a job"
  → Router detects: "job search" skill exists
  → Routes to Layer 0 (deterministic skill execution)
  → No LLM reasoning needed for the core task
  → LLM only used for novel sub-tasks within the skill
  → Faster, cheaper, more reliable
```

This is the growth loop: **reason → succeed/fail → reflect → compile → route to skill → repeat**.

Each cycle moves more of the agent's behavior from the expensive probabilistic layer (LLM) to the cheap deterministic layer (skills). Over time, the LLM is needed less and less — it becomes the escalation path, not the default.

---

## The Super Power: Data Analysis

The human brain has limited working memory (~4 chunks) and processes senses serially. The baby AGI has:

- **Unlimited working memory** (context window + external stores)
- **Parallel processing** (delegate_task, background processes)
- **Perfect episodic recall** (session DB — never forgets)
- **Instant skill retrieval** (vector search over skill store)
- **Multi-modal input** (text, images, audio, video via tools)

The harness leverages these super powers while compensating for the model's weakness (hallucination):

```
Model weakness → hallucination → SOLVED by: validation + skills + calibration
Model strength → reasoning → USED for: novel problems, planning, decomposition
Computer strength → data processing → USED for: skills, memory retrieval, tracing
Computer strength → parallelism → USED for: multi-source research, batch processing
```

The agent isn't trying to be a human brain. It's trying to be a **brain-harness system** that uses the brain's learning architecture (skills, reflections, calibration) with the computer's super powers (infinite memory, parallel processing, perfect recall).

---

## Implementation Priority

### Phase 1: UAKF + Hermes Exporter (Week 1)
- [ ] Define UAKF JSON schemas (all 7 knowledge types)
- [ ] Build hermes-export.py (reads skills, memory, sessions, config, cron)
- [ ] Build uakf-import.py (populates baby AGI stores from UAKF)
- [ ] Test: export Hermes → import to fresh baby AGI → verify knowledge transferred

### Phase 2: Skill Compiler (Week 2)
- [ ] Pattern detection: track task types + success rates
- [ ] Auto-extract skills after 3 successful executions with low variance
- [ ] Skill format: trigger, steps, tools, pitfalls, verification
- [ ] Route future instances to compiled skill

### Phase 3: Reflexion Engine (Week 3)
- [ ] Auto-generate reflections on failures
- [ ] Store with retrieval cues
- [ ] Retrieve top-3 relevant reflections on similar future tasks
- [ ] Inject as context

### Phase 4: Output Validation (Week 4)
- [ ] JSON schema validation on structured outputs
- [ ] Retry on validation failure (max 3)
- [ ] Confidence scoring (schema pass + factual check + consistency)
- [ ] Escalation on low confidence

### Phase 5: Consolidation (Week 5)
- [ ] Nightly background job
- [ ] Extract durable knowledge from sessions
- [ ] Update activation scores
- [ ] Prune low-activation memories
- [ ] Daily growth report

### Phase 6: Confidence Calibration (Week 6)
- [ ] Track (confidence, outcome) pairs
- [ ] Compute calibration curve
- [ ] Adjust confidence scoring per task type
- [ ] Set task-specific escalation thresholds

### Phase 7: Activation Memory (Week 7)
- [ ] Add recency + frequency to Mnemosyne retrieval
- [ ] Learn retrieval weight vector from outcomes (RPE)
- [ ] Personalize memory retrieval to user's task patterns

### Phase 8: Tiered Routing (Week 8)
- [ ] Hard-rule routing (skill match → Layer 0, mechanical → Layer 2, novel → Layer 3)
- [ ] Tool scoping per task (5-9 tools max)
- [ ] Model selection per tier (local 7B → cheap API → expensive API)
- [ ] Escalation triggers (confidence < threshold → escalate)

---

## The Vision

A user installs the baby AGI. It knows nothing. Over weeks, it becomes the world's foremost expert on THAT user's workflow. It has skills for their exact tasks, memories of their exact preferences, reflections from their exact failures, and calibration tuned to their exact confidence thresholds.

No other agent system can match this because no other agent system is personalized at the harness level. They're all general-purpose. The baby AGI is **specifically yours**.

And because knowledge is portable (UAKF), you can export your grown agent's knowledge and import it into a new system without losing years of investment. Your agent's brain is transferable.

This is the agent that grows with you. Literally.