# AI Agent Harness & Framework Survey

## Purpose
A comparative survey of existing AI agent harnesses, coding agents, and agentic system frameworks to inform the design of a production-grade agent harness that minimizes hallucination via tiered determinism (pure scripts → constrained small models → top-tier models for planning).

---

## Comparison Table

| System | Design Philosophy | Planning | Memory Architecture | Error/Hallucination Reduction | Tool Integration | Cost Optimization | Gets Right | Gets Wrong |
|---|---|---|---|---|---|---|---|---|
| **Hermes Agent** (Nous Research) | Self-improving agent that grows with you; platform-agnostic core serving CLI, gateway, ACP, batch, API. Loose coupling, profile isolation, prompt stability. | No explicit planner/executor split — single AIAgent loop. Planning emerges from the model + skills + system prompt. Skills provide procedural memory (reusable workflows). | 4-layer: (1) persistent curated memory (markdown files), (2) session SQLite + FTS5 search, (3) skills as procedural memory, (4) pluggable memory providers (Mnemosyne, etc.). Context compression + Anthropic prefix caching. | Skills encode proven workflows with pitfalls/verification steps — reduces errors by following established procedures. Tool outputs are visible to user (observable execution). Prompt stability prevents mid-conversation mutations. Self-improving skills patched when found wrong. | 70+ tools across ~28 toolsets. Central registry, self-registration at import. 6 terminal backends (local, Docker, SSH, Daytona, Modal, Singularity). MCP integration. Plugin system (user, project, pip). | Provider-agnostic (18+ providers). Prefix caching, context compression. No explicit model-tiering by default, but provider resolution allows routing to cheaper models. Skills prevent redundant LLM calls by using scripts/deterministic steps. | Persistent memory, skills as procedural memory, self-improving loop, platform-agnostic, observable execution, interruptible, 24 chat platform integrations, MCP support, plugin ecosystem. | No explicit tiered model routing (all tasks use same model). No formal planner/executor split. Memory curation is manual-ish. No built-in sandboxing for tool execution (relies on terminal backends). Skills can grow stale if not maintained. |
| **Claude Code** (Anthropic) | Agentic coding tool — model does the reasoning, harness provides tools + context engineering. Human decision authority, safety/security, reliable execution. Subagent architecture for parallel work. | Subagents run in own context windows with custom system prompts + specific tool access. Main agent delegates to subagents for focused tasks. Context engineering: dynamically load data into context at runtime using tools. | Conversation history + file system as memory. No persistent cross-session memory by default. Subagents have isolated context. Skills system provides reusable instructions. Context window management via compaction. | Layered trust mechanisms: permission system gates tool calls, subagent isolation prevents context pollution, tool-use validation. Context engineering approach reduces stale information. | File read/write/edit, bash execution, web search, MCP integration. Subagents get specific tool subsets. Permission-based security model. | Uses Claude models (Sonnet/Opus). Subagents reduce context bloat. Prompt caching for prefix stability. No multi-provider support — locked to Anthropic. | Subagent architecture, context engineering philosophy, permission/security model, polished UX, IDE integration, MCP support, skills system. | Locked to Anthropic models only. No persistent cross-session memory. No tiered model routing. No formal planning module — planning is implicit in model reasoning. Can be expensive (Opus). |
| **OpenAI Codex CLI** | Terminal-first coding agent. Rust-based core (codex-rs, 60+ crates). OS-level sandbox enforcement. Cloud (Codex Web) + CLI (Codex CLI) split. | Single agent loop using Responses API. No explicit planner/executor split. AGENTS.md files provide project-level instructions. Plan mode for collaborative planning. | Persistent session memory across runs. AGENTS.md for project context. Session-based conversation history. Memory system stores cross-session info. | OS-level sandbox: no network access by default, write permissions limited to workspace. Approval modes (auto, read-only, full). Sandbox isolation prevents unintended side effects. | File operations, shell execution, MCP. Configurable sandbox policies. Code mode + JavaScript REPL runtime. Skills/plugins system. | Uses OpenAI models via Responses API. Approval modes control cost/safety tradeoff. No multi-provider support — locked to OpenAI. | Rust performance, sandbox security, plan mode, session persistence, AGENTS.md convention, MCP support, clean architecture. | Locked to OpenAI models. No tiered model routing. No persistent long-term memory system. Cloud dependency for Codex Web. |
| **Devin** (Cognition) | "First AI software engineer" — fully autonomous. Planner-executor split in sandboxed VM. Engineers-as-architects thesis: agents handle repetitive work, humans strategize. | Explicit planner-executor split. Planner decomposes tasks, executor runs code/tests. Explicit memory windows with hard pruning rules. | Sandboxed VM per session (shell, editor, browser, planner). Knowledge base for project context. Memory windows with explicit pruning. | Sandboxed VM isolation. Planner reviews executor output. Explicit memory pruning prevents context drift. Reproduces bugs before fixing. | Full dev environment: shell, code editor, browser, file system. Cloud-native sandbox. Devin CLI for local + cloud handoff. | Account-based (Cognition manages models). No BYOK. Cloud infrastructure cost. No explicit model tiering visible to user. | Planner-executor split, sandboxed VM, fully autonomous, browser integration, knowledge base, Upwork-level task completion. | Closed source, account-based (no model choice), expensive, overhyped demos vs. real performance, no cost control for user, memory pruning can lose important context. |
| **AutoGPT** | Autonomous goal-driven agent. Early pioneer (~200 lines → grew to block-based architecture). Modular components for task planning, tool execution, memory. | Recursive loop (original) → block-based architecture (mid-2024 redesign). Goal → task list → execute → evaluate → new tasks. | Vector DB (Pinecone/Weaviate) for long-term memory. Writes thoughts to file/DB to "sleep" on them. File-based workspace. | Recursive loops caused cascading hallucinations — mid-2024 redesign tried to fix with block-based approach. Vector retrieval relevance was poor, leading to redundant/contradictory actions. | Internet-connected tools, file operations, web search. DAG workflows. Plugin system. | GPT-4 only (originally). Expensive due to recursive loops. No model tiering. | Pioneered autonomous agents, demonstrated memory-driven loop concept, modular design, inspired the field. | Recursive loops → cascading hallucinations, poor vector retrieval, expensive, no error recovery, no tiered model routing, redundant work, abandoned by many. |
| **BabyAGI** | Minimalist task-driven autonomous agent. ~200 lines of code. Three-agent loop: execution, task creation, prioritization. | Continuous loop: create task list → execute next task → store result → create new tasks → reprioritize. Simple but effective for short tasks. | Vector DB (Pinecone) for long-term memory. Task list as working memory. Results stored as embeddings. | Minimal — relies on GPT-4 quality. No explicit hallucination reduction. Task reprioritization can drift. No error recovery. | GPT-4 + LangChain + vector DB. Minimal tool set. | GPT-4 only. No model tiering. Loop can run indefinitely (cost). | Elegant minimalism, clear task loop, easy to understand/extend, educational value. | No error handling, no planning beyond next-task, drifts on long tasks, no model tiering, limited tools, vector retrieval quality issues. |
| **LangGraph** (LangChain) | Graph-structured orchestration framework. Directed graph: nodes = actions, edges = flow. Durable execution, human-in-the-loop, comprehensive memory. | Graph-based: nodes execute actions, edges define flow (conditional, dynamic at runtime). Cycles enable iterative refinement. Supervisor patterns for multi-agent. | Checkpoint-based state persistence (short-term). Thread-based conversation memory. Long-term persistent memory across sessions. Reducer-driven state schemas. | Durable execution resumes from checkpoints. Human-in-the-loop inspection/modification. Moderation/quality controls. State schemas prevent malformed data. | LangChain tool ecosystem. Any Python function as node. MCP support. First-class streaming. | Model-agnostic (any LLM provider). No built-in cost optimization. Cost depends on graph complexity + model choice. | Graph-based orchestration, durable execution, checkpoints/resume, human-in-the-loop, comprehensive memory, model-agnostic, streaming. | Complex API, steep learning curve, no built-in cost optimization, no tiered model routing, can be verbose, performance overhead for simple tasks. |
| **CrewAI** | Role-based multi-agent orchestration. Agents have roles, goals, backstories. Crews coordinate via processes (sequential, hierarchical, consensual). | Process-based: sequential (iterate over task list), hierarchical (manager agent delegates + validates), consensual (planned). Each agent has defined role. | Short-term: task results passed between agents. Long-term: crew memory (optional). RAG-based memory in some configurations. | Role specialization reduces scope creep. Hierarchical process has manager validation. Task outputs are structured. | LangChain tool integration. Custom tools. Crew Studio visual builder. | Model-agnostic. No built-in cost optimization. Role-based can reduce redundant calls. | Role-based design is intuitive, structured task delegation, hierarchical validation, easy to reason about, visual builder. | Can be brittle (hardcoded roles), limited error recovery, no tiered model routing, memory is basic, hierarchical manager adds cost, sequential process can bottleneck. |
| **AutoGen** (Microsoft) v0.4 | Async event-driven multi-agent framework. Actor model: agents are actors communicating via typed messages. Layered API: AgentChat, Core, Extensions. | Team patterns: sequential, hierarchical, group chat. Agents hand off to each other. No central planner in group chat mode. | Message-based shared context. Conversation history. No persistent cross-session memory by default. v0.4 added better state management. | Actor isolation prevents shared mutable state. Typed messages reduce format errors. Group chat can surface disagreements. | Tool functions, code execution, MCP. Extension system for model/tool integration. | Model-agnostic via extensions. No built-in cost optimization. Group chat can be expensive (many agents). | Async event-driven architecture is scalable, actor model is clean, typed messages, multi-agent patterns, layered API. | Complex setup, no persistent memory, group chat is expensive and can loop, no tiered model routing, being merged into Semantic Kernel (fragmentation). |
| **MetaGPT** | SOP-driven multi-agent framework. Encodes Standard Operating Procedures from real software teams (PM, architect, engineer, QA) into agent workflows. | SOP-based pipeline: PM → architect → engineer → QA. Each role follows defined procedures with structured inputs/outputs. | Shared message pool. Structured intermediate outputs (design docs, code). Environment for agent communication. | **Key innovation**: SOPs + structured intermediate outputs specifically designed to reduce cascading hallucinations from naively chaining LLMs. Each step produces structured artifacts that constrain the next. | Code execution, file I/O, web search. Tool use is role-dependent. | Model-agnostic. SOPs reduce redundant calls. But multi-agent pipeline is inherently expensive (many LLM calls). | SOP concept is excellent for hallucination reduction, structured intermediate outputs, role specialization, produces documentation alongside code. | Rigid pipeline (not flexible for non-software tasks), expensive (many agents), no dynamic replanning, no tiered model routing, can be over-engineered for simple tasks. |
| **SWE-agent** (Princeton/Stanford) | Agent-Computer Interface (ACI) design. Custom LM-centric commands and feedback formats. Minimalist, hackable, research-first. Single YAML config file. | No explicit planner — single agent loop. Planning is implicit in model reasoning. ACI design shapes what the model can do. | Deliberately minimalist: preserves trajectory, discards payload. No long-term memory. No persistent storage between runs. | ACI is the key innovation: custom commands designed for LM comprehension (not human). Better than shell commands for reducing errors. Simple, well-tested interface. | Custom ACI commands (bash scripts in YAML). No Python plugin system, no tool framework, no schema layer. Configurable via single YAML. | Single model, no tiering. Efficient loop (minimal context). Low overhead. | ACI concept is brilliant (design tools for LMs, not humans), minimalist/hackable, SWE-bench SOTA among open-source, single YAML config, research-friendly. | No memory, no planning module, no multi-agent, no model tiering, no persistent state, limited tool ecosystem, single-model only, no cost optimization. |
| **Aider** (Paul Gauthier) | Terminal-based AI pair programming. Git-native. Repo map via tree-sitter. Architect/Editor mode splits reasoning from editing. | Architect mode: strong reasoning model (Sonnet, GPT-4o, o1) proposes changes → cheaper editor model (Haiku, GPT-4o-mini) translates to file edits. | Repo map: tree-sitter parses code → ranked graph of definitions/references → compact context. Git history as memory. No persistent cross-session memory. | Repo map provides precise code context (reduces hallucination about codebase). Git integration enables easy rollback. Architect/Editor split reduces errors: strong model plans, weak model executes precisely. | Git operations, file editing, shell commands. Multi-model support. | **Architect/Editor is explicit cost optimization**: expensive model for reasoning, cheap model for editing. Repo map reduces context size. Token-efficient diff format. | Architect/Editor tiered model split (closest to our target design!), tree-sitter repo map, git-native, token-efficient, multi-model, excellent benchmark scores. | No persistent memory, no multi-agent, no planning beyond architect mode, limited tool ecosystem, no sandbox, CLI-only. |
| **OpenHands** (formerly OpenDevin) | Open-source, model-agnostic platform for autonomous AI software development. Event stream architecture. Sandboxed Docker runtime. | Agent controller orchestrates. Event-driven: actions → observations → actions. No explicit planner/executor split (single agent loop). | Event stream as immutable log (deterministic replay). Conversation history. No persistent cross-session memory by default. | Sandboxed Docker containers. Event stream enables replay/debugging. Immutable event log. Agent-runtime separation. | 100+ LLM providers via LiteLLM. Docker sandbox runtime. File operations, shell, browser, code execution. Plugin system. | Model-agnostic (cheapest model that works). LiteLLM for provider routing. No explicit model tiering. Docker overhead. | Event stream architecture is clean, model-agnostic, sandboxed runtime, deterministic replay, 100+ providers, open-source MIT. | No persistent memory, no tiered model routing, no explicit planning module, Docker overhead, event stream can grow large, single-agent loop (no multi-agent by default). |
| **LangChain ReAct Agent** | Reasoning + Acting loop. Think → act → observe → think. Classic agent pattern, widely adopted. | ReAct loop: Thought → Action → Observation → repeat until final answer. Scratchpad tracks intermediate steps. | Scratchpad (intermediate steps in context). No persistent memory by default. LangGraph adds checkpointing. | Reasoning trace provides auditability. But: scratchpad grows unboundedly, observations can be noisy, no explicit hallucination detection. Tool-calling format can be fragile. | LangChain tool ecosystem. Any Python function as tool. Tool descriptions guide model selection. | Model-agnostic. No built-in cost optimization. Scratchpad can consume large context. | Simple, well-understood pattern, flexible tool integration, reasoning trace for debugging, widely adopted, educational value. | Scratchpad grows unboundedly, fragile tool-calling format (JSON parsing errors), no persistent memory, no error recovery, no model tiering, can hallucinate tool calls, no planning beyond next action. |
| **Smolagents** (HuggingFace) | Minimalist agent library. Core logic in ~1000 lines. Code agents (write Python code as actions) vs. tool-calling agents. | Single agent loop. CodeAgent writes Python code that calls tools. ToolCallingAgent uses standard tool-calling format. No explicit planner. | Conversation history in context. No persistent memory by default. Agent step tracking. | Code execution in sandbox (security). Code agents are more expressive than tool-calling (reduce format errors). But: arbitrary code execution is risky. | Python function tools. Code execution sandbox. ManagedAgent for multi-agent delegation. HuggingFace model hub integration. | Supports any LLM. Code agents can be more efficient (one code block = multiple tool calls). No explicit model tiering. | Minimalist (1000 lines), code agents are more expressive than tool-calling, sandboxed execution, easy to use, HF ecosystem. | No persistent memory, no planning module, no model tiering, code execution security risk, limited multi-agent support, no error recovery, no cost optimization. |

