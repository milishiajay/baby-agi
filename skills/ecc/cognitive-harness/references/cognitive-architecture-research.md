# Cognitive AI Architectures, Neuro-Symbolic Systems & Advanced Agent Design Patterns

## Research Summary for Production AI Agent Harness with Tiered Determinism

---

## 1. NEURO-SYMBOLIC AI ARCHITECTURES

### 1.1 Core Pattern: Neural ↔ Symbolic Integration (Three Variants)

**Source:** arxiv.org/abs/2508.13678 (IJCAI 2025 review), arxiv.org/abs/2401.09334, sciencedirect.com/science/article/pii/S2667305325000675

Three integration paradigms identified:

| Pattern | Flow | Strength | Production Maturity |
|---|---|---|---|
| **Symbolic → LLM** | Symbolic reasoner provides facts/constraints that guide LLM generation | Grounding, fact-checking | HIGH — implementable now |
| **LLM → Symbolic** | LLM generates candidate solutions; symbolic engine validates/solves | Hallucination elimination | HIGH — key for tiered determinism |
| **LLM + Symbolic** | Tight coupling — interleaved neural/symbolic steps | Complex reasoning | MEDIUM — research stage |

**Design Pattern Contributed:** **Symbolic Validator in the Agent Loop**
- A deterministic, symbolic validator enforces structural constraints within the LLM generation loop, eliminating hallucinated outputs before they reach the user.
- Production use cases verified in finance (regulatory compliance), healthcare (clinical decision support), and agent-based systems.
- Reference: arxiv.org/html/2605.01562v1 (Neuro-Symbolic Agents for Hallucination-Free Requirements Reuse)

**Worth Implementing:** ✅ **YES — CRITICAL**. This is the core of tiered determinism. The symbolic→LLM and LLM→symbolic patterns directly enable deterministic validation layers that catch hallucinations before output. The "Neuro-Symbolic Digital Assistant" pattern from the IJCAI 2025 paper demonstrates a working production architecture.

### 1.2 Symbolic-in-the-Loop (SITL) Pattern

**Source:** computer.org/csdl/magazine/ic/2026/02/11534808/2gM5L8ngSNq

- Experimental prototype that "rigorously eliminates hallucinations through deterministic grounding"
- Multiagent verification pipeline using knowledge graph engineering
- Uses formal methods for grounding LLM outputs

**Design Pattern:** Deterministic grounding of LLM outputs against a knowledge graph before release.

**Worth Implementing:** ✅ YES — for high-stakes domains (healthcare, finance, legal).

### 1.3 Type-Checked Compliance / Formal Verification

**Source:** arxiv.org/pdf/2604.01483

- Uses Lean 4 theorem prover for agentic AI compliance
- Formal verification of agent outputs against regulatory requirements
- Neural-symbolic AI applied to SEC compliance

**Design Pattern:** Formal verification layer using theorem provers (Lean 4) as the highest determinism tier.

**Worth Implementing:** ✅ YES — for compliance-critical agent operations. Provides mathematical guarantees.

---

## 2. COGNITIVE ARCHITECTURES → MODERN AGENTS

### 2.1 SOAR (Laird, Newell, Rosenbloom)

**Source:** en.wikipedia.org/wiki/Soar_(cognitive_architecture), soar.eecs.umich.edu/, github.com/ealtili/soar_cognitive_architecture, emergentmind.com/topics/soar

Key mechanisms:
- **Production-rule based architecture** — all decisions encoded as if-then rules in working memory
- **Deliberative decision cycle:** proposal → selection → application (resolves impasses)
- **Chunking** — the key learning mechanism: when SOAR resolves an impasse, it creates a new production rule ("chunk") that prevents the same impasse in the future → **proceduralization of problem-solving**
- **Reinforcement learning** — numeric preferences on rules improve over time
- **Spatial–visual reasoning** module
- Multiple long-term memory types: procedural, semantic, episodic

**Mapping to LLM Agents:**
| SOAR Mechanism | LLM Agent Equivalent | Current Implementation Gap |
|---|---|---|
| Production rules (if-then) | System prompts / tool schemas | LLM rules are soft, not enforced |
| Working memory | Context window / scratchpad | No structured state management |
| Chunking (impasse → new rule) | Skill creation from experience | Most agents don't learn from failures |
| Episodic memory | Conversation history | No structured episodic recall |
| Decision cycle (propose-select-apply) | ReAct pattern | ReAct lacks explicit impasse detection |
| Reinforcement learning | RLHF / fine-tuning | Not in the agent loop (offline only) |

**Design Pattern:** **Impasse-Driven Chunking** — when an agent fails (impasse), it should create a reusable rule/skill that prevents the same failure class. This is exactly what SOAR's chunking does.

**Modern Implementation:** github.com/ealtili/soar_cognitive_architecture — SOAR enhanced with LangChain, LangGraph, HuggingFace, vector databases for "autonomous agentic AI systems with multi-agent collaboration."

Also see: arxiv.org/html/2512.24113v1 (CogRec) — combines SOAR with LLMs for a cognitive recommender agent.

**Worth Implementing:** ✅ YES — specifically the chunking/impasse-detection mechanism. When an agent encounters a failure, it should automatically create a procedural rule (skill) that handles that case in the future. This is a self-improving mechanism.

### 2.2 ACT-R (Anderson)

**Source:** adaptiverecall.com/act-r/, arxiv.org/html/2505.05083v1, linkedin.com/pulse/act-r-architecture

Key mechanisms:
- **Declarative memory:** symbolic chunks with sub-symbolic activation levels (base-level activation decays, but practice restores it)
- **Procedural memory:** production rules (condition-action pairs)
- **Buffer system:** separate buffers for each module (visual, manual, retrieval, goal, imaginal)
- **Activation-based retrieval:** memory chunks compete for retrieval based on activation values
- **Utility learning:** production rules have utility values that are updated based on success/failure

**Mapping to LLM Agents:**
| ACT-R Mechanism | LLM Agent Equivalent | Production Pattern |
|---|---|---|
| Declarative memory (chunks + activation) | Vector DB with relevance scoring | **Activation-weighted retrieval** — weight memories by recency + frequency |
| Procedural memory (production rules) | Tool definitions / skill files | **Skill utility tracking** — track success rate per skill, prioritize high-utility |
| Buffer system (modular) | Separate context slots per tool/module | **Structured context budgeting** — dedicated slots for different info types |
| Utility learning | Skill success/failure tracking | **Adaptive skill selection** — rank skills by empirical utility |

**Design Pattern:** **Activation-Based Memory Retrieval** — memories should have decaying activation levels based on recency and frequency of use, not just semantic similarity. This prevents context flooding with irrelevant but semantically similar memories.

