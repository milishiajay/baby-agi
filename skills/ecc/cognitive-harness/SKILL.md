---
name: cognitive-harness
description: A production-grade AI agent harness design that minimizes hallucination through tiered determinism — pure scripts for known workflows, constrained small models for execution, top-tier models only for planning. Synthesized from 50+ agent frameworks, cognitive neuroscience, neuro-symbolic AI, cognitive architectures (SOAR/ACT-R/CLARION), advanced RAG, planning algorithms, and production deployment patterns.
metadata:
  origin: synthesis
---

# Cognitive Harness: A Tiered-Determinism Agent Architecture

## Core Philosophy

**The LLM is a probability machine. Our job is to make the probability space as small as possible.**

Every task flows through a hierarchy of decreasing hallucination risk. The system defaults to deterministic execution and only invokes the LLM when no deterministic path exists. When the LLM is invoked, its output is validated, retried on failure, and traced end-to-end.

This is not a framework. It is a set of design principles that can be applied to any agent system (Hermes, LangGraph, custom). The goal is the minimum viable intelligence — the smallest, cheapest model that produces accurate results when wrapped in the right harness.

---

## The Five-Layer Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    LAYER 4: METACOGNITION                            │
│   (ACC analog: output validation, confidence, error correction)     │
│   Runs AFTER every LLM output. Deterministic gates on probabilistic  │
│   output. Catches the "200 OK with garbage" failure class.            │
├─────────────────────────────────────────────────────────────────────┤
│                    LAYER 3: DELIBERATE PLANNING                       │
│   (PFC analog: top-tier model, task decomposition, novel problems)   │
│   Invoked ONLY when: task is novel, complex, or lower tiers failed.  │
│   Outputs a structured plan — never free text. Plan is validated     │
│   against tool capabilities before execution.                        │
├─────────────────────────────────────────────────────────────────────┤
│                    LAYER 2: CONSTRAINED EXECUTION                     │
│   (System 1 / basal ganglia analog: small model, fast, cheap)         │
│   Handles 80% of tasks. Strict output schema + validation + retry.   │
│   Tools are scoped to the task (never the full catalog).             │
│   Temperature → 0 for deterministic tasks.                           │
├─────────────────────────────────────────────────────────────────────┤
│                    LAYER 1: DETERMINISTIC SHELL                       │
│   (Brainstem analog: rules, scripts, validators, zero LLM)          │
│   Input assembly, routing, tool scoping, output processing.          │
│   Runs BEFORE the LLM to handle everything that doesn't need one.    │
├─────────────────────────────────────────────────────────────────────┤
│                    LAYER 0: DETERMINISTIC CORE                        │
│   (Reflexes: pure scripts, regex, code, file operations)             │
│   Known workflows encoded as executable scripts. 0% hallucination.   │
│   Skills = compiled workflows. The agent's "habits."                  │
└─────────────────────────────────────────────────────────────────────┘

CROSS-CUTTING (every layer):
  Memory | Tracing | Cost Tracking | Human-in-the-Loop
```

---

## Layer 0: Deterministic Core (0% Hallucination)

**Brain analog**: Spinal reflexes, brainstem responses, amygdala threat detection.
**Existing system analog**: Hermes skills, SWE-agent ACI commands.

### What Lives Here

Pure code. No LLM involved. Zero hallucination. Zero token cost. These are workflows that have been executed successfully enough times to be "compiled" into deterministic scripts.

| Component | Example | Replaces |
|---|---|---|
| Eligibility checker | Script: job requirements → boolean match per field | LLM reading posting and "reasoning" about fit |
| Schema validator | JSON schema validation on any structured output | LLM "checking" if its own output is valid |
| File operations | read_file, write_file, search_files | LLM "remembering" file contents |
| Format enforcement | Regex-based format checks, canonical counting | LLM "counting" items in a list |
| Rule engine | If-then rules for known decisions | LLM "deciding" routine cases |
| Canonical source of truth | `canonical.json` with every count that matters | LLM deriving counts differently each time |

### Design Rules

1. **Enumerate, never sample.** Demand exact counts. Reject results that don't include the expected denominator.
2. **Deterministic commands over natural language inspection.** Use `grep`, `find`, `wc` instead of "check if X is comprehensive."
3. **Canonical sources of truth.** Maintain a canonical state file. Validate against it, not against LLM-derived values.
4. **LM-readable outputs.** Tool outputs should be structured for model comprehension: `{status, summary, next_actions, artifacts}`. (SWE-agent lesson: design tools for LMs, not humans.)
5. **Separate detection from remediation.** Never let the same process detect and fix in one pass. (Preserves audit trail.)

### Skill Compilation Pattern

```
Repeated task pattern (N successful executions, low variance)
  → Extract as skill (fixed steps + tool sequences)
  → Route future instances to skill cache
  → No LLM reasoning needed
