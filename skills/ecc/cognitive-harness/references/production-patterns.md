# Production Agentic System Design Patterns & Anti-Patterns

## Research Summary

Comprehensive catalog of production-grade patterns for agentic AI systems, organized by pattern category. Each entry includes: description, benefits, costs, and when to use. Aligned with the "deterministic-by-default, LLM-as-last-resort" philosophy.

---

## 1. ReAct (Reasoning + Acting)

**Description:** Agent interleaves natural-language reasoning (Thought) with tool actions (Act) and observations (Observe) in a single loop. At each step, the model generates a thought about what to do next, takes an action (tool call), observes the result, and repeats until the task is complete.

**Benefits:**
- Simple to implement; single loop, single model
- Natural exploration of problems with dynamic tool selection
- Good for tasks where the path to solution isn't known in advance
- Transparent reasoning trace for debugging

**Costs:**
- High latency: each step requires an LLM call (sequential)
- High token cost: reasoning tokens accumulate across steps
- Non-deterministic: different runs may take different paths
- Can loop indefinitely or go off-track without guardrails
- No upfront planning; reactive rather than proactive

**When to use:**
- Exploratory tasks where the action space and path are unknown
- Interactive conversational agents
- Tasks with 3-8 steps where the next action depends on the observation
- **NOT** for predictable, multi-step workflows (use Plan-and-Execute instead)
- **NOT** for production pipelines requiring reproducibility

**Anti-patterns:**
- Using ReAct for tasks that could be expressed as a fixed pipeline (the "golden hammer" anti-pattern)
- Unbounded iteration loops without max-step limits
- Allowing the model to choose from >15 tools at once (decision paralysis, wrong-tool selection)

---

## 2. Plan-and-Execute / Plan-and-Solve

**Description:** Decouples planning from execution. A planner (typically a stronger model) generates a complete step-by-step plan upfront, then executor(s) (typically smaller/cheaper models) carry out each step sequentially or in parallel. The plan can be revised mid-execution if steps fail.

**Benefits:**
- **Model routing:** Use top-tier model for planning (1 call), small model for execution (N calls) — major cost savings
- Deterministic execution path once the plan is set
- Parallelizable: independent steps can run concurrently
- Easier to debug: the plan is an artifact you can inspect and validate
- Under OpenTelemetry GenAI semconv, produces clean trace topology: one planner span (high input tokens, low output) followed by N executor spans (uniform size)

**Costs:**
- Upfront planning cost (1 expensive model call)
- Plans can be stale if the environment changes during execution
- Requires plan revision/replanning logic for dynamic environments
- More complex orchestration than ReAct
- Overhead for simple tasks where ReAct would suffice

**When to use:**
- Multi-step tasks with 5+ steps where the path is predictable
- Production pipelines requiring reproducibility
- Tasks where execution can be parallelized
- Cost-sensitive systems where planner ≠ executor model
- **Core fit for the "deterministic-by-default" harness:** the plan is a structured artifact that deterministic code can validate, route, and execute

**Anti-patterns:**
- Over-planning trivial tasks (planning overhead exceeds execution cost)
- Never replanning when steps fail (rigid execution)
- Using the same model for planning and execution (negates cost benefit)

---

## 3. Reflection / Self-Critique Loops

**Description:** Agent generates an output, then critiques it (self or separate critic model), then revises based on the critique. Can iterate multiple rounds until a quality threshold is met. Variants: single-agent self-reflection (draft → re-read → list gaps → finalize), split generator/critic (two models or two calls), and Reflexion (stores critique memory across attempts).

**Benefits:**
- Significantly improves output quality (especially for generation tasks)
- Catches errors that single-pass generation misses
- Can be gated by quality thresholds (stop when "good enough")
- Self-reflection variants cost ~30-40% less than split generator/critic

**Costs:**
- 2-3x token cost per output (generate + critique + revise)
- Added latency per output
- Diminishing returns after 2-3 rounds
- Critic can introduce its own errors (especially with same-model self-critique)
- Can converge to "safe but mediocre" outputs