**Worth Implementing:** ✅ YES — the activation-based memory model is directly implementable in a vector store with time-decay and frequency-weighted scoring.

### 2.3 CLARION (Sun)

**Source:** en.wikipedia.org/wiki/CLARION_(cognitive_architecture), mapadelaconsciencia.es/en/theory/clarion-architecture/

Key innovation: **Dual-level representation** in each subsystem:
- **Bottom level:** subsymbolic, distributed (neural network), implicit processing
- **Top level:** symbolic, explicit rules, conscious processing
- Four subsystems: Action-Centered, Non-Action-Centered, Motivational, Meta-Cognitive

**Design Pattern:** **Dual-Process Agent Architecture** — each cognitive function has both a fast implicit path (LLM direct generation) and a slow explicit path (symbolic reasoning/validation). The meta-cognitive subsystem decides which path to use.

**Mapping to LLM Agents:**
- Bottom level = LLM fast generation (intuitive, pattern-matching)
- Top level = symbolic validator / formal reasoner (deliberative, rule-based)
- Meta-cognitive = router/escalation controller (decides when to invoke symbolic layer)

**Worth Implementing:** ✅ YES — this is the theoretical foundation for tiered determinism. The dual-level structure maps directly to "fast LLM path + slow symbolic verification path" with a meta-cognitive controller deciding when to escalate.

### 2.4 ICARUS (Langley)

**Source:** isle.org/~langley/papers/icarus.csr17.pdf, sciencedirect.com/science/article/pii/S1389041716302182

Key mechanisms:
- **Hierarchical task decomposition** — tasks broken into subtasks recursively
- **Spatial reasoning** — native 3D spatial/visual reasoning
- **Conceptualized skills** — skills as concept-achievement structures
- **Short-term/long-term memory distinction** with conceptual vs. skill memory

**Design Pattern:** **Hierarchical Concept-Based Task Decomposition** — tasks are decomposed based on concept hierarchies, not flat lists. Each subtask achieves a concept state.

**Worth Implementing:** ⚠️ PARTIAL — the hierarchical decomposition pattern is valuable, but ICARUS's spatial reasoning is domain-specific. The concept-hierarchy decomposition could inform better task planning structures.

### 2.5 BDI (Belief-Desire-Intention)

**Source:** en.wikipedia.org/wiki/Belief–desire–intention_software_model, inferensys.com/glossary/.../belief-desire-intention-bdi-model, emergentmind.com/topics/bdi-architectures

Key mechanisms:
- **Beliefs:** agent's model of the world (knowledge base)
- **Desires:** goals / motivational state
- **Intentions:** committed plans (selected from desires)
- **Plan library:** pre-defined plans for achieving goals under specific conditions
- **Commitment strategy:** how long to maintain intentions

**Design Pattern:** **Explicit Belief-Goal-Plan Separation** — the agent maintains separate, inspectable data structures for beliefs (world model), goals (desired states), and committed plans (intentions). This enables:
- Belief revision when new information arrives
- Goal conflict detection
- Plan commitment tracking
- Intention reconsideration

**Worth Implementing:** ✅ YES — this provides the cleanest mental model for agent state management. Beliefs = state store, Goals = task queue, Intentions = active execution plans. Makes agent state fully inspectable and debuggable.

---

## 3. ADVANCED RAG PATTERNS (BEYOND BASIC RAG)

### 3.1 GraphRAG (Microsoft)

**Source:** microsoft.github.io/graphrag/, github.com/microsoft/graphrag, microsoft.com/en-us/research/project/graphrag/

- Builds a **knowledge graph** from input corpus using LLM extraction
- Creates **community summaries** at multiple hierarchy levels
- Uses graph machine learning for query-time augmentation
- Handles **multi-hop reasoning** that vector retrieval cannot reach

**Design Pattern:** **Graph-Structured Retrieval** — instead of (or in addition to) vector similarity, build a knowledge graph with community detection and hierarchical summarization. Query the graph for multi-hop answers.

**Worth Implementing:** ✅ YES — for knowledge-intensive agent tasks. GraphRAG solves the fundamental limitation of vector-only RAG: it cannot answer questions that require connecting information across multiple documents through entity relationships.

### 3.2 HyDE (Hypothetical Document Embeddings)

**Source:** emergentmind.com/topics/hypothetical-document-embeddings-hyde, ragsimplified.hashnode.dev

- LLM generates a **hypothetical answer document** at query time
- Uses the embedding of that hypothetical document (not the raw query) for retrieval
- Hypothetical document is closer in embedding space to real documents than the query itself

**Design Pattern:** **Query-to-Answer-Embedding Transformation** — transform the user query into a hypothetical answer before retrieval, improving semantic match.

**Worth Implementing:** ✅ YES — low cost, high impact. One extra LLM call per retrieval to generate the hypothetical document, then embed it for search. Simple to add as a retrieval preprocessing step.

### 3.3 RAG-Fusion (Reciprocal Rank Fusion)

**Source:** medium.com/@askadam7096/query-transformation-in-advanced-rag

- Generate **multiple query variants** from the original query
- Execute parallel retrieval for each variant
- Fuse results using **Reciprocal Rank Fusion (RRF)**
- Combines strengths of different query phrasings

**Design Pattern:** **Multi-Query Fusion Retrieval** — expand a single query into multiple semantic variants, retrieve for each, and fuse rankings.

**Worth Implementing:** ✅ YES — cheap (one LLM call for query expansion), parallelizable, and significantly improves recall on ambiguous queries.

### 3.4 FLARE (Forward-Looking Active Retrieval)

**Source:** github.com/jzbjyb/FLARE, learnprompting.org/docs/.../flare-active-rag

- LLM generates sentence-by-sentence
- **Actively decides when to retrieve** by predicting the upcoming sentence
- If the model's confidence in the next sentence is low, it triggers retrieval
- Uses the generated-so-far context + prediction to formulate the retrieval query
- **Dynamic, just-in-time retrieval** rather than upfront

**Design Pattern:** **Confidence-Triggered Active Retrieval** — the agent monitors its own generation confidence and triggers retrieval dynamically when uncertain, rather than retrieving upfront regardless of need.

**Worth Implementing:** ✅ YES — directly relevant to tiered determinism. The confidence-triggered retrieval pattern maps to "only escalate to deterministic retrieval when the LLM is uncertain." Saves cost (no unnecessary retrieval) and improves accuracy (retrieves exactly when needed).

### 3.5 Self-RAG

**Source:** medium.com/@inkollusrivarsha0287/beyond-blind-retrieval, atlan.com/know/advanced-rag-techniques/