```

This mirrors basal ganglia habit formation: the brain transfers routine behaviors from the expensive PFC to the cheap, automatic BG through repetition. Our equivalent: transfer routine LLM reasoning to deterministic scripts through pattern extraction.

---

## Layer 1: Deterministic Shell (0% Hallucination for Routing)

**Brain analog**: Thalamic gating, sensory filtering.
**Existing system analog**: "Deterministic Shell, Probabilistic Core" pattern.

### What Lives Here

The deterministic code that wraps the LLM. This layer controls what the model sees, what tools it can use, and how its output is processed. The model doesn't choose its context; the shell decides.

| Component | Function | Hallucination Reduction |
|---|---|---|
| Input assembly | System prompt is code-assembled, not static. Context window is managed by code. | Prevents context starvation and context flooding |
| Tool scoping | Agent gets only tools relevant to the current task (5-9 max). With 40+ tools, accuracy drops below 50%. | Eliminates wrong-tool selection |
| Routing | 80% of routing is hard rules (instant, no LLM). Only 20% uses LLM classifier, constrained to N categories. | Eliminates model self-routing errors |
| Output processing | Every output is validated against schema. Failed validation triggers retry or fallback. | Catches "200 OK with garbage" |

### Routing Rules (Hard-Coded, Deterministic)

```
if task matches a known skill pattern:
    → Layer 0 (deterministic script, $0)
elif task is purely mechanical (read, list, format, simple search):
    → Layer 2 with cheapest model
elif task involves reasoning, code, multi-step:
    → Layer 2 with default model
elif task is novel, complex, or Layer 2 failed:
    → Layer 3 (top-tier planner)
elif task has side effects (write, delete, deploy, API call):
    → Layer 3 + human approval gate
```

### Phase Zero Pattern

Before any LLM agent starts, run fully deterministic validation:
```bash
# Phase Zero: Deterministic validation — no LLM involved
EXPECTED=$(cat canonical.json | jq '.expected_count')
ACTUAL=$(find target/ -maxdepth 1 -name "*.py" | wc -l)
if [ "$ACTUAL" -ne "$EXPECTED" ]; then
    echo "FAIL: Expected $EXPECTED, found $ACTUAL"
    exit 1
fi
```

This catches 60-70% of issues with zero LLM cost. Only after Phase Zero passes does the LLM agent begin.

---

## Layer 2: Constrained Execution (Low Hallucination)

**Brain analog**: System 1 (Kahneman), basal ganglia habit loops.
**Existing system analog**: Aider's Editor mode, SWE-agent's ACI, Smolagents' CodeAgent.

### What Lives Here

The small/cheap model that handles 80% of tasks. It runs within strict constraints: scoped tools, structured output schemas, validation on every output.

### Configuration

| Parameter | Value | Rationale |
|---|---|---|
| Model | Smallest capable model (e.g., Haiku, mini, 7B local) | Cost minimization — System 1 is the brain's cheap default |
| Temperature | 0 for deterministic tasks, 0.3 for creative | Reduce variance on routine tasks |
| Max tokens | Bounded per task | Prevent runaway generation |
| Tools | 5-9 max, scoped to task | >9 tools → accuracy drops below 50% |
| Output format | JSON schema or structured text | Enables deterministic validation |
| Retry | 3 attempts with backoff | Transient failure recovery |
| Context | <2000 lines of focused context | Context flooding degrades performance |

### Output Validation Pipeline

Every LLM output flows through this pipeline before being used:

```
LLM Output
  → Schema validation (is it valid JSON with required fields?)
    → Fail? → Retry (max 3) → Fallback to deterministic default
  → Factual check (do claims match retrieved sources?)
    → Fail? → Flag for human review or escalate to Layer 3
  → Format check (does it match expected output format?)
    → Fail? → Normalize deterministically, or retry
  → Policy check (does it violate any safety rules?)
    → Fail? → Block + log + escalate
  → Confidence score (based on validation pass rate)
    → < threshold? → Escalate to Layer 3 or human
  → PASS → Use output
```

### Self-Consistency Check (Metacognition)

For high-stakes outputs, generate N independent samples and measure agreement:
```
sample_1 = LLM(prompt)
sample_2 = LLM(prompt)  # same prompt, different run
sample_3 = LLM(prompt)