**When to use:**
- High-stakes output generation (code, legal text, medical summaries)
- Tasks where output quality matters more than latency/cost
- As a validation layer: generate → validate → fix, on every LLM call
- **Core fit for harness:** output validation on every LLM call is a non-negotiable reflection gate

**Anti-patterns:**
- Infinite reflection loops without a max-round limit
- Using the same model to critique itself for tasks requiring external ground truth
- Reflecting on deterministic tasks (waste of tokens — use validation code instead)

---

## 4. Tool Use & Tool Calling Reliability

**Description:** Patterns for ensuring agents call the right tools with the right parameters reliably. Includes: tool description design, tool selection scoping, parameter validation, retry on malformed calls, and tool-call routing.

**Key sub-patterns:**

### 4a. Tool Scoping (Limited Tool Surface)
- Agent gets only the tools relevant to the current task/skill, not the full catalog
- With 40+ tools, model accuracy drops significantly; with 5-9 tools, accuracy is high
- **Deterministic scoping:** the harness/skill defines which tools are available — the model doesn't browse a catalog

### 4b. Parameter Validation + Retry
- Validate every tool call's parameters against the tool's schema before execution
- On validation failure, send the error back to the model and retry (up to N times)
- Tool-call channel + post-hoc validation with retry is more robust across providers than constrained decoding alone

### 4c. Tool Wrapping (Sub-workflow Pattern)
- Wrap fragile external APIs in sub-workflows that handle timeouts, malformed parameters, and server errors
- The agent calls a stable wrapper, not the raw API

**Benefits:**
- Dramatically improves tool-call accuracy (93%+ with schema-aligned parsing vs <50% free-text)
- Prevents cascading failures from malformed tool calls
- Deterministic scoping reduces decision space and cost

**Costs:**
- Validation/retry adds latency on failure paths
- Tool wrapping adds maintenance overhead
- Over-scoping can prevent the agent from finding creative solutions

**When to use:**
- Always in production (tool calling is inherently unreliable without guardrails)
- Tool scoping: essential when tool catalog > 9 tools
- Parameter validation: non-negotiable for any tool with side effects (writes, API calls, payments)

**Anti-patterns:**
- Exposing all tools at once (the "tool catalog" anti-pattern)
- No parameter validation (trusting model output blindly)
- No retry logic (first failure = total failure)
- Tools with ambiguous names or overlapping functionality

---

## 5. Structured Output Validation

**Description:** Ensuring LLM outputs conform to a defined schema. Three main approaches:

| Method | How It Works | Reliability | Cost |
|--------|-------------|-------------|------|
| **Constrained Decoding** | Grammar/token-level constraint at inference time; model literally cannot produce invalid tokens | ~100% schema compliance | Breaks down on complex schemas; limited provider support; can degrade model quality |
| **Function Calling / Tool-Use Channel** | Model outputs via a tool definition with JSON Schema; provider validates | ~87-93% accuracy | Provider-dependent; may need post-validation |
| **Schema-Aligned Parsing (SAP)** | Post-process output with schema knowledge; validate and normalize; reject + retry on failure | ~93-94% accuracy | Adds a validation step; retry cost on failure |
| **JSON Mode** | Provider guarantees valid JSON (but not schema compliance) | ~90% valid JSON | No schema guarantee; needs SAP on top |
| **Free-text Prompting** | Ask model to output JSON in prompt | <50% accuracy | Unreliable; not production-grade |

**Benefits:**
- Enables downstream deterministic processing of LLM outputs
- Schema validation is a deterministic gate on probabilistic output
- Enables structured tracing (every output has known fields)

**Costs:**
- Constrained decoding can degrade model reasoning quality (restricts token space)
- Complex schemas break constrained decoders (nested objects, unions, recursive refs)
- Retry on validation failure doubles cost for failed attempts

**When to use:**
- **Always in production:** every LLM call that feeds into deterministic code must have structured output
- Prefer: function calling + post-hoc validation + retry (most robust across providers)
- Use constrained decoding for simple schemas where provider supports it
- **Core fit for harness:** "output validation on every LLM call" is a foundational principle