- LLM is trained to perform **three interleaved tasks**: Retrieve, Generate, Critique
- On each query, model first decides if **external knowledge is needed**
- After retrieval, model **critiques** retrieved documents for relevance
- After generation, model **verifies** if the output is supported by retrieved docs
- Uses **reflection tokens** (retrieve/no-retrieve, relevant/irrelevant, supported/not-supported)

**Design Pattern:** **Self-Critical Retrieval Pipeline** — the LLM itself manages the retrieval decision, document critique, and output verification, creating a self-regulating RAG loop.

**Worth Implementing:** ✅ YES — the critique and verification stages are exactly the kind of self-checking that reduces hallucination. Even without the fine-tuned reflection tokens, the pattern of "generate → critique against sources → verify → revise" is implementable via prompting.

### 3.6 CRAG (Corrective RAG)

**Source:** pinecone.io/learn/advanced-rag-techniques/, datacamp.com/tutorial/corrective-rag-crag

- Retrieves documents using standard RAG
- **Evaluates retrieved documents** for quality/relevance
- If retrieval quality is poor: triggers **web search** or other corrective action
- Three-tier assessment: Correct, Incorrect, Ambiguous
- Uses a lightweight retrieval evaluator (not full LLM)

**Design Pattern:** **Retrieval Quality Assessment + Correction** — after retrieval, assess document quality before use. If poor, escalate to alternative retrieval (web search, different DB, etc.).

**Worth Implementing:** ✅ YES — the retrieval quality assessment prevents the agent from hallucinating based on poor retrieval results. The escalation pattern (bad retrieval → web search) is a concrete instance of tiered determinism.

### 3.7 RAPTOR (Recursive Abstractive Processing for Tree-Organized Retrieval)

**Source:** arxiv.org/abs/2401.18059, medium.com/@amrita.thakur/raptor

- Builds a **hierarchical tree of summaries** from documents
- Leaf nodes = original text chunks
- Internal nodes = LLM-generated summaries of children
- Root = global summary
- Retrieval searches across **all levels** of the tree
- Enables answering questions at different abstraction levels

**Design Pattern:** **Multi-Resolution Retrieval** — store information at multiple levels of abstraction (detail → summary → global) and retrieve at the appropriate level for the query.

**Worth Implementing:** ✅ YES — the hierarchical summary structure is pre-computed (amortized cost) and enables both detailed and high-level retrieval from the same index.

---

## 4. PLANNING ALGORITHMS

### 4.1 HTN (Hierarchical Task Network) Planning

**Source:** lyzr.ai/glossaries/hierarchical-task-networks-2/, aiwiki.ai/wiki/agent_planning

- Decomposes compound tasks into primitive tasks via **methods** (decomposition rules)
- Each method specifies: preconditions, subtasks, constraints
- Planner selects methods to decompose tasks until all are primitive
- **Domain knowledge encoded in the decomposition methods**

**Design Pattern:** **Domain-Specific Task Decomposition Rules** — rather than asking the LLM to decompose tasks freely, encode decomposition strategies as explicit rules. The LLM selects which decomposition rule to apply, but the rule structure ensures valid task hierarchies.

**Worth Implementing:** ✅ YES — directly maps to skill/workflow systems. Each skill defines its decomposition strategy as an explicit HTN method. The LLM selects the method, but the method's structure is deterministic.

### 4.2 STRIPS / PDDL Planning

**Source:** en.wikipedia.org/wiki/Planning_Domain_Definition_Language, arxiv.org/pdf/2503.18971, emergentmind.com/topics/hybrid-llm-pddl-planning

- **STRIPS:** actions have preconditions and effects (add/delete lists)
- **PDDL:** standardized language for describing planning domains
- Modern hybrid approaches: LLM translates natural language → PDDL, then symbolic planner solves
- Survey finding: "LLMs as Planning Formalizers" — LLMs are better at *formalizing* planning problems than *solving* them

**Design Pattern:** **LLM as Problem Formalizer + Symbolic Solver** — the LLM translates the user's natural language request into a formal planning problem (PDDL), then a deterministic planner (Fast Downward, etc.) solves it. This separates the fuzzy translation step from the precise solving step.

**Worth Implementing:** ✅ YES — for tasks with clear state spaces and action sets. The key insight is that LLMs are better at formalizing than solving. Use the LLM for formalization (where it's good) and a deterministic planner for solving (where it's reliable). This is a direct tiered determinism pattern.

### 4.3 Monte Carlo Tree Search (MCTS) for Agents

**Source:** people.cs.aau.dk/~alto/papers/socs20.pdf, emergentmind.com/topics/alphago-style-search, linkedin.com/pulse/day-13-monte-carlo-tree-search

- **Selection:** traverse tree using UCT (upper confidence bound)
- **Expansion:** add new child nodes
- **Simulation:** rollout from new node to estimate value
- **Backpropagation:** update node statistics
- Applied to HTN planning (combining MCTS with heuristic search in Panda planner)
- AlphaGo-style: neural net guides MCTS for policy + value estimation

**Design Pattern:** **Stochastic Tree Search over Agent Actions** — instead of greedy LLM action selection, use MCTS to explore multiple action sequences, simulate outcomes, and select the action with highest expected value.

**Worth Implementing:** ⚠️ PARTIAL — MCTS is expensive (many LLM calls for simulation). Worth implementing for high-stakes, reversible decisions (e.g., code generation with verification). For most agent tasks, the cost is too high. Could implement a lightweight version: sample N candidate actions, evaluate each with a fast verifier, select the best.

### 4.4 Combined MCTS + HTN

**Source:** people.cs.aau.dk/~alto/papers/socs20.pdf

- MCTS combined with heuristic search in the Panda HTN planner
- Addresses the limitation that HTN decomposition can be exponential

**Design Pattern:** **Stochastic-Guided Hierarchical Decomposition** — use MCTS to select which HTN decomposition method to apply at each step, rather than exhaustive search.

**Worth Implementing:** ⚠️ RESEARCH — promising but requires significant implementation effort. Better to start with simple HTN decomposition and add MCTS only where decomposition branching is high.

---

## 5. REASONING FRAMEWORKS

### 5.1 Chain-of-Thought (CoT)

**Source:** emergentmind.com (multiple), long-cot.github.io/

- LLM generates intermediate reasoning steps before the final answer
- Simple to implement: just add "Let's think step by step" or show reasoning examples
- Foundation for most advanced reasoning frameworks

**Design Pattern:** **Explicit Intermediate Reasoning** — force the model to externalize its reasoning process, making it inspectable and correctable.

**Worth Implementing:** ✅ YES — baseline. Every agent should use CoT by default.

### 5.2 Tree-of-Thoughts (ToT)

**Source:** arxiv.org/html/2401.14295v3, emergentmind.com/topics/tree-of-thought-tot, learnprompting.org/docs/.../tree_of_thoughts, zeroentropy.dev/concepts/tree-of-thought/