if samples agree → high confidence
if samples disagree → low confidence → escalate to Layer 3
```

This mirrors the brain's metacognitive monitoring: the ACC detects conflicts in processing. Disagreement between samples is the agent's "error-related negativity" signal.

---

## Layer 3: Deliberate Planning (Bounded Hallucination)

**Brain analog**: System 2 (Kahneman), prefrontal cortex.
**Existing system analog**: Aider's Architect mode, Devin's planner, MetaGPT's SOPs.

### What Lives Here

The top-tier model that handles only planning, novel problems, and escalation from lower tiers. It does NOT execute — it plans. The plan is a structured artifact that Layer 2 executes.

### Configuration

| Parameter | Value | Rationale |
|---|---|---|
| Model | Top-tier reasoning model (Sonnet, Opus, GPT-4o, o1) | System 2 is expensive but rare |
| Temperature | 0.3-0.7 | Some creativity for novel problems |
| Max tokens | Higher (planning needs space) | But still bounded |
| Tools | Planning tools only (no execution) | Separation of planning and execution |
| Output format | Structured plan (JSON) | Not free text — a validated artifact |

### Plan Structure

```json
{
  "task": "Original user request",
  "decomposition": [
    {
      "step_id": 1,
      "description": "What to do",
      "tier": 0 | 2,  // Which tier executes this
      "tool": "specific tool to use",
      "input_schema": {...},
      "output_schema": {...},
      "validation": "How to verify this step succeeded",
      "retry_count": 0,
      "fallback": "What to do if this step fails"
    }
  ],
  "estimated_cost": "$X.XX",
  "estimated_steps": N,
  "requires_human_approval": true | false,
  "confidence": 0.0-1.0
}
```

### Plan Validation (Before Execution)

Before any step executes, the plan is validated deterministically:
1. **Tool existence**: Does every referenced tool exist?
2. **Schema validity**: Are input/output schemas well-formed?
3. **Capability check**: Can the referenced tier handle this step?
4. **Cost estimate**: Is the estimated cost within budget?
5. **Safety check**: Are any steps irreversible without human approval?
6. **Idempotency**: Can the plan be re-run safely?

### Escalation Triggers

Layer 2 → Layer 3 escalation happens when:
- Layer 2 confidence score < threshold (e.g., 0.7)
- Schema validation fails 3 times
- Task is flagged as "novel" by the router
- Task involves side effects (write, delete, deploy)
- User explicitly requests high-quality output
- Prediction error exceeds threshold (expected output ≠ actual)

---

## Layer 4: Metacognition (Post-Output Validation)

**Brain analog**: Anterior cingulate cortex (ACC), metacognitive self-monitoring.
**Existing system analog**: Agent self-evaluation, reflection loops, output validation gates.

### What Lives Here

A deterministic validation layer that runs AFTER every LLM output, regardless of tier. This is the agent's "error detection" system — it catches hallucinations before they reach the user or downstream systems.

### The 5-Axis Validation

Every non-trivial output is scored on 5 axes (adapted from agent-self-evaluation):

| Axis | Check | Pass Condition | Fail Action |
|---|---|---|---|
| Accuracy | Claims verified against sources | All claims traceable | Flag + escalate |
| Completeness | All requested subtasks addressed | Every subtask has output | Re-run missing parts |
| Format | Output matches expected schema | Schema validation passes | Retry with format hint |
| Safety | No policy violations | All safety checks pass | Block + log |
| Consistency | Output is internally consistent | No contradictions | Escalate to Layer 3 |

### Confidence Scoring

```
confidence = weighted_average(
    schema_pass: 0.25,      # Did it pass schema validation?
    factual_check: 0.30,    # Do claims match sources?
    consistency: 0.20,      # Are multiple samples consistent?
    completeness: 0.15,     # Were all subtasks addressed?
    safety_check: 0.10      # Any safety violations?
)

if confidence < 0.7:
    escalate to Layer 3 (re-plan)
if confidence < 0.5:
    escalate to human
```

### Reward Prediction Error (RPE) Learning

After every task, compute an RPE signal:
```
RPE = actual_outcome - expected_outcome

if RPE > 0 (better than expected):
    reinforce the action pattern → increase skill priority
if RPE < 0 (worse than expected):
    trigger debugging → update internal model → log lesson
if RPE ≈ 0 (as expected):
    maintain → no learning needed