---

## Additional Systems Surveyed

| System | Design Philosophy | Key Differentiator | Relevant to Our Design |
|---|---|---|---|
| **Magentic-One** (Microsoft, built on AutoGen) | Generalist multi-agent for web/file tasks. Orchestrator + workers. | Multi-agent with specialized workers (web surfer, file surfer, coder). | Orchestrator-worker pattern could inform our tiered approach. |
| **GPT-Pilot** | Dev team simulation. Multiple "developer" agents. | Simulates full dev team with PM, dev, QA roles (like MetaGPT but lighter). | Role decomposition pattern. |
| **Devika** | Open-source Devin alternative. | Planner + researcher + coder agents. | Explicit planner/researcher/coder split. |
| **Goose** (Block) | Local-first, extensible coding agent. | MCP-native, Rust-based, provider-agnostic. | MCP-first tool integration. |
| **Cline** (formerly Claude Dev) | VS Code extension coding agent. | Plan/act mode separation, browser tools, MCP. | Plan/act mode split is directly relevant. |

---

## Key Design Philosophy Summaries

### 1. The Planner-Executor Split (Aider, Devin, Cline)
**Core insight**: Different tasks need different model capabilities. A strong reasoning model should plan; a cheaper model should execute.
- **Aider** does this best: Architect (Sonnet/o1) → Editor (Haiku/mini). SOTA benchmark results. Explicit cost optimization.
- **Devin** does this in a sandboxed VM: planner decomposes, executor runs.
- **Cline** has explicit plan/act modes.
- **Relevance to our design**: This is exactly the tiered determinism approach. Aider is the closest existing system to our target architecture.