- Generalizes CoT: explores a **tree of reasoning paths** instead of a single chain
- Each node = a reasoning step (thought)
- **Branching:** generate multiple candidate next-steps
- **Evaluation:** score each thought for quality
- **Search:** BFS or DFS over the thought tree
- **Backtracking:** abandon poor branches
- Modular architecture: separate agents for prompting, checking, memory, control
- Up to 74% solution rate on creative tasks (vs ~20% for CoT)

**Design Pattern:** **Search-Based Reasoning with Evaluation and Backtracking** — the agent generates multiple reasoning paths, evaluates each intermediate step, and backtracks from dead ends.

**Worth Implementing:** ✅ YES — for complex multi-step reasoning tasks. The key value is the **evaluation** step: each thought is scored before proceeding. This is a natural place for deterministic evaluation (tiered determinism).

### 5.3 Graph-of-Thoughts (GoT)

**Source:** arxiv.org/pdf/2308.09687, emergentmind.com/topics/graph-of-thoughts-got

- Generalizes ToT: reasoning is a **directed graph**, not just a tree
- Each vertex = a thought; each edge = dependency between thoughts
- Supports **aggregation** (merge multiple thoughts into one), **refinement** (improve a thought), **branching** (split a thought)
- More flexible than tree: can combine insights from different branches

**Design Pattern:** **Graph-Structured Reasoning with Aggregation** — reasoning as a graph allows merging insights from parallel exploration paths, which trees cannot do.

**Worth Implementing:** ⚠️ PARTIAL — more powerful than ToT but significantly more complex. The aggregation operation (merging multiple reasoning paths) is valuable for complex analysis tasks. Worth implementing for tasks where different reasoning approaches should be combined.

### 5.4 Algorithm-of-Thoughts (AoT)

**Source:** arxiv.org/abs/2308.10379, datasciencedojo.com/blog/algorithm-of-thoughts/

- Guides LLM through **algorithmic reasoning pathways** using in-context examples
- Exploits the **recurrence dynamics** of LLMs
- Single evolving thought context chain (mutable, not tree-structured)
- Achieves broader exploration with **1-2 queries** (vs many for ToT)
- Balance between structured reasoning (CoT) and dynamic adaptability (ToT)

**Design Pattern:** **Algorithmic In-Context Guidance** — provide algorithmic exemplars in the prompt that guide the LLM's reasoning along an algorithmic path, achieving search-like exploration without multiple LLM calls.

**Worth Implementing:** ✅ YES — most cost-effective reasoning enhancement. Single query, algorithmic structure, broad exploration. The key is crafting the in-context algorithmic examples.

### 5.5 Self-Consistency

**Source:** masterprompting.net/learn/intermediate/self-consistency, sincllm.com/blog/does-majority-voting-improve-llm-reliability, medium.com/data-science/prompt-ensembles

- Generate **N independent CoT solutions** (temperature > 0)
- Take **majority vote** on the final answer
- Different valid reasoning paths tend to converge on the same answer; isolated mistakes diverge
- Simple, reliable improvement over single-shot CoT
- Typically N = 5-40 samples

**Design Pattern:** **Ensemble Voting on Reasoning** — generate multiple independent solutions and select the consensus answer. Errors are random, correct answers are consistent.

**Worth Implementing:** ✅ YES — for high-stakes decisions. Cost: N× LLM calls. Can be parallelized. Best for tasks with verifiable/deterministic answers (math, logic, classification). Less useful for open-ended generation.

### 5.6 Reflexion

**Source:** arxiv.org/abs/2303.11366, promptingguide.ai/techniques/reflexion, neurips.cc/virtual/2023/poster/70114

- Agent verbally **reflects on task feedback** after each attempt
- Reflections stored in an **episodic memory buffer**
- On subsequent attempts, the agent retrieves relevant reflections
- "Verbal reinforcement learning" — the agent improves through self-generated verbal feedback
- Architecture: Actor (generates actions) + Evaluator (scores) + Self-Reflector (generates improvement text)

**Design Pattern:** **Episodic Reflection Memory** — after each task attempt, the agent generates a verbal reflection (what went wrong, what to try next), stores it, and retrieves it on future attempts. This is a form of in-context learning from experience.

**Worth Implementing:** ✅ YES — directly enables self-improving agents. The episodic reflection buffer is persistent across sessions. This is the mechanism that makes agents get better with use.

### 5.7 Chain-of-Verification (CoVe)

**Source:** arxiv.org/abs/2309.11495, learnprompting.org/docs/.../chain_of_verification

Four-step process:
1. **Draft** an initial response
2. **Plan verification questions** to check key claims
3. **Answer** verification questions independently (without bias from draft)
4. **Generate final verified response** incorporating verification results

Reduces hallucinations across multiple task types (QA, biography, long-form generation).

**Design Pattern:** **Draft-Verify-Revise Pipeline** — generate a draft, plan fact-checking queries, answer them independently, then revise the draft using verification results.

**Worth Implementing:** ✅ YES — directly addresses hallucination. The key insight is that verification questions are answered independently (preventing the draft from biasing the verification). This is a concrete tiered determinism pattern: LLM generates draft → LLM generates verification → deterministic check → LLM revises.

---

## 6. TOOL USE RESEARCH

### 6.1 Toolformer (Meta AI)

**Source:** arxiv.org/abs/2302.04761, ai.meta.com/research/publications/toolformer/

- Model trained in a **self-supervised** manner to:
  - Decide which APIs to call
  - When to call them
  - What arguments to pass
  - How to incorporate results
- Only needs a handful of demonstrations per API
- Key insight: the model learns to insert API calls at the right position in its generation

**Design Pattern:** **Self-Supervised Tool Integration** — rather than hardcoding tool schemas, the model learns when and how to use tools through self-supervised training on tool-use examples.

**Worth Implementing:** ❌ NO (for production harness) — requires model fine-tuning. But the pattern of "let the model decide when to use tools" is already standard. The key takeaway is that tool-calling positions should be flexible (not just at the end of generation).

### 6.2 Gorilla (UC Berkeley)

**Source:** gorilla.cs.berkeley.edu/, github.com/ShishirPatil/gorilla

- Trained on **1,700+ API documentation** from Torch Hub, TensorFlow Hub, HuggingFace
- Uses **retrieval-aware training** — model trained to use API documentation
- **Berkeley Function Calling Leaderboard (BFCL)** — ongoing benchmark for function calling
- Key finding: GPT-4 sometimes hallucinates non-existent APIs; Gorilla reduces this

**Design Pattern:** **Documentation-Grounded Tool Selection** — tool selection is grounded in actual API documentation (retrieved, not memorized), reducing hallucinated tool calls.