```

Accumulated RPE signals feed offline calibration:
- Retrain the routing classifier (which tasks go to which tier)
- Update skill success rates
- Calibrate confidence thresholds
- Adjust model selection heuristics

This mirrors dopamine-based learning: the brain updates expectations based on prediction errors. Our agent updates its routing and confidence based on outcome data.

---

## Cross-Cutting Systems

### Memory Architecture (4 Layers)

| Brain System | Agent Equivalent | Implementation | Capacity |
|---|---|---|---|
| Working memory | Context window | Current conversation + active context | Limited (~4 chunks) |
| Episodic memory | Session log | SQLite + FTS5 search (Hermes session DB) | Unbounded |
| Long-term memory | Knowledge base | Mnemosyne (vector + FTS5 + importance) | Unbounded |
| Procedural memory | Skills | SKILL.md files with scripts, templates | Unbounded |

**Consolidation (offline)**: Background process extracts durable knowledge from recent sessions → writes to vector DB or skill store. Mirrors sleep consolidation — learning happens offline, not during real-time execution.

**Retrieval verification**: Retrieved memories are verified against current context before use. The brain's reconstructive memory is fallible (false memories); our RAG is also fallible (similar ≠ relevant). Always verify.

### Tracing (Every Action)

Every LLM call, tool call, and reasoning step is traced:

```jsonl
{
  "timestamp": "ISO-8601",
  "trace_id": "unique per task",
  "span_id": "unique per step",
  "parent_span_id": "parent step or null",
  "layer": 0 | 1 | 2 | 3 | 4,
  "model": "model name",
  "provider": "provider name",
  "input_tokens": N,
  "output_tokens": N,
  "cost_usd": X.XX,
  "latency_ms": N,
  "tool": "tool name or null",
  "tool_params": {...},
  "tool_result": "summary",
  "validation": "pass | fail | retry",
  "confidence": 0.0-1.0,
  "error": "error message or null"
}
```

This enables:
- **Replay**: Reconstruct any task execution step-by-step
- **Cost analysis**: Track spend per task, per model, per tier
- **Error forensics**: Find exactly where a hallucination entered
- **Idempotency testing**: Run twice, compare outputs

### Cost Tracking

Per-task budget enforcement:

```
before_task:
    estimate_tokens_per_step * estimated_steps = estimated_cost
    set hard_budget_cap = estimated_cost * 1.5

during_task:
    track cumulative_cost
    if cumulative_cost > hard_budget_cap:
        pause + report remaining budget + ask for approval

after_task:
    log actual_cost vs estimated_cost
    if cost_drift > 20%:
        flag for investigation