**Anti-patterns:**
- Trusting JSON Mode without schema validation (valid JSON ≠ correct schema)
- Using constrained decoding for complex schemas (quality degradation + failures)
- No retry logic on validation failure

---

## 6. Multi-Agent Orchestration Patterns

### 6a. Hierarchical (Orchestrator-Worker / Supervisor)
**Description:** A supervisor/coordinator agent at the top decomposes tasks and delegates to specialized worker agents. Workers report back; supervisor aggregates, validates, and may re-delegate.

**Benefits:**
- Clear authority and control flow
- Supervisor can use a strong model; workers use small models (cost optimization)
- Natural fit for Plan-and-Execute
- Easy to add/remove workers without disrupting the system

**Costs:**
- Supervisor is a bottleneck and single point of failure
- Latency: supervisor → worker → supervisor round-trips
- Overhead for simple tasks

**When to use:** Multi-step tasks with clear decomposition; cost-sensitive routing; most production agent systems

### 6b. Peer-to-Peer (Mesh)
**Description:** Agents communicate directly with each other without a central coordinator. Each agent can call others as tools.

**Benefits:**
- No single point of failure
- Emergent problem-solving
- Flexible — agents can dynamically collaborate

**Costs:**
- Hard to debug (no central control flow)
- Risk of infinite loops (A calls B, B calls A)
- Difficult to enforce safety constraints
- Non-deterministic interaction patterns

**When to use:** Research/exploratory settings; small agent counts (2-4); when emergent behavior is desired. **Avoid in production.**

### 6c. Blackboard
**Description:** Shared state space ("blackboard") that all agents read from and write to. Agents react to changes on the blackboard. No direct agent-to-agent communication.

**Benefits:**
- Decoupled: agents don't need to know about each other
- Natural for tasks with shared state (code editing, document collaboration)
- Easy to add new agents (just subscribe to blackboard)

**Costs:**
- Race conditions and conflict resolution needed
- Blackboard can grow unbounded (memory management)
- Harder to trace causal chains (who wrote what when)

**When to use:** Tasks with shared mutable state; collaborative editing; when agents need to react to each other's outputs asynchronously

### 6d. Swarm (Decentralized Emergent)
**Description:** Many agents with simple rules, emergent coordination. No central orchestrator.

**Benefits:** Scalable; emergent intelligence
**Costs:** Unpredictable; hard to control; not reproducible
**When to use:** Research, simulation, optimization problems. **Not for production agents.**

### 6e. Handoff Pattern
**Description:** Agents hand control to each other sequentially. One agent handles a subtask, then passes control to the next agent with context.

**Benefits:** Clean separation of concerns; each agent specializes
**Costs:** Context loss at handoff boundaries; sequential (no parallelism)
**When to use:** Sequential pipelines with distinct phases (e.g., research → draft → review → publish)

**Anti-patterns (all multi-agent):**
- "Bag of agents": agents without coordination topology; errors don't stay contained
- Too many agents for simple tasks (over-engineering)
- No conflict resolution when agents return contradictory results
- Agents with overlapping responsibilities (redundant work, conflicting outputs)

---

## 7. Memory Architectures

### 7a. RAG (Retrieval-Augmented Generation)
**Description:** Retrieve relevant documents from a vector store based on query embedding, inject into context.

**Benefits:** Grounds model in factual data; reduces hallucination; scalable to large knowledge bases
**Costs:** Retrieval quality limits output quality; embedding + vector store infrastructure; retrieval latency
**When to use:** When agent needs access to large, changing knowledge base; factual Q&A; document-grounded tasks

### 7b. Vector Stores
**Description:** Embedding-based similarity search over documents/chunks. Examples: Pinecone, Weaviate, Chroma, pgvector.

**Benefits:** Fast approximate nearest-neighbor search; mature ecosystem
**Costs:** Similarity ≠ relevance (can retrieve topically similar but contextually wrong docs); chunking strategies matter; embedding model dependency
**When to use:** As the retrieval backbone for RAG; semantic search; deduplication