### 2. Structured Intermediate Outputs / SOPs (MetaGPT)
**Core insight**: Naively chaining LLMs causes cascading hallucinations. Structured intermediate outputs (design docs, specs, code) constrain each subsequent step.
- **MetaGPT** encodes SOPs from real software teams. Each role produces structured artifacts that become inputs to the next role.
- **Relevance**: Our tiered approach should ensure each tier produces verifiable structured outputs before the next tier consumes them.

### 3. Agent-Computer Interface Design (SWE-agent)
**Core insight**: Tools should be designed for LM comprehension, not human use. Custom commands + feedback formats dramatically improve agent performance.
- **SWE-agent** replaced shell commands with custom ACI commands designed for LMs.
- **Relevance**: Our deterministic script layer should be designed with LM-readable outputs, not just human-readable outputs.

### 4. Event Stream Architecture (OpenHands)
**Core insight**: An immutable event log enables clean separation between agent logic, runtime execution, and UI. Enables deterministic replay and debugging.
- **Relevance**: Event sourcing pattern for our agent loop — enables debugging, replay, and audit trails.

### 5. Self-Improving Skills (Hermes Agent)
**Core insight**: The agent should encode successful workflows as reusable procedural memory (skills) and patch them when found wrong.
- **Hermes Agent** creates skills automatically after complex tasks, patches them when errors are found.
- **Relevance**: Our deterministic script tier is essentially "compiled skills" — proven workflows that don't need LLM reasoning.