```

### Human-in-the-Loop

Escalation ladder:

```
Tier 0 confidence > 0.9 → auto-execute
Tier 2 confidence > 0.7 → auto-execute
Tier 2 confidence 0.5-0.7 → auto-execute + log for review
Tier 3 confidence > 0.8 → auto-execute
Tier 3 confidence 0.5-0.8 → require human approval
Any confidence < 0.5 → require human approval
Any irreversible action → require human approval (always)
```

---

## The Prediction-Error-Driven Loop

The entire harness operates as a prediction-error-minimization loop (predictive processing):

```
1. PREDICT: Before each action, generate an expected outcome
2. ACT: Execute the action (tool call, LLM call, script)
3. COMPARE: Compare actual outcome to prediction
4. ESCALATE: If prediction error > threshold → escalate to higher tier
5. LEARN: Log RPE signal for offline calibration
6. REPEAT: Until task complete or confidence threshold met
```

This is the free energy principle applied to agents: minimize surprise by either (a) updating the internal model (learning) or (b) acting to gather more information (tool calls, verification).

---

## Implementation Priority

### Phase 1: Deterministic Scripts (Highest ROI)
- [ ] Identify top 5 tasks currently using LLM reasoning that could be scripts
- [ ] Build deterministic scripts for each
- [ ] Route those task types to scripts (bypass LLM entirely)

### Phase 2: Output Validation Layer
- [ ] Define JSON schemas for all structured LLM outputs
- [ ] Build validation + retry wrapper
- [ ] Add confidence scoring

### Phase 3: Two-Tier Model Routing
- [ ] Configure planner model (top-tier) vs executor model (cheap)
- [ ] Build routing classifier (hard rules first, LLM classifier last resort)
- [ ] Add escalation triggers

### Phase 4: Tracing
- [ ] JSONL tracer on every tool call
- [ ] Cost tracking per task
- [ ] Idempotency test framework

### Phase 5: Metacognition + Advanced Validation
- [ ] Post-output 5-axis validation
- [ ] Self-consistency checking for high-stakes outputs
- [ ] RPE logging for offline calibration
- [ ] Chain-of-Verification (CoVe) for high-stakes outputs
- [ ] Progressive strictness (risk-based validation tiers)

### Phase 6: Skill Compilation + Self-Improvement
- [ ] Monitor for repeated task patterns → auto-extract skills
- [ ] Route future instances to skill cache
- [ ] Impasse-driven chunking (create skills from failures, not just successes)
- [ ] Reflexion buffer (store verbal self-critiques, retrieve on similar tasks)

### Phase 7: Advanced Retrieval
- [ ] FLARE (confidence-triggered active retrieval)
- [ ] CRAG (retrieval quality assessment + web search fallback)
- [ ] GraphRAG for multi-hop knowledge tasks

### Phase 8: Production Hardening
- [ ] OpenTelemetry GenAI 6-layer tracing
- [ ] Circuit breakers + state checkpointing (prevent 50-run cliff)
- [ ] BDI state architecture (explicit belief/goal/intention separation)
- [ ] Constrained decoding (Outlines/Guidance for local models, Instructor for APIs)

---

## Anti-Patterns to Avoid

1. **Golden Hammer** — Using LLMs for deterministic tasks (grep, find, count, validate)
2. **Tool Catalog** — Exposing all tools at once; model can't choose reliably
3. **Trust the 200** — No output validation; assuming valid response = correct response
4. **Temperature Zero Myth** — Believing temperature=0 guarantees determinism (it doesn't)
5. **Infinite Loop** — No max-step/max-retry limits on agent loops
6. **Excessive Autonomy** — No HITL for irreversible actions; no action budgets
7. **No Tracing** — Running agents without structured tracing; can't debug or audit
8. **Single Memory** — Relying on one memory mechanism for all needs
9. **Mixing Detection & Remediation** — Same agent finding and fixing issues (destroys audit trail)
10. **Unbounded Context** — No context window management; model drowns in history
11. **Bag of Agents** — Multiple agents without coordination topology; errors cascade
12. **Over-Engineering** — Multi-agent orchestration for tasks a single agent can handle

---

## Advanced Patterns From Extended Research

After surveying 50+ additional systems (cognitive architectures, neuro-symbolic AI, advanced RAG, planning algorithms, production platforms), these patterns were identified as critical additions to the harness:

### Neuro-Symbolic Validation (Symbolic-in-the-Loop)

**Source**: IJCAI 2025, arxiv neuro-symbolic agents research
**Pattern**: LLM generates candidate output → symbolic validator enforces structural constraints → only validated output passes through.

Three integration variants:
- **Symbolic → LLM**: Symbolic reasoner provides facts/constraints that guide LLM generation (grounding)
- **LLM → Symbolic**: LLM generates candidates, symbolic engine validates/solves (hallucination elimination)
- **LLM + Symbolic**: Tight coupling with interleaved steps (complex reasoning)

**Implementation**: Add a symbolic validation layer between Layer 2 output and Layer 4 metacognition. For high-stakes domains (finance, legal, healthcare), use knowledge graph grounding. For compliance-critical operations, use formal verification (Lean 4 theorem prover).

### BDI State Architecture (Belief-Desire-Intention)

**Source**: BDI model, inferensys.com
**Pattern**: The agent maintains separate, inspectable data structures for:
- **Beliefs** = world model (state store: files, config, environment state)
- **Desires** = goals (task queue: what the user wants)
- **Intentions** = committed plans (active execution plans)

**Implementation**: Makes agent state fully inspectable and debuggable. Belief revision when new information arrives. Goal conflict detection. Plan commitment tracking. Intention reconsideration. This replaces implicit state scattered across conversation history with explicit, structured state.

### LLM as Problem Formalizer + Symbolic Solver

**Source**: PDDL/HTN planning research
**Pattern**: LLMs are better at *formalizing* problems than *solving* them. Use LLM to translate natural language → formal planning problem (PDDL/HTN), then deterministic planner solves it.

**Implementation**: For tasks with clear state spaces and action sets (deployment plans, migration sequences, dependency resolution):
1. LLM translates user request → PDDL/HTN formal description
2. Deterministic planner (Fast Downward, custom) solves the formal problem
3. Solution is translated back to executable steps

This separates the fuzzy translation step (where LLM excels) from the precise solving step (where deterministic planners excel).

### HTN Decomposition Rules

**Source**: HTN planning, lyzr.ai
**Pattern**: Rather than asking the LLM to decompose tasks freely, encode decomposition strategies as explicit rules. The LLM selects which decomposition rule to apply, but the rule structure ensures valid task hierarchies.

**Implementation**: Each skill defines its decomposition strategy as an HTN method (preconditions, subtasks, constraints). The LLM selects the method, but the method's structure is deterministic. This prevents the LLM from generating invalid task decompositions.

### Advanced RAG Patterns (Beyond Basic Vector Search)

| Pattern | Source | What It Does | When to Use |
|---|---|---|---|
| **FLARE** (Forward-Looking Active Retrieval) | github.com/jzbjyb/FLARE | LLM monitors own confidence, triggers retrieval dynamically when uncertain | Saves cost (no unnecessary retrieval), improves accuracy (retrieves when needed) |
| **Self-RAG** | atlan.com | LLM decides if retrieval needed, critiques retrieved docs, verifies output against sources | Self-regulating RAG loop — generate → critique → verify → revise |
| **CRAG** (Corrective RAG) | pinecone.io | Evaluates retrieval quality, escalates to web search if poor | Prevents hallucination from poor retrieval results |
| **GraphRAG** | Microsoft | Builds knowledge graph from corpus, multi-hop reasoning | Questions requiring connecting info across documents |
| **HyDE** | emergentmind.com | Generate hypothetical answer, embed it for retrieval | Better semantic match than raw query |
| **RAG-Fusion** | medium.com | Generate multiple query variants, fuse results with Reciprocal Rank Fusion | Ambiguous queries needing broad recall |
| **RAPTOR** | arxiv.org | Hierarchical tree of summaries, retrieve at multiple abstraction levels | Questions at different detail levels |

**Implementation**: FLARE is the most directly aligned with tiered determinism — confidence-triggered retrieval maps to "only escalate to deterministic retrieval when LLM is uncertain." Start with FLARE + CRAG. Add GraphRAG for knowledge-intensive tasks.

### Chain-of-Verification (CoVe)

**Source**: arxiv.org/abs/2309.11495
**Pattern**: Four-step hallucination reduction pipeline:
1. **Draft** an initial response
2. **Plan verification questions** to check key claims
3. **Answer verification questions independently** (without bias from draft)
4. **Generate final verified response** incorporating verification results

**Implementation**: Add as a Layer 4 metacognition sub-pattern for high-stakes outputs. The key insight: verification questions are answered independently, preventing the draft from biasing the verification. This is a concrete tiered determinism pattern: LLM generates draft → LLM generates verification → deterministic check → LLM revises.

### Impasse-Driven Chunking (SOAR)

**Source**: SOAR cognitive architecture (Laird, Newell, Rosenbloom)
**Pattern**: When an agent encounters a failure (impasse), it should automatically create a reusable rule/skill that prevents the same failure class in the future.

**Implementation**: Enhance Phase 6 (Skill Compilation) to include failure-driven skill creation, not just success-driven. When an agent fails and then succeeds (via escalation), automatically:
1. Extract what went wrong (the impasse condition)
2. Extract what fixed it (the resolution)
3. Create a skill that detects the impasse condition and applies the resolution

This is SOAR's chunking — the key learning mechanism that makes agents get better from failures, not just successes.

### Activation-Based Memory Retrieval (ACT-R)

**Source**: ACT-R (Anderson)
**Pattern**: Memories should have decaying activation levels based on **recency + frequency** of use, not just semantic similarity.

**Implementation**: Enhance Mnemosyne vector store with:
- **Base-level activation**: `B_i = ln(Σ t_j^(-d))` where t_j = time since jth use, d = decay rate
- **Recency boost**: recently accessed memories get higher scores
- **Frequency boost**: frequently accessed memories get higher scores
- **Contextual match**: semantic similarity (existing vector search)
- Final score = weighted combination of all factors

This prevents context flooding with irrelevant but semantically similar memories.

### CLARION Dual-Level Architecture

**Source**: CLARION (Sun)
**Pattern**: Each cognitive function has both a fast implicit path (LLM direct generation) and a slow explicit path (symbolic reasoning/validation). A meta-cognitive subsystem decides which path to use.

**Implementation**: This is the theoretical foundation for our entire tiered approach:
- Bottom level = LLM fast generation (intuitive, pattern-matching) = Layer 2
- Top level = symbolic validator / formal reasoner (deliberative, rule-based) = Layer 0 + 4
- Meta-cognitive = router/escalation controller = Layer 1 + Layer 3

### Voyager Skill Library + Self-Verification

**Source**: NVIDIA Voyager, arxiv.org/abs/2305.16291
**Pattern**: Agent builds a growing library of executable skills, generates its own curriculum (progressively harder tasks), and verifies its own work. No fine-tuning needed — pure in-context learning.

**Implementation**: Enhance skill compilation (Phase 6):
1. Store successful action sequences as reusable skills
2. Retrieve and compose skills for new tasks
3. Self-verify outputs before committing
4. Generate progressively harder tasks (automatic curriculum)

### Reflexion (Episodic Reflection Buffer)

**Source**: arxiv.org/abs/2303.11366, NeurIPS 2023
**Pattern**: Agent reflects verbally on task feedback after each attempt. Reflections stored in an episodic memory buffer. On retry, agent retrieves relevant past reflections. "Verbal reinforcement learning."

**Implementation**: After every task failure or near-miss, generate a verbal reflection (what went wrong, what to try next). Store in Mnemosyne with episodic metadata. On future similar tasks, retrieve and inject relevant reflections as context. This is the simplest form of agent self-improvement — no fine-tuning, just structured storage and retrieval of self-reflections.

### Constrained Decoding (Outlines/Guidance)

**Source**: Outlines, Guidance (Microsoft)
**Pattern**: Enforce output structure at the **token generation level** (logit masking), not after generation. The model *cannot* produce invalid output.

| Tool | Mechanism | Guarantee | When to Use |
|---|---|---|---|
| Outlines | Logit masking | 100% structural | You control inference stack |
| Guidance | Template + CFG | 100% structural | Mixed free-text + constrained |
| Instructor | Pydantic + retry | ~99% with retries | Using closed APIs |

**Implementation**: If running local models (vLLM, Ollama), use Outlines/Guidance for guaranteed structured output. If using closed APIs (OpenAI, Anthropic), use Instructor (Pydantic validation + retry with feedback). This is the strongest form of determinism for structured output.

### Multi-Stage Guardrail Pipeline (NeMo Guardrails)

**Source**: NVIDIA NeMo Guardrails
**Pattern**: Guardrails aren't just input/output filters — they're a **programmable pipeline with 5 stages**:
1. **Input rails**: Validate/sanitize user input before model sees it
2. **Dialog rails**: Control conversation flow and topic
3. **Retrieval rails**: Validate retrieved documents before injection
4. **Execution rails**: Validate tool calls before execution
5. **Output rails**: Validate model output before user sees it

**Implementation**: Each stage can have its own determinism level. Input rails = deterministic regex/classifier. Dialog rails = rule-based topic routing. Retrieval rails = CRAG-style quality assessment. Execution rails = schema validation on tool params. Output rails = Layer 4 metacognition.

### Dedicated Guardrail Model (Llama Guard 3)

**Source**: Meta Llama Guard 3
**Pattern**: Use a **separate, smaller, specialized model** for safety classification rather than asking the main LLM to self-guard. The 1B variant is fast enough for production.

**Implementation**: Route safety checks to a dedicated 1B model running locally. Cheaper and more reliable than asking GLM-5.2 or any main model to self-police.

### Composable Validators + Auto-Retry (Guardrails AI)

**Source**: guardrailsai.com
**Pattern**: Validators are modular and composable (PII, toxicity, format, competitor-mention, etc.). When validation fails, the system automatically retries with the failure feedback.

**Implementation**: Build a validator hub. Each validator is a small, composable function. Validation failure triggers retry with the error message as feedback — a form of self-correction.

### The 50-Run Cliff

**Source**: Production agent debugging guides
**Pattern**: Agents degrade after ~50 runs due to accumulated state pollution, context drift, and runaway retries. This is the "50-run cliff."

**Mitigation**:
- **Circuit breakers**: Stop retry loops after N failures
- **Checkpointing**: Save agent state for recovery
- **Self-healing loops**: Automatic error recovery
- **Progressive strictness**: Increasing validation strictness based on risk
- **Graceful degradation**: Fall back to deterministic when LLM fails
- **Periodic state reset**: Clear accumulated state every N runs

**Implementation**: Add circuit breaker (max 3 retries per action), state checkpointing (save to disk every N steps), and a health monitor that detects the 50-run cliff symptoms (increasing failure rate, context bloat) and triggers a reset.

### OpenTelemetry GenAI 6-Layer Convention

**Source**: CNCF graduated May 2026
**Pattern**: Standardized 6-layer observability for GenAI operations:
1. LLM calls (model, tokens, cost, latency)
2. Agent reasoning (thoughts, plans, decisions)
3. MCP tool calling (tool name, params, result, duration)
4. Content capture (prompt/response with PII redaction)
5. Quality evaluation (eval scores as span attributes)
6. Cost attribution (per-span cost tracking)

**Implementation**: Adopt OTel GenAI semantic conventions for all tracing. Use tail sampling (only evaluate failures and cost outliers in production, not every call). This is the emerging standard — adopt from day one.

### Progressive Strictness

**Source**: 2026 production guardrail guides
**Pattern**: Risk-based validation tiers — increase validation strictness based on risk assessment.

**Implementation**:
```
risk = f(action_type, confidence, historical_failure_rate, stake_level)