### 7c. Knowledge Graphs
**Description:** Structured graph of entities and relationships. Examples: Zep (temporal knowledge graph), Graphiti, AriGraph.

**Benefits:** Captures relationships (not just similarity); temporal awareness (Zep); supports multi-hop reasoning; entity-level retrieval is more precise than chunk-level
**Costs:** Graph construction and maintenance overhead; entity extraction errors propagate; more complex than vector stores
**When to use:** When relationships between entities matter; temporal reasoning; agent memory that needs entity-level precision

### 7d. Episodic Logs
**Description:** Append-only event log of agent actions, observations, and outcomes. Each entry is timestamped with full context.

**Benefits:** Complete audit trail; enables replay and debugging; source of truth for "what happened"
**Costs:** Storage grows unbounded; retrieval from raw logs is expensive without indexing
**When to use:** Always in production (as a tracing layer); as the raw data for episodic memory retrieval

### 7e. Composed Memory Layers (Production Pattern)
**Description:** Practical systems combine multiple memory types: vector store for semantic retrieval + knowledge graph for entity relationships + episodic log for audit trail + context window management for working memory.

**Benefits:** Each layer addresses different memory needs; robust to individual layer failures
**Costs:** Integration complexity; multiple infrastructure components to maintain
**When to use:** Production agent systems that need both semantic recall and structured relationships

**Anti-patterns:**
- Single "magic" memory mechanism for all needs (vector-only or graph-only)
- No context window management (model drowns in its own history)
- No eviction strategy (memory grows unbounded)
- Trusting retrieval without verification (retrieved docs may be stale or irrelevant)

---

## 8. Error Handling & Retry Patterns

### 8a. The "200 OK" Problem
**Description:** AI agents can fail while returning HTTP 200 — the most dangerous failures look exactly like success. Traditional try/catch assumes failures are obvious; with LLMs, garbage output has a valid response status.

**Key patterns:**

### 8b. Circuit Breakers
**Description:** After N consecutive failures, stop calling the failing service and return a fallback. Reset after a cooldown period.

**Benefits:** Prevents cascading failures; protects downstream services
**Costs:** May block valid requests during cooldown
**When to use:** External API calls; model inference endpoints; tool calls to unreliable services

### 8c. Retry with Backoff
**Description:** Retry failed calls with exponential backoff and jitter. Maximum N retries before giving up.

**Benefits:** Handles transient failures (rate limits, timeouts)
**Costs:** Added latency on failure paths; retry storms if not jittered
**When to use:** All external API calls; model inference; network-dependent operations

### 8d. Graceful Degradation
**Description:** When the primary path fails, fall back to a simpler, cheaper, or cached result rather than failing entirely.

**Benefits:** System stays responsive even under partial failure
**Costs:** Lower quality output during degradation; more code paths to maintain
**When to use:** User-facing systems where partial results are better than no results

### 8e. Output Validation as Error Detection
**Description:** Since agents can fail silently (200 OK with garbage), validate every output against a schema/quality bar. Failed validation = error, triggers retry or fallback.

**Benefits:** Catches the "silent failure" class; deterministic check on probabilistic output
**Costs:** Validation overhead; retry cost on validation failure
**When to use:** **Always** — this is the core of "output validation on every LLM call"

### 8f. Saga / Compensation Pattern
**Description:** For multi-step agent workflows, if a later step fails, execute compensating actions to undo earlier steps.

**Benefits:** Maintains consistency in multi-step workflows; rollback on failure
**Costs:** Compensation logic is complex; not all actions are reversible
**When to use:** Workflows with side effects (database writes, API calls, payments); multi-agent pipelines

**Anti-patterns:**
- No retry logic (first failure = total failure)
- Retry without backoff (retry storms)
- No output validation (trusting "200 OK")
- No max-retry limit (infinite retry loops)
- Ignoring the "silent failure" class entirely

---

## 9. Cost Optimization: Model Routing & Caching