### 6. Graph-Based Orchestration (LangGraph)
**Core insight**: Complex agent workflows are best modeled as directed graphs with explicit state, checkpoints, and human-in-the-loop breakpoints.
- **Relevance**: Our tiered system needs explicit state transitions between tiers (script → small model → large model).

### 7. Minimalist Code Agents (Smolagents)
**Core insight**: Code agents (writing Python as the action) are more expressive and less error-prone than tool-calling agents (JSON format parsing).
- **Relevance**: Our small-model execution tier could use code generation rather than tool-calling for complex multi-step actions.

---

## Synthesis: Gaps in Existing Systems (Opportunities for Our Design)

| Gap | Which Systems Address It | Who Does It Best | Who Fails |
|---|---|---|---|
| **Tiered model routing** (cheap for execution, expensive for planning) | Aider (Architect/Editor), Devin (planner/executor), Cline (plan/act) | **Aider** — most explicit, cost-optimized | Most others use single model |
| **Deterministic script layer** (no LLM for known workflows) | Hermes Agent (skills), SWE-agent (ACI commands) | **Hermes Agent** — skills as procedural memory | None have a pure deterministic tier |
| **Persistent cross-session memory** | Hermes Agent (4-layer memory), LangGraph (checkpoints) | **Hermes Agent** — curated, multi-layered | Most others: session-only or none |
| **Hallucination reduction via structure** | MetaGPT (SOPs + structured outputs), SWE-agent (ACI) | **MetaGPT** — explicitly targets cascading hallucinations | AutoGPT, BabyAGI — recursive loops amplify errors |
| **Cost optimization** | Aider (model split), OpenHands (LiteLLM routing) | **Aider** — Architect/Editor is explicit cost design | Devin (account-based, no cost control) |
| **Model-agnostic design** | OpenHands (100+ via LiteLLM), Hermes (18+ providers), LangGraph | **OpenHands** — LiteLLM abstraction | Claude Code (Anthropic only), Codex (OpenAI only), Devin (Cognition only) |
| **Sandboxed execution** | Codex CLI (OS-level), OpenHands (Docker), Devin (VM) | **Codex CLI** — OS-level sandbox is most secure | Aider (no sandbox), SWE-agent (no sandbox) |
| **Error recovery / retry** | Hermes (tool retries + fallback), LangGraph (checkpoints/resume) | **LangGraph** — durable execution + resume | AutoGPT, BabyAGI (no recovery), Smolagents (no recovery) |
| **Multi-platform reach** | Hermes (24 chat platforms + CLI + ACP) | **Hermes Agent** — only one with real multi-platform | All others are single-surface |