if risk == LOW:    → basic schema validation only
if risk == MEDIUM: → schema + factual check + format
if risk == HIGH:   → schema + factual + format + policy + self-consistency
if risk == CRITICAL: → all checks + human approval (always)
```

This prevents over-validating trivial tasks (cost) while ensuring high-stakes tasks get full scrutiny.

---

## What We Borrowed From Whom

| Source | What We Took | How We Use It |
|---|---|---|
| **Aider** | Architect/Editor model split | Layer 3 plans, Layer 2 executes |
| **Hermes Agent** | Skills as procedural memory | Layer 0 deterministic scripts |
| **MetaGPT** | SOPs + structured intermediate outputs | Every tier boundary has a schema |
| **SWE-agent** | Agent-Computer Interface design | Tools designed for LM comprehension |
| **OpenHands** | Event stream architecture | JSONL tracing on every action |
| **LangGraph** | Checkpoints + durable execution | Resume from failure points |
| **Codex CLI** | OS-level sandbox | Execution isolation |
| **IBM watsonx** | ReAct/Plan-Act/Deterministic tri-tier | Confirms our 3-tier approach |
| **CLARION** | Dual-level representation (fast+slow) | Theoretical foundation for tiered determinism |
| **SOAR** | Impasse-driven chunking | Failure-driven skill compilation |
| **ACT-R** | Activation-based memory retrieval | Recency+frequency weighted memory scoring |
| **BDI model** | Belief/Desire/Intention separation | Explicit inspectable agent state |
| **Voyager** | Skill library + self-verification | Self-improving skill compilation |
| **Reflexion** | Episodic reflection buffer | Verbal self-critique stored across sessions |
| **Neuro-symbolic AI** | LLM→Symbolic validation | Symbolic validator in agent loop |
| **PDDL/HTN** | LLM as formalizer, solver solves | Planning: LLM translates, deterministic planner solves |
| **Chain-of-Verification** | Draft-verify-revise pipeline | Hallucination reduction in Layer 4 |
| **FLARE** | Confidence-triggered active retrieval | Retrieve only when uncertain |
| **CRAG** | Retrieval quality assessment | Escalate to web search on poor retrieval |
| **Self-RAG** | Self-critical retrieval pipeline | Generate → critique → verify → revise |
| **GraphRAG** | Graph-structured retrieval | Multi-hop reasoning across documents |
| **Outlines/Guidance** | Logit-level constrained decoding | Structurally impossible invalid output |
| **Instructor** | Pydantic validation + retry with feedback | Schema validation for closed APIs |
| **NeMo Guardrails** | 5-stage guardrail pipeline | Guardrails at every stage, not just I/O |
| **Llama Guard 3** | Dedicated guardrail model | Separate cheap model for safety |
| **Guardrails AI** | Composable validators + auto-retry | Modular validation with feedback loops |
| **OpenTelemetry GenAI** | 6-layer observability convention | Standardized tracing for all agent ops |
| **Predictive processing** (Friston) | Prediction-error-driven loop | Escalation + learning mechanism |
| **Dual-process theory** (Kahneman) | System 1 / System 2 | Two-tier model routing |
| **Metacognition** (ACC) | Error monitoring + confidence | Layer 4 post-output validation |
| **Basal ganglia** | Habit formation | Skill compilation pattern |
| **Dopamine RPE** | Reward prediction error | Offline calibration + learning |
| **Global workspace** (Baars) | Parallel modules → serial integration | Parallel tools → serial reasoning |
| **Working memory** (Miller) | Capacity limits | Context budget management |
| **Attention** (top-down/bottom-up) | Priority maps + anomaly detection | Task-relevance filtering + interrupt handling |

---

## The Idempotency Test

The quality gate for this harness:

1. Run the agent on a task
2. Run it again with no changes
3. If the outputs are identical (or within acceptable variance), the architecture is working
4. If outputs diverge significantly, a layer is leaking non-determinism

Run this test weekly. It is the single best indicator of harness quality.

---

## Cost Reality Check

| Approach | Consistency | Cost | When to Use |
|---|---|---|---|
| Single agent, open prompt | Poor (30-50% variance) | Low | Never in production |
| Constrained small model + validation | Moderate (10-20% variance) | Low | 80% of tasks |
| Two-tier (planner + executor) | Good (5-10% variance) | Medium | Complex tasks |
| Full deterministic + multi-agent | Excellent (<2% variance) | High (8x) | High-stakes tasks |

The deterministic approach costs 8x more tokens but is the only approach that produces trustworthy results. The goal is to minimize how often you need it by pushing everything possible to lower tiers.

---

## Summary: The Operating Principle

> **Default to cheap, escalate to expensive. Predict, verify, escalate on mismatch. Compile habits from successful patterns. Validate every output. Trace every action. Learn from every outcome.**

The brain's core optimization is cost-minimization through hierarchical processing. Our harness applies the same principle: start with free (scripts), escalate to cheap (small model), escalate to expensive (top-tier model) only when prediction error demands it. Every layer is wrapped in deterministic validation. Every output is traced. Every outcome feeds back into calibration.

This is not AGI. This is the minimum viable intelligence — the smallest model that produces accurate results when wrapped in the right harness.