### 9a. Model Routing (Cascade/Tiered)
**Description:** Route queries to the cheapest model that can handle them. Use deterministic rules first (80%), LLM classifier only for ambiguous cases (20%).

**Routing tiers:**
- Hard rules (instant, deterministic): greetings → mini model, price checks → mini model
- Skill-based routing: active skill specifies preferred model
- Context signals: long conversations → stronger model
- LLM classifier (last resort): classify complexity → route to appropriate tier

**Benefits:** 60-88% cost reduction; right model for each task
**Costs:** Routing logic maintenance; classifier cost for ambiguous cases; misrouting risk
**When to use:** Always in production with multiple model tiers. **Core fit for harness:** small models for execution, top-tier for planning only.

### 9b. Semantic Caching
**Description:** Cache LLM responses keyed by semantic similarity (embedding of the query). If a new query is semantically similar to a cached one, return the cached response.

**Benefits:** Up to 88% cost reduction for repetitive queries; near-zero latency for cache hits
**Costs:** Cache infrastructure; false positives (semantically similar but contextually different); cache invalidation
**When to use:** High-volume, repetitive query patterns; FAQ-style systems; any system where >20% of queries repeat

### 9c. Prompt Caching
**Description:** Cache the KV-cache of prompt prefixes (system prompt, tool definitions) at the provider level. Subsequent calls with the same prefix skip reprocessing.

**Benefits:** 50-90% reduction in input token cost; lower latency
**Costs:** Provider-dependent (Anthropic, OpenAI); cache TTL limits; prefix must be stable
**When to use:** When system prompt + tool definitions are large and stable across calls

### 9d. Token Budgeting
**Description:** Set per-request and per-session token budgets. Halt or degrade when budget is exceeded.

**Benefits:** Prevents runaway costs; enforces financial guardrails
**Costs:** May truncate important work; budget management overhead
**When to use:** Production systems with cost SLAs; unbounded agent loops

### 9e. Batch Processing
**Description:** Group non-urgent requests into batch API calls (50% discount on most providers).

**Benefits:** 50% cost reduction for non-urgent workloads
**Costs:** Added latency (batch processing takes minutes to hours)
**When to use:** Background processing; bulk operations; non-real-time analytics

**Anti-patterns:**
- Using the most expensive model for everything (no routing)
- No caching at all (paying for identical computations)
- No token budget (unbounded spend)
- Caching without semantic awareness (exact-match only caches miss most queries)

---

## 10. Guardrails & Safety Patterns

### 10a. Input Validation
**Description:** Check user prompts for malicious patterns (prompt injection, jailbreaks, PII, banned content) before sending to the model.

**Methods:** Regex patterns, keyword matching, classifier models (fast, cheap), allowlists/denylists
**Benefits:** Prevents prompt injection; catches PII; blocks banned content early
**Costs:** False positives (blocking valid queries); maintenance of patterns/lists
**When to use:** Always in production, especially with user-facing agents

### 10b. Output Validation
**Description:** Check model outputs for safety, accuracy, and compliance before returning to user or passing to downstream systems.

**Methods:** Schema validation, content classifiers, fact-checking against ground truth, toxicity detection
**Benefits:** Prevents harmful/wrong outputs from reaching users; deterministic gate on probabilistic output
**Costs:** Validation latency; false positives/negatives
**When to use:** Always — output validation on every LLM call is a core principle

### 10c. Tool Permission Scoping
**Description:** Agents only get tools they need for the current task. Destructive tools (write, delete, execute) require additional authorization.

**Benefits:** Limits blast radius; prevents excessive autonomy
**Costs:** May prevent legitimate actions; authorization overhead
**When to use:** Any agent with side-effect-producing tools. **Core fit for harness:** deterministic tool scoping per skill/task.

### 10d. Rate Limiting & Action Budgets
**Description:** Limit number of actions per session, per time window, per user. Prevent runaway agents.

**Benefits:** Prevents cost overruns; prevents runaway loops; enforces safety bounds
**Costs:** May block legitimate long-running tasks
**When to use:** All production agents