**Worth Implementing:** ✅ YES — the pattern of retrieving tool documentation at query time (rather than relying on the LLM's training data) reduces hallucinated API calls. Use a documentation index + retrieval for tool selection.

### 6.3 AnyTool

**Source:** arxiv.org/abs/2402.04253

- Handles **16,000+ APIs** from RapidAPI
- **Hierarchical API retriever** — structured retrieval over massive API space
- **Self-reflective** agent — evaluates its own API calls
- **DFSDT (Depth-First Search Decision Tree)** — explores API call sequences
- Introduces AnyToolBench for evaluation

**Design Pattern:** **Hierarchical Tool Retrieval + Self-Reflective Execution** — for large tool spaces, use hierarchical retrieval (category → subcategory → specific tool), then self-evaluate each tool call.

**Worth Implementing:** ✅ YES — the hierarchical retrieval pattern is essential when the tool space exceeds what fits in context. Self-reflection on tool call results adds a verification layer.

### 6.4 ToolBench / ToolLLM

**Source:** github.com/OpenBMB/ToolBench, emergentmind.com/topics/toolbench

- **16,464 real-world APIs**, 126,486 instruction instances
- **DFSDT** (Depth-First Search Decision Tree) for tool use exploration
- **ToolEval** — automated evaluator with 87.1% agreement with humans on pass rate
- **ToolLLaMA** — fine-tuned model with lower API hallucination than ChatGPT

**Design Pattern:** **Decision-Tree Exploration of Tool Sequences** — when multiple tool call sequences could solve a task, explore them as a decision tree (DFS), not greedily.

**Worth Implementing:** ⚠️ PARTIAL — the DFSDT pattern is valuable for complex multi-tool tasks but adds latency. Worth implementing for tasks that require chaining multiple tools where the optimal sequence is unclear.

---

## 7. AGENT BENCHMARKS

### 7.1 AgentBench

**Source:** arxiv.org/abs/2308.03688

- **8 distinct environments** (OS, DB, KG, Card game, Lateral thinking, House-holding, Web shopping, Web browsing)
- Evaluates LLM-as-Agent reasoning and decision-making
- Multi-dimensional: covers different agent capabilities

**Design Pattern:** **Multi-Environment Evaluation** — evaluate agents across diverse environments, not single tasks, to identify capability gaps.

**Worth Implementing:** ⚠️ REFERENCE — use as evaluation methodology inspiration, not direct implementation. Build a multi-environment eval suite tailored to your agent's domain.

### 7.2 GAIA (General AI Assistants)

**Source:** huggingface.co/papers/2311.12983, futureagi.com/glossary/gaia-benchmark/

- Real-world questions requiring **reasoning, tool use, multimodality**
- Easy for humans (~92% accuracy), hard for AI (~15% for GPT-4 at launch)
- 3 difficulty levels based on number of steps and tool use complexity
- Tests **multi-step reasoning with real-world grounding**

**Design Pattern:** **Human-Reference Benchmark** — benchmark tasks that humans solve easily but challenge AI agents, revealing where agent reasoning breaks down.

**Worth Implementing:** ⚠️ REFERENCE — use GAIA-style tasks for internal evaluation. The key insight is to include tasks with verifiable correct answers that require multi-step reasoning + tool use.

### 7.3 WebArena

**Source:** callsphere.ai/blog/ai-agent-benchmarks-competitions

- **Web navigation benchmark** — agents interact with real websites
- Tests: navigation, information extraction, transaction completion
- Self-contained websites (not live web) for reproducibility

**Design Pattern:** **Interactive Environment Benchmark** — evaluate agents in realistic interactive environments where actions have consequences (state changes).

**Worth Implementing:** ⚠️ REFERENCE — relevant if your agent does web interaction. The pattern of testing in self-contained reproducible environments is good methodology.

### 7.4 SWE-bench

**Source:** github.com/SWE-bench/SWE-bench, swebench.com/

- **Real GitHub issues** — agent must generate patches that resolve them
- Given: codebase + issue description → must produce: working patch
- **SWE-bench Verified** (500 curated), SWE-bench Lite (300), Full (2,294)
- Tests: code understanding, debugging, patch generation, test passing
- Leading benchmark for coding agents (Claude Code, Devin, etc.)

**Design Pattern:** **End-to-End Task Completion with Verification** — the agent must not just produce an answer but a *working solution* that passes tests. Verification is built into the benchmark.

**Worth Implementing:** ⚠️ REFERENCE — the pattern of "task completion verified by tests" is directly applicable to any agent harness. Build verification into every agent task.

### 7.5 τ-bench (Tau-Bench)

**Source:** github.com/sierra-research/tau-bench, sierra.ai/blog/tau-bench-shaping-development-evaluation-agents, benchmarkingagents.com/tau-bench/

- **Customer service agent benchmark** — realistic retail and airline tasks
- **Tool-agent-user interaction** — three-party interaction (agent, tools, user)
- **Policy adherence** — agents must follow company policies exactly
- **User simulation** — realistic user behavior (not scripted prompts)
- Reveals: agents behave differently with real user interactions vs scripted prompts

**Design Pattern:** **Policy-Adherence Evaluation with Realistic User Simulation** — evaluate not just task completion but *policy compliance* under realistic user interaction patterns.

**Worth Implementing:** ⚠️ REFERENCE — the policy-adherence pattern is directly relevant to guardrails. Your agent harness should evaluate whether agents comply with defined policies under adversarial user behavior.

### 7.6 AgentBoard

**Source:** arxiv.org/abs/2401.13178, emergentmind.com/topics/agentboard

- **9 diverse tasks**, 1,013 environments
- **Fine-grained progress metrics** — not just pass/fail, but step-by-step progress
- **Multi-turn evaluation** — evaluates the full trajectory, not just final answer
- Open-source evaluation framework

**Design Pattern:** **Trajectory-Level Evaluation with Fine-Grained Metrics** — evaluate not just whether the agent succeeded, but how it got there. Track progress at each step.

**Worth Implementing:** ✅ YES — the fine-grained, trajectory-level evaluation approach is directly applicable. Build step-by-step progress tracking into your agent harness for debugging and improvement.

---

## 8. GUARDRAIL FRAMEWORKS

### 8.1 NeMo Guardrails (NVIDIA)

**Source:** github.com/NVIDIA-NeMo/Guardrails, docs.nvidia.com/nemo/guardrails/home

- **Colang** — event-driven DSL for defining guardrail flows
- **Five pipeline stages:** input rails, dialog rails, retrieval rails, execution rails, output rails
- **Async-first** architecture (sync and async APIs)
- Programmable: can define complex conditional flows, not just filters
- Open-source (Apache 2.0)

**Design Pattern:** **Multi-Stage Programmable Guardrail Pipeline** — guardrails aren't just input/output filters; they're a programmable pipeline with multiple stages, each with its own rules.

**Worth Implementing:** ✅ YES — the multi-stage architecture (input → dialogue → retrieval → execution → output) is the right structure for a production harness. Each stage can have its own determinism level.

### 8.2 Guardrails AI

**Source:** guardrailsai.com, github.com/guardrails-ai/guardrails_pii

- **Composable validators** — PII, toxicity, format, competitor-mention, etc.
- **Hub** of pre-built validators
- **Automatic retry on validation failure** — if output fails validation, retry with feedback
- Uses Presidio + GLiNER for PII detection
- Open-source (Python)

**Design Pattern:** **Composable Validator Hub with Auto-Retry** — validators are modular, composable, and when validation fails, the system automatically retries with the failure feedback.

**Worth Implementing:** ✅ YES — the composable validator pattern and auto-retry-on-failure are directly applicable. The retry-with-feedback pattern is a form of self-correction.

### 8.3 Llama Guard 3 (Meta)

**Source:** developer.meta.com/ai/docs/model-cards-and-prompt-formats/llama-guard-3/, github.com/meta-llama/PurpleLlama

- **Fine-tuned safety classifier** (1B, 8B, 11B vision variants)
- Classifies inputs and responses across **multiple safety categories**
- Modular policy adaptation
- Open-source

**Design Pattern:** **Dedicated Safety Classification Model** — use a separate, smaller, specialized model for safety classification rather than the main LLM.

**Worth Implementing:** ✅ YES — a dedicated guardrail model is cheaper and more reliable than asking the main LLM to self-guard. The 1B variant is fast enough for production.

### 8.4 Lakera Guard

**Source:** lakera.ai/blog/guide-to-prompt-injection, aipromptshub.co/safety/ai-guardrails-platforms-compared

- **SaaS API** for prompt injection and jailbreak defense
- Real-time detection and blocking
- Sub-100ms response time
- Targets: prompt injection, PII leakage, jailbreak attacks, toxic output

**Design Pattern:** **Real-Time Input Sanitization SaaS** — specialized external service for prompt injection defense with low latency.

**Worth Implementing:** ⚠️ OPTIONAL — if building in-house, the pattern of dedicated prompt-injection detection is worth implementing. Using Lakera as a service is an alternative.

### 8.5 Protect AI

**Source:** protectai.com/, github.com/protectai/modelscan, protectai.com/modelscan

- **ModelScan** — scans ML models for unsafe code (pickle, H5, SavedModel formats)
- **Guardian** — ML supply chain security
- **Rebuff** — open-source canary-token defense against prompt injection
- Focus: ML supply chain security, not runtime guardrails

**Design Pattern:** **ML Supply Chain Security + Canary Token Defense** — scan models for malicious code before deployment, and use canary tokens to detect prompt injection.

**Worth Implementing:** ⚠️ PARTIAL — ModelScan is good practice for any model deployment. Rebuff (canary tokens) is a clever, cheap defense against data exfiltration via prompt injection.

---

## 9. STRUCTURED OUTPUT APPROACHES

### 9.1 Outlines

**Source:** zenvanriel.com/ai-engineer-blog/outlines-structured-generation/, particula.tech/blog/stop-parsing-llm-json-regex-constrained-decoding

- **Constrained decoding** — masks invalid tokens at sample time
- Supports: JSON schema, regex patterns, context-free grammars
- Output is **guaranteed** to match the schema (structurally impossible to violate)
- Works at the logits level — no post-hoc parsing or retrying needed

**Design Pattern:** **Logit-Level Constrained Decoding** — enforce output structure at the token generation level, not after generation. The model *cannot* produce invalid output.

**Worth Implementing:** ✅ YES — this is the gold standard for structured output. If you control the inference stack, use constrained decoding. Zero parsing failures by construction.

### 9.2 Instructor

**Source:** python.useinstructor.com/, markaicode.com/llm-structured-output-production/

- **Pydantic model** validation + automatic retry
- Works with 15+ providers (OpenAI, Anthropic, Google, Ollama, DeepSeek)
- **Automatic retry on validation failure** with error feedback
- Supports nested objects, streaming
- Multi-language (Python, TypeScript, Go, etc.)

**Design Pattern:** **Schema Validation + Retry with Feedback** — define expected output as a Pydantic model, validate LLM output against it, and if validation fails, retry with the error message as feedback.

**Worth Implementing:** ✅ YES — if you can't do constrained decoding (using closed APIs), Instructor is the best alternative. The retry-with-feedback pattern is simple and effective.

### 9.3 Guidance (Microsoft → guidance-ai)

**Source:** github.com/guidance-ai/llguidance, engineersofai.com/docs/llms/structured-generation/lmql-and-guidance

- **Template-based generation control** — interleaves prompts with constrained sections
- **llguidance** — super-fast constrained decoding engine
- Supports context-free grammars, JSON schemas
- More flexible than pure schema: can have some free-text and some constrained sections

**Design Pattern:** **Mixed Free-Text + Constrained Generation** — not everything needs to be structured. Use templates that allow free-text in some sections and enforce structure in others.

**Worth Implementing:** ✅ YES — the template approach is more flexible than pure schema enforcement. Useful for agents that need both reasoning (free text) and action selection (structured).

### 9.4 LMQL

**Source:** lmql.ai/, engineersofai.com/docs/llms/structured-generation/lmql-and-guidance, emergentmind.com/topics/language-model-query-language-lmql

- **SQL-inspired query language** for LLMs
- Constraints expressed as **WHERE clauses**
- **Distribution mode** — returns probability distribution over constrained choices (not just argmax)
- **Nested queries** — modular, reusable prompt components
- Backend-agnostic

**Design Pattern:** **Declarative LLM Query Language** — express what you want from the LLM declaratively (with constraints), not imperatively (prompting tricks).

**Worth Implementing:** ⚠️ RESEARCH — interesting for complex multi-constraint queries, but the learning curve and tooling overhead may not be worth it for most production use cases. The distribution mode (getting probabilities, not just answers) is unique and useful for uncertainty estimation.

### 9.5 Comparison Matrix

| Tool | Mechanism | Guarantee Level | Latency Impact | API Dependency |
|---|---|---|---|---|
| **Outlines** | Logit masking | 100% structural | Minimal (logits) | Needs logits access |
| **Instructor** | Pydantic + retry | ~99% (with retries) | 1-3× on failure | Any API |
| **Guidance** | Template + CFG | 100% structural | Minimal | Needs logits access |
| **LMQL** | Query language | 100% structural | Minimal | Backend-agnostic |
| **JSON Mode** (OpenAI) | API-level | ~99% | Minimal | OpenAI only |

**Recommendation:** Use Outlines/Guidance if you control inference. Use Instructor if using closed APIs. Use JSON mode as a fallback.

---

## 10. SELF-IMPROVING AGENT SYSTEMS

### 10.1 Voyager (NVIDIA)

**Source:** arxiv.org/abs/2305.16291, github.com/MineDojo/Voyager, voyager.minedojo.org/

Three key components:
1. **Automatic curriculum** — maximizes exploration by generating new tasks
2. **Ever-growing skill library** — executable code for storing/retrieving complex behaviors
3. **Iterative prompting mechanism** — incorporates environment feedback, execution errors, and self-verification

Key results:
- 3.3× more unique items, 2.3× longer distances, 15.3× faster tech tree milestones
- Skills are **temporally extended, interpretable, and compositional**
- Skill library **transfers to new worlds**
- **No parameter fine-tuning** — pure in-context learning

**Design Pattern:** **Skill Library + Automatic Curriculum + Self-Verification** — the agent builds a growing library of executable skills, generates its own curriculum (new tasks to attempt), and verifies its own work. This is the production pattern for self-improving agents.

**Worth Implementing:** ✅ YES — the skill library pattern is directly applicable. Agents should:
1. Store successful action sequences as reusable skills (Voyager pattern)
2. Retrieve and compose skills for new tasks
3. Self-verify outputs before committing
4. Generate progressively harder tasks (automatic curriculum)

### 10.2 Reflexion (Verbal Reinforcement Learning)

**Source:** arxiv.org/abs/2303.11366, NeurIPS 2023

- Agent reflects verbally on task feedback
- Reflections stored in **episodic memory buffer**
- On retry, agent retrieves relevant past reflections
- Improves over multiple attempts without parameter updates

**Design Pattern:** **Persistent Episodic Reflection Buffer** — the agent maintains a buffer of past reflections (verbal self-critiques) that persists across attempts and sessions.

**Worth Implementing:** ✅ YES — this is the simplest form of agent self-improvement. No fine-tuning needed, just structured storage and retrieval of self-reflections.

### 10.3 Self-Improving Agents (Stanford CS329A + NeurIPS 2025 Survey)

**Source:** cs329a.stanford.edu/, yoheinakajima.com/better-ways-to-build-self-improving-ai-agents/, arxiv.org/abs/2512.02731

Key approaches surveyed:
- **STaR** (Self-Taught Reasoner) — generate reasoning, filter by correctness, fine-tune on correct ones
- **SPIN** (Self-Play Fine-Tuning) — self-play for improvement
- **SEAL** (Self-Improving through Language) — model generates its own training data
- **Gödel Agent** — self-modifying agent that rewrites its own prompts
- **SICA** — self-improving through self-challenging
- **Self-Challenging Agents** (NeurIPS 2025) — agents generate challenges for themselves
- **SiriuS** — self-improving through skill library accumulation

Unified theory (arxiv.org/abs/2512.02731): All self-improvement methods are specific realizations of a "Generate-Verify-Update" (GVU) operator satisfying a Variance Inequality through filtration.

**Design Pattern:** **Generate-Verify-Update Loop** — all self-improving agents follow a pattern: generate candidate improvements, verify they're actually better, update the agent. The verification step is where determinism matters.

**Worth Implementing:** ✅ YES — implement the GVU loop. The verification step should use deterministic checks where possible (tests, type checking, formal verification) and LLM-based evaluation as fallback.

### 10.4 Gödel Agent (Self-Modifying Prompts)

**Source:** yoheinakajima.com/better-ways-to-build-self-improving-ai-agents/

- Agent **rewrites its own system prompt** based on performance
- Meta-learning: the agent optimizes its own instructions
- Key risk: can degrade if self-modification goes wrong

**Design Pattern:** **Self-Optimizing Prompt Layer** — the agent's instructions are not static; they evolve based on empirical performance.

**Worth Implementing:** ⚠️ CAREFUL — powerful but risky. Implement with guardrails: keep a backup of the best-performing prompt, evaluate new prompts on a held-out test set before deployment, and allow rollback.

---

## 11. MEMORY-AUGMENTED NEURAL NETWORKS

### 11.1 Agent Memory Taxonomy

**Source:** aiagentmemory.org/, github.com/OlyaTi/Awesome-Agent-Memory-TeleAI, emergentmind.com/topics/episodic-memory-em, arxiv.org/html/2603.07670v1

Memory types for agents:

| Memory Type | Content | Persistence | Retrieval Method | Analogy |
|---|---|---|---|---|
| **Working** | Current task state, context | Session | Direct access | RAM |
| **Episodic** | Past experiences, trajectories | Persistent | Similarity + temporal | Autobiographical |
| **Semantic** | General knowledge, facts | Persistent | Semantic similarity | Knowledge base |
| **Procedural** | Skills, how-to patterns | Persistent | Skill matching | Muscle memory |

**Design Pattern:** **Four-Type Memory Architecture** — an agent should maintain four distinct memory stores with different lifecycles, retrieval methods, and update rules:
1. **Working memory:** context window + scratchpad (session-scoped)
2. **Episodic memory:** vector store of past interactions (persistent, similarity + temporal retrieval)
3. **Semantic memory:** knowledge base / knowledge graph (persistent, semantic retrieval)
4. **Procedural memory:** skill library (persistent, task-pattern matching)

**Worth Implementing:** ✅ YES — this four-type architecture is the right structure for agent memory. Most LLM agents only have working memory (context window). Adding episodic and procedural memory enables learning from experience.

### 11.2 Mem^p (Procedural Memory for Agents)

**Source:** arxiv.org/html/2508.06433v2

- Explores agent procedural memory specifically
- Strategies enhance learning efficiency, decision quality, adaptability
- Procedural memory = learned action patterns that can be retrieved and replayed

**Design Pattern:** **Procedural Memory as Executable Skill Patterns** — store successful action sequences as patterns that can be retrieved by task similarity and replayed/adapted for new tasks.

**Worth Implementing:** ✅ YES — this is the Voyager skill library pattern formalized. Store proven action sequences, retrieve by task similarity, adapt for new context.

---

## 12. AGENT ORCHESTRATION

### 12.1 Graph-Based Multi-Agent Coordination

**Source:** getrush.ai/share/zkFj7UsJ1Y0

- Multi-agent systems with **graph coordination** — agents are nodes, communication is edges
- Critical for multi-agent graphs where nodes must **coordinate and validate decisions**
- Recent research (2025-2026) on graph-based agent topologies

**Design Pattern:** **Graph-Structured Multi-Agent Topology** — model multi-agent coordination as a graph where edges define communication and validation relationships.

**Worth Implementing:** ⚠️ PARTIAL — for production, simple hierarchical orchestration (supervisor + workers) is sufficient. Graph-based coordination adds complexity that's only needed for large-scale multi-agent systems.

### 12.2 State-Serialization with Durable Shared State

**Source:** arxiv.org/html/2604.09618v2

- Agent frameworks (AutoGen, LangGraph) expose state-serialization APIs
- But they leave **durable shared state, freshness checks, and per-action authorization** to the application
- Gap: no framework provides durable, consistent shared state for multi-agent coordination

**Design Pattern:** **Durable Shared State Store for Multi-Agent Coordination** — agents need a durable, consistent shared state store with freshness checks and per-action authorization.

**Worth Implementing:** ✅ YES — for multi-agent scenarios. The gap identified (no framework provides durable shared state) is a real production need. Build a state store with versioning, freshness checks, and authorization.

---

## SUMMARY: PRIORITY IMPLEMENTATION MATRIX

### Tier 1 — Implement Immediately (Core to Tiered Determinism)

| Pattern | Source | Category |
|---|---|---|
| **Symbolic Validator in Agent Loop** | Neuro-symbolic AI research | Determinism |
| **LLM as Formalizer + Symbolic Solver** | PDDL/HTN planning | Planning |
| **Dual-Process Architecture (fast + slow paths)** | CLARION | Architecture |
| **BDI State Separation (Belief/Goal/Intention)** | BDI model | Architecture |
| **Four-Type Memory Architecture** | Agent memory research | Memory |
| **Episodic Reflection Buffer** | Reflexion | Self-improvement |
| **Skill Library + Self-Verification** | Voyager | Self-improvement |
| **Constrained Decoding (Outlines/Guidance)** | Structured output | Determinism |
| **Schema Validation + Retry (Instructor)** | Structured output | Determinism |
| **Draft-Verify-Revise Pipeline** | Chain-of-Verification | Anti-hallucination |
| **Multi-Stage Guardrail Pipeline** | NeMo Guardrails | Safety |
| **Dedicated Guardrail Model** | Llama Guard 3 | Safety |
| **Composable Validators + Auto-Retry** | Guardrails AI | Safety |
| **Confidence-Triggered Active Retrieval** | FLARE | RAG |
| **Retrieval Quality Assessment + Correction** | CRAG | RAG |
| **Self-Critical Retrieval Pipeline** | Self-RAG | RAG |

### Tier 2 — Implement for Advanced Capabilities

| Pattern | Source | Category |
|---|---|---|
| **Impasse-Driven Chunking (learn from failures)** | SOAR | Self-improvement |
| **Activation-Based Memory Retrieval** | ACT-R | Memory |
| **Hierarchical Tool Retrieval** | AnyTool | Tool use |
| **Graph-Structured Retrieval (GraphRAG)** | Microsoft | RAG |
| **Multi-Resolution Retrieval (RAPTOR)** | RAPTOR | RAG |
| **HyDE (hypothetical document retrieval)** | HyDE | RAG |
| **Multi-Query Fusion (RAG-Fusion)** | RAG-Fusion | RAG |
| **Tree-of-Thoughts with Evaluation** | ToT | Reasoning |
| **Algorithm-of-Thoughts (in-context algorithm)** | AoT | Reasoning |
| **Self-Consistency Voting** | Self-Consistency | Reasoning |
| **HTN Decomposition Rules** | HTN planning | Planning |
| **Trajectory-Level Evaluation** | AgentBoard | Evaluation |
| **Generate-Verify-Update Loop** | Self-improving agents | Self-improvement |

### Tier 3 — Research / Optional

| Pattern | Source | Category |
|---|---|---|
| **MCTS for Agent Action Selection** | AlphaGo-style search | Planning |
| **Graph-of-Thoughts** | GoT | Reasoning |
| **LMQL Declarative Queries** | LMQL | Structured output |
| **Gödel Agent (self-modifying prompts)** | Self-improving agents | Self-improvement |
| **Formal Verification (Lean 4)** | Type-Checked Compliance | Determinism |
| **Graph-Based Multi-Agent Topology** | Multi-agent research | Orchestration |
| **Canary Token Defense** | Rebuff/Protect AI | Security |

---

## KEY INSIGHTS FOR TIERED DETERMINISM ARCHITECTURE

1. **The LLM→Symbolic pattern is the core of tiered determinism:** The LLM generates candidates; the symbolic layer validates. This appears in: neuro-symbolic AI, PDDL planning (LLM formalizes, solver solves), Chain-of-Verification (LLM drafts, verifier checks), CRAG (retriever retrieves, evaluator assesses).

2. **Cognitive architectures already solved the memory problem:** SOAR, ACT-R, and CLARION all identify the same four memory types (working, episodic, semantic, procedural) and the same learning mechanism (chunking/proceduralization from experience). Modern LLM agents have only working memory.

3. **The dual-process theory maps perfectly to tiered determinism:** CLARION's bottom level (fast, implicit, neural) = LLM direct generation. CLARION's top level (slow, explicit, symbolic) = symbolic verification. The meta-cognitive controller = the tier escalation logic.

4. **Self-improvement is a solved pattern:** Voyager (skill library), Reflexion (episodic reflection), and the GVU loop (generate-verify-update) all converge on the same architecture: generate → evaluate → store what works. The verification step is where determinism matters.

5. **Constrained decoding > post-hoc validation:** When you control the inference stack, logit-level constrained decoding (Outlines, Guidance) makes invalid output structurally impossible. This is the strongest form of determinism.

6. **Guardrails should be multi-stage and composable:** NeMo's five-stage pipeline (input → dialogue → retrieval → execution → output) is the right architecture. Guardrails AI's composable validators with auto-retry is the right implementation pattern.

7. **LLMs are better at formalizing than solving:** The PDDL planning survey shows LLMs excel at translating natural language to formal problem descriptions, but struggle to solve the formal problems. Use LLMs for formalization, deterministic solvers for execution.

8. **Retrieval should be active and self-critical:** FLARE (retrieve when uncertain), Self-RAG (critique retrieved documents), and CRAG (assess retrieval quality) all show that passive upfront retrieval is insufficient. The agent should actively decide when and what to retrieve, and critique what it gets.

9. **Benchmark insights:** τ-bench reveals that policy adherence under realistic user interaction is the hardest problem. AgentBoard shows that trajectory-level (not just outcome-level) evaluation is necessary. SWE-bench shows that built-in test verification is the gold standard for evaluation.

10. **The Generate-Verify-Update (GVU) loop is universal:** Every self-improving agent system — from Reflexion to STaR to Voyager to Gödel Agent — follows this pattern. The verification step is the key differentiator: deterministic verification (tests, formal methods) > LLM self-evaluation > no verification.