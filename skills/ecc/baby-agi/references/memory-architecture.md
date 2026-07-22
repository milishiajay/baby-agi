# Baby AGI Memory Architecture: 6-Store Design

## The Problem We're Solving

Hermes currently has:
- MEMORY.md capped at 4000 chars (constantly full, important facts evicted)
- USER.md capped at 2000 chars
- Mnemosyne with semantic-only retrieval (no recency/frequency weighting)
- Session DB with raw logs (no consolidation, no cross-session awareness)
- Memory written on session close or manually (not real-time)

This causes: **forgetting** (cap evicts facts), **hallucination** (no validation/calibration), **cross-session blindness** (new chat doesn't know about old chat).

## The 6 Memory Stores

### Store 1: Working Memory (Context Window)
- **What**: Current conversation + active context. Session-scoped.
- **Hermes equivalent**: Context window with compression.
- **Changes**: None for storage. Changes are in what gets INJECTED (controlled by retrieval pipeline).

### Store 2: Hot Memory (Always In Context)
- **What**: 50-100 facts needed in almost every session. User profile, environment, active projects, preferences.
- **Current equivalent**: MEMORY.md + USER.md (capped at 4000 chars each).
- **Problem**: 4000 chars is too small. Should be structured DB, not flat markdown.
- **Design**: Structured JSON files in `~/.hermes/memories/hot/`:
  - `user-profile.json` (stable, rarely changes)
  - `environment.json` (tools, infrastructure, costs)
  - `active-projects.json` (what's being worked on NOW)
  - `preferences.json` (how user likes things done)
  - `index.json` (tagged, searchable index)
- **Retrieval**: Inject ALL at session start. No search needed — small enough to fit.
- **Growth**: Consolidation promotes facts from warm → hot when access_count exceeds threshold.

Entry schema:
```json
{
  "id": "fact-001",
  "content": "User has BSc CS from UVic (2021-2025)",
  "category": "user_profile | environment | project | preference",
  "tags": ["education", "uvic", "cs"],
  "confidence": 1.0,
  "source": "user_statement",
  "created": "2026-07-15T10:00:00Z",
  "last_accessed": "2026-07-22T14:00:00Z",
  "access_count": 23,
  "importance": 0.95,
  "activation": 0.88
}
```

### Store 3: Warm Memory (Retrieval-Based)
- **What**: Large store of everything learned. Thousands of entries. Needs retrieval.
- **Current equivalent**: Mnemosyne (vector + FTS5 + importance) + session DB.
- **Design**: Merge Mnemosyne and session DB into unified store with activation scoring.

SQL schema:
```sql
CREATE TABLE memories (
  id TEXT PRIMARY KEY,
  content TEXT,
  type TEXT,  -- 'fact' | 'episode' | 'reflection' | 'lesson'
  category TEXT,
  tags TEXT,  -- JSON array
  source TEXT,
  confidence REAL,
  importance REAL,
  embedding BLOB,  -- int8 quantized
  created TEXT,
  last_accessed TEXT,
  access_count INTEGER DEFAULT 0,
  activation REAL DEFAULT 0
);
CREATE VIRTUAL TABLE memories_fts USING fts5(content, tags);
```

### Store 4: Procedural Memory (Skills)
- **What**: 436+ SKILL.md files. How to do things.
- **Current**: Already good — skills have triggers, steps, pitfalls, verification.
- **Changes needed**:
  1. Success-rate tracking (success_rate, times_executed fields)
  2. Auto-compilation (after 3 successful executions with low variance)
  3. Staleness detection (unused 90 days → flag for review, <50% success → flag for debug)
  4. Skill retrieval (vector similarity on trigger descriptions, route to skill if confidence > 0.8)

### Store 5: Reflection Buffer (NEW — Reflexion)
- **What**: Self-critiques from failures. What went wrong, what to try next.
- **Current**: Does not exist in Hermes.
- **SQL schema**:
```sql
CREATE TABLE reflections (
  id TEXT PRIMARY KEY,
  task_description TEXT,
  what_went_wrong TEXT,
  what_to_try_next TEXT,
  retrieval_cues TEXT,
  created TEXT,
  times_retrieved INTEGER DEFAULT 0,
  last_retrieved TEXT,
  embedding BLOB
);
```
- **Storage trigger**: After any task failure or user correction.
- **Retrieval trigger**: Before starting a new task, embed task description, search reflections, inject top 3 as context.

### Store 6: Calibration Store (NEW — RPE Learning)
- **What**: Records of expected vs actual outcomes. Calibrates confidence.
- **SQL schema**:
```sql
CREATE TABLE outcomes (
  id TEXT PRIMARY KEY,
  task_type TEXT,
  task_description TEXT,
  action_taken TEXT,
  expected_outcome TEXT,
  actual_outcome TEXT,
  success BOOLEAN,
  rpe REAL,
  confidence_at_time REAL,
  model_used TEXT,
  cost_usd REAL,
  duration_seconds REAL,
  created TEXT
);
CREATE TABLE calibration (
  task_type TEXT PRIMARY KEY,
  total_executions INTEGER,
  success_rate REAL,
  avg_confidence REAL,
  actual_success_rate REAL,
  calibration_offset REAL,
  auto_execute_threshold REAL,
  ask_human_threshold REAL
);
```
- **Growth**: Every task outcome logged. Periodically update calibration: if avg_confidence > actual_success_rate → overconfident → raise thresholds.

## Activation-Based Retrieval (ACT-R Inspired)

```python
def retrieve(query, top_k=10):
    semantic_scores = vector_search(query, top_k=top_k*3)
    fts_scores = fts5_search(query, top_k=top_k*3)
    
    for mem in candidates:
        time_since = now() - mem.last_accessed
        base_activation = log(sum(1 / (time_since_j ** decay_rate) for each past access j))
        recency = exp(-time_since / recency_halflife)
        frequency = log(1 + mem.access_count)
        importance = mem.importance
        
        mem.activation = (
            w_semantic * semantic_scores[mem.id] +
            w_recency * recency +
            w_frequency * frequency +
            w_importance * importance
        )
    
    return sorted(candidates, key=lambda m: m.activation, reverse=True)[:top_k]
```

Weight vector (w_semantic, w_recency, w_frequency, w_importance) is **personalized** via RPE learning:
- If retrieved memories were helpful → increase weights of signals that found them
- If unhelpful → decrease those weights
- Converges to what works for THIS user over weeks

## Consolidation Engine (Sleep Learning)

Runs as cron job at 3am daily:
1. Read all sessions from past 24 hours
2. Extract new facts → warm memory
3. Extract reflections from failures → reflection buffer
4. Check for skill compilation candidates (3+ successes, low variance → compile)
5. Update activation scores for ALL memories
6. Prune low-activation memories (demote to cold storage, don't delete)
7. Promote warm → hot when access_count exceeds threshold
8. Update calibration per task type
9. Update retrieval weights (RPE learning)
10. Generate daily growth report

## The Retrieval Pipeline (What Gets Into Context)

At session start:
1. Inject ALL hot memory (~50-100 entries)
2. Search procedural memory for matching skill trigger
3. Search reflection buffer for similar past failures (top 3)
4. Search warm memory (activation-weighted, top 10)
5. Check calibration for this task type
6. Compose: [HOT MEMORY] + [SKILL] + [REFLECTIONS] + [WARM MEMORY] + [CALIBRATION WARNING]

## Implementation as Hermes Components

All buildable without modifying Hermes core:
- Hot memory: Python script reading/writing structured JSON in `~/.hermes/memories/hot/`
- Warm memory: Extend Mnemosyne SQLite with activation, access_count, last_accessed columns
- Reflection buffer: New SQLite table in Mnemosyne DB
- Calibration store: New SQLite table in Mnemosyne DB
- Consolidation: Cron job (no_agent=False) at 3am daily
- Retrieval pipeline: Python script called at session start (hook or skill)
- Skill tracking: Python script reading session DB, updating skill metadata

**Key insight**: Mnemosyne already has the right infrastructure (SQLite + vector + FTS5). Extend it, don't replace it.