### 10e. Prompt Injection Defense
**Description:** Treat all untrusted input (user messages, tool outputs, retrieved documents) as potentially adversarial. Use: input sanitization, system prompt isolation, output filtering, instruction hierarchy enforcement.

**Benefits:** Prevents the most common LLM security vulnerability
**Costs:** May over-filter legitimate content; constant arms race
**When to use:** Any agent that processes untrusted input (which is most of them)

**Anti-patterns:**
- No input validation (trusting all user input)
- No output validation (trusting all model output)
- Giving agents all tools always (excessive autonomy — OWASP Top 10 for LLMs)
- No action budget (runaway agents)
- Mixing instructions from untrusted sources with system instructions

---

## 11. Human-in-the-Loop (HITL) Patterns

### 11a. Approval Gate
**Description:** Agent pauses before executing irreversible/high-impact actions and waits for human approval. Human reviews the proposed action and approves/rejects/modifies.

**Benefits:** Prevents catastrophic actions; builds user trust; audit trail
**Costs:** Latency (waiting for human); human bottleneck
**When to use:** Any action with side effects that can't be undone (payments, deployments, data deletion, external API calls)

### 11b. Escalation Ladder
**Description:** Agent handles low-confidence decisions autonomously, escalates medium-confidence to a reviewer, and high-stakes/low-confidence to a specialist.

**Benefits:** Scales human attention to where it matters most; reduces review burden
**Costs:** Confidence calibration is hard; escalation routing logic
**When to use:** Systems with varying task difficulty; limited human review capacity

### 11c. Confidence-Based Routing
**Description:** Model outputs a confidence score; low-confidence outputs are routed to human review, high-confidence are auto-processed.

**Benefits:** Reduces human workload while maintaining quality on uncertain cases
**Costs:** Model confidence is often poorly calibrated; false confidence in wrong answers
**When to use:** Classification/decision tasks with clear confidence signals; tasks where wrong answers are costly but not catastrophic

### 11d. Collaborative Drafting
**Description:** Agent produces a draft; human edits; agent incorporates edits and produces a refined version. Iterative until human is satisfied.

**Benefits:** Combines agent speed with human judgment; user retains control
**Costs:** Multiple round-trips; human time investment
**When to use:** Content generation, code review, document editing

### 11e. Audit Trail with Lazy Review
**Description:** Agent acts autonomously but logs every action. Humans review logs asynchronously and can roll back actions.

**Benefits:** No real-time bottleneck; full auditability; post-hoc correction
**Costs:** Rollback may be impossible for irreversible actions; requires logging infrastructure
**When to use:** Low-stakes, reversible actions; high-volume tasks where real-time review isn't feasible