---

## Recommendations for Our Tiered Determinism Harness

Based on this survey, our harness should combine the best of:

1. **Aider's Architect/Editor split** → Our tiered model routing (top-tier for planning, small model for execution)
2. **Hermes Agent's skills system** → Our deterministic script tier (proven workflows encoded as scripts, no LLM needed)
3. **MetaGPT's SOPs** → Structured intermediate outputs between tiers to prevent cascading hallucinations
4. **SWE-agent's ACI** → Design tool interfaces for LM comprehension, not human use
5. **OpenHands' event stream** → Immutable event log for debugging, replay, and audit
6. **LangGraph's checkpoints** → Durable execution with resume capability
7. **Codex CLI's sandbox** → OS-level or container-level sandbox for execution tier
8. **OpenHands' LiteLLM** → Model-agnostic provider abstraction

### Proposed Architecture (3-Tier)

```
Tier 1: Deterministic Scripts (No LLM)
  - Proven workflows encoded as executable scripts
  - Hermes-style skills: trigger conditions → numbered steps → verification
  - Outputs are structured, LM-readable, and verifiable
  - Cost: ~$0 (no LLM calls)

Tier 2: Constrained Small Model Execution
  - Small/cheap model (Haiku, mini, local model) for execution tasks
  - Tool-calling with strict schema validation
  - SWE-agent-style ACI: tools designed for LM comprehension
  - Structured outputs verified before passing to Tier 3
  - Cost: minimal (small model, short context)

Tier 3: Top-Tier Model for Planning
  - Large reasoning model (Sonnet, Opus, GPT-4o, o1) for planning only
  - Decomposes complex tasks into Tier 1 scripts + Tier 2 execution tasks
  - Reviews structured outputs from lower tiers
  - MetaGPT-style: each plan step has structured input/output schema
  - Cost: high but infrequent (only for novel/complex planning)
```

### Key Design Principles for Our Harness
1. **Structured outputs at every tier boundary** — prevents cascading hallucinations (MetaGPT lesson)
2. **Skills as compiled workflows** — deterministic scripts that bypass LLM entirely (Hermes lesson)
3. **Model routing by task complexity** — cheap models for execution, expensive for planning (Aider lesson)
4. **Event log for all actions** — immutable, replayable, debuggable (OpenHands lesson)
5. **Checkpoint-based state** — durable execution with resume (LangGraph lesson)
6. **Sandboxed execution** — OS-level or container isolation (Codex CLI lesson)
7. **LM-readable tool interfaces** — tools designed for model comprehension (SWE-agent lesson)
8. **Model-agnostic** — any provider, any model, configurable routing (OpenHands lesson)