**Anti-patterns:**
- No HITL for irreversible actions (excessive autonomy)
- HITL for every action (human bottleneck negates automation value)
- No audit trail (can't reconstruct decisions)
- Confidence thresholds set too low (too many escalations) or too high (dangerous auto-approval)

---

## 12. Observability & Tracing

### 12a. OpenTelemetry for LLMs (GenAI SemConv)
**Description:** OpenTelemetry semantic conventions for GenAI operations. Standardized span attributes for model calls: `gen_ai.system`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.tool.name`, etc.

**Benefits:** Vendor-neutral; integrates with existing OTel infrastructure; standardized span shapes for pattern identification (ReAct vs Plan-and-Execute have distinct span topologies)
**Costs:** Instrumentation overhead; learning curve for semconv
**When to use:** Always in production. **Core fit for harness:** "structured tracing throughout" = OTel GenAI spans on every LLM call.

### 12b. LangSmith
**Description:** LangChain's observability platform. Traces LangChain/LangGraph agent runs with full visibility into prompts, tool calls, and outputs.

**Benefits:** Deep integration with LangChain ecosystem; easy setup if already using LangChain; eval capabilities built-in
**Costs:** Vendor lock-in; pricing scales with usage; less flexible for non-LangChain systems
**When to use:** LangChain/LangGraph-based systems; teams wanting tight integration between tracing and evaluation

### 12c. Arize Phoenix
**Description:** Open-source LLM observability platform. Supports tracing, evaluation, and drift detection. Self-hostable.

**Benefits:** Open-source (self-hostable); vendor-neutral; strong eval capabilities; OTel-compatible
**Costs:** Self-hosting maintenance; smaller community than LangSmith
**When to use:** Teams wanting open-source/self-hosted observability; OTel-first architectures

### 12d. Langfuse
**Description:** Open-source LLM observability (recently acquired by ClickHouse). Traces, evals, prompt management, cost tracking.

**Benefits:** Open-source; self-hostable; cost tracking built-in; strong prompt management
**Costs:** Self-hosting complexity; ecosystem in flux post-acquisition
**When to use:** Cost-sensitive teams; self-hosting requirements; prompt versioning needs

### 12e. Essential Trace Fields (Universal)
Regardless of platform, every LLM call should be traced with:
- **Model ID + provider**
- **Input tokens, output tokens, cost**
- **Latency (time to first token, total time)**
- **Tool calls made (name, parameters, result, duration)**
- **Validation results (schema passed/failed, retries)**
- **Agent step number + loop iteration**
- **Parent span (for multi-step traces)**
- **Error/exception if any**

**Anti-patterns:**
- No tracing (can't debug production issues)
- Tracing without cost tracking (cost overruns go unnoticed)
- No correlation between agent steps (can't trace causality)
- No alerting on trace anomalies (failures detected too late)

---

## 13. Deterministic-by-Default / LLM-as-Last-Resort

**Description:** The core architecture pattern for reliable agent systems. The system is deterministic by default — the LLM is called only when deterministic code cannot accomplish the task. The LLM is wrapped in a "deterministic shell" that controls inputs, routing, tool availability, and output processing.

### Architecture: "Deterministic Shell, Probabilistic Core"

**Four layers:**

1. **Deterministic Input Assembly** — System prompt is code-assembled (not static). Context window is managed by deterministic code. Skills/tools are deterministically scoped. The model doesn't choose what it sees; the shell decides.

2. **Deterministic Routing** — 80% of routing is hard rules (instant, no LLM). Only 20% uses an LLM classifier, and even that is constrained to return one of N categories. The model doesn't choose its own model.

3. **Probabilistic Core (Let It Cook)** — The LLM reasons within the constrained boundary. This is the only non-deterministic part. The shell constrains what the model can do, but doesn't script how it reasons.

4. **Deterministic Output Processing** — Every output is validated against a schema. Failed validation triggers retry or fallback. Output is normalized before passing to downstream systems.

### Phase-Based Hybrid Architecture (from production):

| Phase | Description | LLM? | Determinism |
|-------|-------------|------|-------------|
| Phase Zero | Bash scripts validate all mechanical checks (file counts, schema, git status). No LLM. | No | 100% deterministic |
| Phase One | Agents execute structured checks with enumeration requirements, scope limits, output schemas. LLM handles comprehension, scaffolding constrains behavior. | Yes (constrained) | High (<2% variance) |
| Phase Two | Agents perform genuinely subjective assessments (documentation quality, naming, architecture). | Yes (semantic) | Lower (expected variance) |
| Validation Gate | Post-fix, Phase Zero re-runs to confirm mechanical checks pass. | No | 100% deterministic |

### Key Strategies for Determinism:

1. **Enumerate, never sample** — Demand exact counts in prompts ("Check ALL 144 packages"). Reject results that don't include the expected denominator.
2. **Deterministic commands over natural language inspection** — Use `grep`, `find`, `wc` instead of "check if X is comprehensive."
3. **Canonical sources of truth** — Maintain a `canonical.json` with every count that matters. Validate against it, not against agent-derived counts.
4. **Phase Zero automation** — Run fully deterministic validation before any LLM agent starts. Catches 60-70% of issues with zero LLM cost.
5. **Agent scope limits** — Limit each agent to 4-5 items. Context pressure is the silent killer of determinism.
6. **Structured output schemas** — Force structured output; reject and retry malformed findings.
7. **Separate detection from remediation** — Never let the same agent detect and fix in one pass.
8. **Completeness attestation** — Every report must state "X total checks across Y repos, Z items examined exhaustively."

### Cost Reality Check:

| Approach | Agents | Tokens/Run | Consistency |
|----------|--------|-----------|------------|
| Single agent, open prompt | 1 | ~50K | Poor (30-50% variance) |
| Three agents, structured | 3 | ~150K | Moderate (10-20% variance) |
| Ten agents, full deterministic | 10 | ~400K | Excellent (<2% variance) |

The deterministic approach costs 8x more tokens but is the only approach that produces trustworthy results.

### The Idempotency Test:
Run the agent twice with no changes between runs. If the second run produces identical findings to the first, the architecture is working. This is the quality gate for deterministic agent systems.

**Benefits:**
- Reproducible, auditable results
- Trustworthy automation (no silent failures)
- Clear separation of deterministic vs. probabilistic components
- Easier debugging (deterministic layers are testable)

**Costs:**
- Higher token cost (8x in the production example)
- More engineering effort (scaffolding, validation, canonical data)
- Slower (more agents, more validation steps)

**When to use:**
- **Always in production.** This is the core philosophy of the harness being designed.
- Deterministic scripts where possible → constrained small models for execution → top-tier models only for planning → output validation on every LLM call → structured tracing throughout.

### Anti-patterns (Determinism):
- Using LLMs for tasks that can be expressed as deterministic scripts (the "Golden Hammer" anti-pattern)
- Trusting `temperature=0` for determinism (it doesn't work — batch invariance, floating-point non-associativity, hardware variance)
- Mixing deterministic validation with semantic assessment in the same report
- No idempotency test
- No canonical source of truth (agents derive counts differently)

---

## Summary: Pattern Selection Matrix for the Harness

| Need | Pattern | Why |
|------|---------|-----|
| Task decomposition | Plan-and-Execute | Top-tier model plans, small model executes |
| Execution within steps | ReAct (constrained) | Dynamic tool use with guardrails |
| Output quality | Reflection / Self-critique | Validate → fix on every output |
| Tool reliability | Tool scoping + validation + retry | Deterministic shell around tool calls |
| Output structure | Function calling + SAP + retry | Schema validation on every LLM call |
| Multi-step coordination | Hierarchical orchestration | Supervisor → workers, clear control flow |
| Knowledge access | Composed memory (RAG + KG + episodic) | Multiple layers, each for different needs |
| Failure handling | Circuit breaker + retry + graceful degradation | Handle silent failures (200 OK with garbage) |
| Cost control | Model routing + semantic caching + prompt caching | 60-88% cost reduction |
| Safety | Input/output validation + tool scoping + action budgets | Defense in depth |
| Human oversight | Approval gates + escalation ladder + audit trail | Right level of HITL per action type |
| Observability | OTel GenAI + cost tracking + structured spans | Tracing on every LLM call |
| Architecture | Deterministic shell, probabilistic core | LLM as last resort, deterministic by default |

---

## Key Anti-Patterns Summary (What NOT to Do)

1. **Golden Hammer** — Using LLMs for deterministic tasks (grep, find, count, validate)
2. **Bag of Agents** — Multiple agents without coordination topology; errors cascade
3. **Tool Catalog** — Exposing all tools at once; model can't choose reliably
4. **Trust the 200** — No output validation; assuming valid response = correct response
5. **Temperature Zero Myth** — Believing temperature=0 guarantees determinism
6. **Infinite Loop** — No max-step/max-retry limits on agent loops
7. **Excessive Autonomy** — No HITL for irreversible actions; no action budgets
8. **No Tracing** — Running agents without structured tracing; can't debug or audit
9. **Single Memory** — Relying on one memory mechanism for all needs
10. **Over-Engineering** — Multi-agent orchestration for tasks a single agent can handle
11. **Mixing Detection & Remediation** — Same agent finding and fixing issues (destroys audit trail)
12. **Unbounded Context** — No context window management; model drowns in history