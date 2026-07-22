# Brain Function → AI Agent Architecture Mapping

**Purpose:** Map findings from cognitive neuroscience to actionable design patterns for a production-grade AI agent harness. The goal: improve reliability, reduce hallucination, and optimize the fast/cheap vs. slow/expensive processing trade-off.

---

## 1. Predictive Processing / Predictive Coding (Friston, Clark)

### Key Finding

The brain is not a passive stimulus-response system. It is an active prediction machine. At every level of the cortical hierarchy, higher regions generate top-down predictions about what lower regions should be experiencing. Lower regions compute only the **prediction error** — the difference between the prediction and the actual sensory input — and propagate that error upward. The higher regions then update their models to reduce future prediction error. This is the **free energy principle** (Friston, 2010): the brain minimizes surprise (free energy) by either (a) updating its internal model (perception/learning) or (b) acting on the world to make sensations match predictions (active inference).

Key properties:
- **Hierarchical prediction errors**: Each cortical layer predicts the layer below; errors flow upward, predictions flow downward.
- **Precision weighting**: The brain dynamically adjusts how much trust it places in prediction errors from different sources, effectively controlling the "gain" on different sensory channels.
- **Active inference**: When prediction error is high and cannot be resolved by updating the model, the brain initiates action to change the world (e.g., moving to get a better look, reaching to grasp).
- **Efficiency**: By transmitting only prediction errors (residuals) rather than full sensory data, the brain drastically reduces bandwidth — analogous to residual coding in video compression.

### Agent Architecture Mapping

| Brain Function | Agent Architecture Pattern |
|---|---|
| Hierarchical prediction errors | **Multi-level validation loop**: The agent generates predictions at each reasoning step (expected output of a subtask, expected format of an API response, expected result of a code execution). Actual results are compared to predictions; mismatches generate "prediction error" signals that escalate to higher-level reasoning. |
| Precision weighting | **Dynamic confidence thresholds**: The agent assigns precision weights to different information sources (tool outputs, retrieved documents, user claims). Low-precision sources trigger more verification. High-precision sources (e.g., freshly executed code) are trusted more. |
| Active inference | **Goal-driven tool invocation**: When the agent's internal model predicts a certain state of the world but cannot confirm it, the agent takes actions (tool calls, searches, code execution) to reduce prediction error before proceeding. |
| Residual-only transmission | **Delta-based context management**: Instead of re-injecting full context at every step, pass only what changed (prediction errors) upstream. Reduces token cost and mirrors neural efficiency. |

**Concrete implementation:** Before each major agent action, generate an explicit prediction: "I expect this tool call to return X." After the call, compute a prediction error. If the error exceeds a threshold, escalate to slower, more deliberate reasoning (see System 2, below). Log prediction errors for offline model improvement.

---

## 2. System 1 vs. System 2 Thinking (Kahneman)

### Key Finding

Kahneman's dual-process theory identifies two modes of cognition:

- **System 1**: Fast, automatic, intuitive, low-effort, parallel. Handles pattern recognition, habitual responses, and heuristics. It is always on and operates below conscious awareness. It is prone to biases and errors but extremely efficient.
- **System 2**: Slow, deliberate, analytical, high-effort, serial. Engaged for complex reasoning, novel situations, and override of System 1 impulses. It is metabolically expensive and has limited capacity. System 2 is lazy — it tends to accept System 1's answers unless the stakes are high enough to warrant effort.

Key insight: System 1 generates impressions and intuitions rapidly. System 2 is invoked to validate, but often rubber-stamps System 1 unless motivated to engage. This is the root of many cognitive biases.

### Agent Architecture Mapping

| Brain Function | Agent Architecture Pattern |
|---|---|
| System 1 (fast, automatic) | **Fast path**: Small/cheap model for routine tasks — classification, format detection, simple tool dispatch, template-based responses, cached skill lookups. Runs at low cost, low latency. |
| System 2 (slow, deliberate) | **Slow path**: Large/expensive model for complex reasoning, multi-step planning, ambiguity resolution, novel problems. Invoked only when System 1 confidence is low or prediction error is high. |
| System 2 override of System 1 | **Escalation gate**: A confidence/uncertainty score from the fast path determines whether to escalate to the slow path. If System 1 output passes validation checks, accept it. If not, escalate. |
| System 2's laziness (rubber-stamping) | **Forced deliberation for high-stakes**: Critical actions (code execution, data deletion, irreversible operations) bypass System 1 entirely and require System 2 deliberation regardless of confidence. |

**Concrete implementation:** Two-tier model routing. The fast path (e.g., a 7B model) handles 80% of interactions. A confidence score and a set of trigger conditions (task complexity, tool risk, prediction error magnitude) determine escalation to the slow path (e.g., a 200B model). This mirrors the brain's cost-minimizing strategy of defaulting to cheap processing and reserving expensive cognition for when it matters.

---

## 3. Working Memory vs. Long-Term Memory vs. Episodic Memory

### Key Finding

The brain has three distinct memory systems with different capacities, time scales, and functions:

- **Working memory (WM)**: Active, limited-capacity store for information currently being processed. Miller's "7±2" items (modern estimates: ~4 chunks). Duration: seconds to minutes. Involves the prefrontal cortex. WM is where conscious manipulation happens — reasoning, comparison, planning. It is the "scratchpad" of cognition.
- **Long-term memory (LTM)**: Vast-capacity, durable store. Consolidated from WM through repetition, emotional tagging, and sleep/replay. Includes semantic (facts), procedural (skills), and episodic (events) memory. Consolidation is slow — it takes hours to days and involves hippocampal replay during sleep.
- **Episodic memory**: A subtype of LTM for specific events with temporal and spatial context (what, when, where). Allows re-experiencing past events. Mediated by the hippocampus. Episodic memories are reconstructed, not replayed — they are reassembled from fragments, which is why they are fallible.

Key dynamics:
- **Capacity bottleneck**: WM limits how much information can be simultaneously manipulated. LTM is effectively unbounded.
- **Consolidation**: Transfer from WM to LTM requires time, repetition, and often sleep (hippocampal replay).
- **Retrieval**: Recall from LTM is reconstructive and context-dependent. Cues trigger partial retrieval; the brain fills in gaps (sometimes incorrectly — source of false memories).
- **Chunking**: WM capacity expands through chunking — grouping items into meaningful units. Expertise increases chunk capacity.

### Agent Architecture Mapping

| Brain Function | Agent Architecture Pattern |
|---|---|
| Working memory (limited, active) | **Context window = working memory**: The LLM context window is the agent's WM. Keep it small, structured, and focused on the current task. Overloading it degrades performance (analogous to WM overload in humans). |
| Long-term memory (vast, consolidated) | **Vector DB / knowledge base = LTM**: Persistent storage for facts, skills, and retrieved knowledge. Accessed via retrieval, not kept in context permanently. |
| Episodic memory (events with context) | **Session log / conversation history = episodic memory**: Record of past interactions with timestamps, context, and outcomes. Used for learning from experience and avoiding repeated mistakes. |
| Consolidation (slow transfer WM→LTM) | **Offline consolidation pass**: Periodic background process that extracts durable knowledge from recent sessions and writes it to the vector DB or skill store. Not done in real-time. |
| Retrieval (reconstructive, cue-dependent) | **RAG with re-ranking**: Retrieval is cue-based and may return approximate (sometimes wrong) results. Include a verification step to check retrieved information against current context. |
| Chunking (expanding WM capacity) | **Structured summarization / compaction**: Compress context into higher-level chunks (summaries, key facts, action items) to fit more information into the context window. Expertise = better chunking strategies. |
| WM capacity limit (~4 chunks) | **Context budget management**: Actively manage context window allocation. Track what's in context, what's been evicted, and what needs to be re-injected. Use compaction when approaching limits. |

---

## 4. Prefrontal Cortex (Planner/Controller) vs. Basal Ganglia (Habit/Automation)

### Key Finding

- **Prefrontal cortex (PFC)**: The brain's executive controller. Responsible for goal-directed planning, working memory, inhibitory control, decision-making, and flexible behavior. It is metabolically expensive, slow, and easily fatigued. The PFC is engaged for novel situations, complex reasoning, and overriding automatic responses. It provides top-down control by biasing activity in other brain regions toward goal-relevant processing.
- **Basal ganglia (BG)**: The habit engine. Once a behavior is repeated enough, control transfers from the PFC to the BG. Habits are automatic, fast, low-effort, and require little conscious oversight. The BG implements a "gating" mechanism — it selects which actions to release based on learned associations between contexts and outcomes. The transition from goal-directed (PFC) to habitual (BG) is gradual and driven by repetition and reward.

Key insight: This is a **cost-optimization architecture**. The brain starts with expensive, flexible, deliberate processing (PFC) and, through repetition, transfers routine behaviors to a cheap, fast, automatic system (BG). This frees the PFC for novel challenges.

### Agent Architecture Mapping

| Brain Function | Agent Architecture Pattern |
|---|---|
| Prefrontal cortex (deliberate, flexible) | **Planning layer**: The agent's deliberate reasoning engine — multi-step planning, goal decomposition, novel problem-solving. Uses the large model. High cost per invocation. |
| Basal ganglia (automatic, habitual) | **Skill cache / automated workflows**: Pre-compiled, parameterized workflows for repeated task patterns. Once a task type is encountered enough times, it is "compiled" into a skill with fixed steps and tool sequences. Invoked without full deliberation. |
| PFC→BG transfer (habit formation) | **Skill compilation**: Monitor for repeated patterns in agent behavior. When the same sequence of steps succeeds repeatedly, automatically extract it as a reusable skill/script. Reduces future cost. |
| BG gating (action selection) | **Action router**: A lightweight classifier that routes incoming tasks to either the planning layer (novel/complex) or the skill cache (routine/known pattern). This is the agent's "habit gate." |
| PFC inhibitory control | **Pre-action validation gate**: The planning layer can veto or modify actions proposed by the skill cache when it detects that the cached skill doesn't fit the current context. |

**Concrete implementation:** Track task types and their success rates. After N successful executions of a task pattern with low variance, auto-generate a skill. Route new tasks through a fast classifier: known pattern → skill cache; novel/ambiguous → planning layer. This is the core cost-optimization loop.

---

## 5. Dopamine Reward Prediction Error

### Key Finding

Dopamine neurons encode a **reward prediction error (RPE)** — the difference between expected and actual reward:

- **Positive RPE** (reward > expected): Dopamine fires strongly. This signals "better than expected" and drives learning to repeat the behavior.
- **Zero RPE** (reward = expected): Baseline firing. No learning signal. The behavior is maintained as-is.
- **Negative RPE** (reward < expected): Dopamine dips below baseline. This signals "worse than expected" and drives learning to avoid/change the behavior.

Key properties (Schultz, 1997):
- The dopamine response **transfers** during learning from the reward itself to the cues that predict the reward. Once a stimulus reliably predicts reward, dopamine fires at the cue, not the reward.
- Dopamine is a **teaching signal**, not a pleasure signal. It drives plasticity — updating expectations to reduce future prediction errors.
- The RPE is formally equivalent to the TD-error (temporal difference error) in reinforcement learning.

### Agent Architecture Mapping

| Brain Function | Agent Architecture Pattern |
|---|---|
| Reward prediction error (RPE) | **Outcome evaluation signal**: After each agent action, compute an RPE: `RPE = actual_outcome - expected_outcome`. Store this as a learning signal. |
| Positive RPE → reinforce | **Success reinforcement**: When an action yields better-than-expected results, increase the weight/confidence of that action pattern. Store in skill cache with higher priority. |
| Negative RPE → adjust | **Failure-driven learning**: When an action yields worse-than-expected results, decrease confidence, trigger debugging, and update the internal model. Log as a "lesson learned." |
| Dopamine transfer to cues | **Contextual trigger learning**: Over time, the agent learns which context cues predict successful outcomes. The routing classifier (System 1 / BG analog) uses these learned cues to pre-select actions, not waiting for outcome evaluation. |
| TD-error equivalence | **TD-learning for action selection**: Maintain a Q-value or expected-value estimate for (context, action) pairs. Update using TD-style updates: `Q(s,a) ← Q(s,a) + α * RPE`. This provides a principled mechanism for action selection that improves with experience. |
| RPE as teaching signal | **Offline model improvement**: Accumulate RPE signals across sessions. Use them to fine-tune the agent's routing classifier, skill selection, and confidence calibration. Analogous to sleep consolidation. |

**Concrete implementation:** After each tool call or reasoning step, record: (1) what was expected, (2) what happened, (3) the RPE. Use accumulated RPE data to retrain the fast-path router and to update skill success rates. This creates a self-improving system without requiring explicit human feedback.

---

## 6. Attention Mechanisms — Top-Down vs. Bottom-Up

### Key Finding

Attention is the brain's mechanism for selecting which information to process in depth, given limited capacity:

- **Top-down (endogenous) attention**: Goal-driven. The prefrontal cortex and parietal lobes bias processing toward goal-relevant stimuli. This is voluntary, sustained, and energy-consuming. Example: searching for a specific word in a document.
- **Bottom-up (exogenous) attention**: Stimulus-driven. Salient stimuli (loud noises, bright colors, unexpected patterns) automatically capture attention. This is reflexive, fast, and involuntary. Example: a sudden movement in peripheral vision.
- **Interaction**: Top-down attention sets a "priority map" that biases what bottom-up signals can capture attention. But sufficiently salient bottom-up signals can override top-down focus (the "attentional capture" effect).
- **Neural mechanism**: Attention works by gain modulation — enhancing the neural response to attended stimuli and suppressing unattended ones. It does not create new information; it selectively amplifies existing processing.

### Agent Architecture Mapping

| Brain Function | Agent Architecture Pattern |
|---|---|
| Top-down attention (goal-driven) | **Task-relevance filtering**: The agent maintains a "task priority map" — the current goal and relevant sub-goals. Retrieved information, tool outputs, and context elements are filtered/ranked by relevance to this priority map. |
| Bottom-up attention (stimulus-driven) | **Anomaly/salience detection**: A lightweight monitor scans all inputs (tool outputs, user messages, system signals) for salient patterns — errors, unexpected results, security-relevant content, novel information. Salient items can interrupt normal processing. |
| Attentional capture (bottom-up override) | **Interrupt mechanism**: When a high-salience signal is detected (e.g., a tool returns an error, a security boundary is approached), the agent interrupts its current task to address it. This mirrors bottom-up attention overriding top-down focus. |
| Gain modulation (amplification/suppression) | **Context window management**: The agent amplifies task-relevant context (keep in WM, high detail) and suppresses irrelevant context (compress, evict, or move to LTM). This is attention as resource allocation. |
| Priority map | **Dynamic attention budget**: Allocate a fixed "attention budget" per reasoning step. The agent explicitly decides what to attend to (keep in context, reason about deeply) vs. what to ignore (compress or evict). |

---

## 7. Global Workspace Theory (Baars, Dehaene)

### Key Finding

The **Global Workspace Theory (GWT)** proposes that consciousness is a mechanism for integrating information across specialized, otherwise-isolated brain modules:

- The brain has many specialized processors (vision, language, motor planning, memory retrieval, etc.) that operate in parallel and unconsciously.
- When information in any processor becomes sufficiently strong (crosses an "ignition threshold"), it is broadcast to a **global workspace** — a shared arena where all processors can access it.
- This global broadcast is what we experience as **conscious access**. It allows different modules to share information, combine their outputs, and coordinate responses.
- **Dehaene's neuronal global workspace model** identifies long-range corticothalamic networks as the neural substrate. "Ignition" is an all-or-nothing event: information either crosses the threshold and becomes globally available, or remains local and unconscious.
- Key properties: (a) **Serial processing** — the workspace handles one item at a time (the "bottleneck of consciousness"); (b) **Limited capacity** — only a few items are conscious at once; (c) **Global access** — once in the workspace, information is available to all modules.

### Agent Architecture Mapping

| Brain Function | Agent Architecture Pattern |
|---|---|
| Specialized parallel processors | **Parallel tool execution / sub-agents**: Different specialized modules (code execution, web search, memory retrieval, planning, formatting) run in parallel and independently. Each produces local results. |
| Global workspace (shared arena) | **Shared context / blackboard architecture**: A central "workspace" structure in the agent's context where results from all modules are integrated. This is the agent's "consciousness" — the place where information becomes globally available. |
| Ignition threshold | **Significance gate**: Not all module outputs need to enter the workspace. A threshold determines which results are significant enough to broadcast. Low-significance results (e.g., "API call succeeded with expected output") are handled locally; high-significance results (e.g., "unexpected error", "critical finding") enter the global workspace. |
| Serial bottleneck | **Sequential reasoning over integrated context**: After parallel modules produce their outputs, a serial reasoning pass (the main LLM call) processes the integrated workspace to produce a single coherent response/decision. This mirrors the serial bottleneck of consciousness. |
| Global access | **Shared state / message passing**: All sub-agents and tools can read from and write to the shared workspace. This allows, e.g., the planning module to access results from the search module without explicit handoff. |

**Concrete implementation:** A "blackboard" pattern. The agent maintains a structured workspace object (e.g., a JSON state). Parallel tools/sub-agents write their results. A central reasoning pass reads the full workspace, integrates, and decides next steps. Low-significance results are summarized; high-significance results are kept in full detail. This is the agent's "global broadcast."

---

## 8. Hierarchical Processing — Reflexive Layers Under Deliberate Reasoning

### Key Finding

The brain processes information in a layered hierarchy with different speeds and depths:

- **Low-level (fast, reflexive)**: Spinal reflexes, brainstem responses, amygdala threat detection. These operate in milliseconds, are hardwired/learned through repetition, and bypass conscious deliberation entirely. They handle the "first pass" — rapid, coarse responses.
- **Mid-level (moderate speed, pattern recognition)**: Sensory cortices, basal ganglia habit loops. Operate in tens to hundreds of milliseconds. Handle pattern recognition, categorization, and habitual responses.
- **High-level (slow, deliberate)**: Prefrontal cortex, anterior cingulate cortex. Operate in seconds to minutes. Handle planning, abstract reasoning, and error correction.

Key dynamics:
- **Bottom-up escalation**: Low-level responses can trigger higher-level engagement when prediction error is high (e.g., a reflexive flinch is followed by conscious assessment of the threat).
- **Top-down modulation**: Higher levels can suppress or modulate lower-level responses (e.g., suppressing a startle reflex when you expect a loud noise).
- **Temporal hierarchy**: Processing times increase systematically from lower to higher levels. The brain runs fast, cheap responses first and only escalates to slow, expensive processing when needed.
- **Predictive coding hierarchy**: Each level predicts the level below; errors propagate upward. This creates a natural escalation mechanism.

### Agent Architecture Mapping

| Brain Function | Agent Architecture Pattern |
|---|---|
| Low-level reflexes (fast, hardwired) | **Rule-based guardrails**: Pre-compiled rules that execute without LLM reasoning. E.g., "if user asks for destructive action, require confirmation" or "if API returns 5xx, retry with backoff." Millisecond execution, no token cost. |
| Mid-level pattern recognition | **Fast model (System 1)**: Small model for classification, routing, template matching, cached skill execution. Low latency, low cost. Handles the majority of routine interactions. |
| High-level deliberate reasoning | **Slow model (System 2)**: Large model for complex reasoning, planning, novel problems. High latency, high cost. Engaged only when lower levels can't handle the task. |
| Bottom-up escalation | **Prediction-error-driven escalation**: Low-level processes generate prediction errors (unexpected results, rule violations, confidence below threshold). These errors propagate upward and trigger higher-level engagement. |
| Top-down modulation | **Contextual override**: The slow path can set directives that modify fast-path behavior — e.g., "for the next N calls, be extra conservative with X" or "suppress retries for this operation." |
| Temporal hierarchy (speed-cost gradient) | **Latency-tiered execution**: Run the cheapest/fastest tier first. Only if it fails or is uncertain, escalate to the next tier. This naturally optimizes cost — most tasks never need the expensive tier. |

---

## 9. Metacognition and Self-Monitoring

### Key Finding

Metacognition is the brain's ability to monitor and control its own cognitive processes:

- **Error monitoring**: The **anterior cingulate cortex (ACC)** detects conflicts and errors in processing. When the brain detects a mismatch between intended and actual behavior, the ACC generates an error-related negativity (ERN) — a rapid signal that occurs within ~100ms of the error, often before conscious awareness. This triggers compensatory adjustments.
- **Confidence calibration**: The brain maintains a sense of confidence about its own outputs. The **prefrontal cortex** and **somatosensory cortex** are involved in metacognitive judgment. Well-calibrated confidence is a hallmark of expertise; overconfidence is a hallmark of incompetence (Dunning-Kruger effect).
- **Self-monitoring vs. external feedback**: The brain can detect its own errors without external feedback (internal monitoring), but external feedback is more reliable and is used to calibrate internal monitoring over time.
- **Metacognitive control**: After detecting an error or low confidence, the brain adjusts its strategy — slowing down, allocating more resources, or switching approaches. This is a feedback loop: monitoring → control → re-monitoring.

Key structures:
- **ACC**: Conflict detection, error monitoring, signaling the need for cognitive control.
- **Prefrontal cortex**: Metacognitive judgment, strategy selection, top-down control.
- **Insular cortex**: Self-awareness, interoceptive monitoring, uncertainty detection.

### Agent Architecture Mapping

| Brain Function | Agent Architecture Pattern |
|---|---|
| ACC error monitoring | **Output validation layer**: After each agent output, run a lightweight validation pass that checks for: factual consistency with sources, format compliance, logical coherence, and policy violations. This is the agent's "ERN." |
| Confidence calibration | **Confidence scoring**: Every agent output includes a confidence score. The score is calibrated against historical accuracy (how often did similar-confidence outputs turn out correct?). Overconfident agents are penalized. |
| Internal error detection (without external feedback) | **Self-consistency checking**: The agent generates multiple independent outputs for the same task and checks for agreement. Disagreement signals low confidence. This is the analog of internal monitoring. |
| External feedback calibration | **Outcome tracking**: Maintain a database of (output, confidence, actual_outcome) tuples. Use this to calibrate confidence scores over time — analogous to how external feedback calibrates the brain's internal monitoring. |
| Metacognitive control (strategy adjustment) | **Adaptive resource allocation**: When the agent detects low confidence or an error, it automatically adjusts: switches to the slow path, allocates more context budget, runs more verification steps, or requests human input. This is the monitoring → control feedback loop. |
| Dunning-Kruger guard | **Forced calibration**: Agents that consistently show high confidence but low accuracy are flagged. Their confidence scores are systematically discounted until calibration improves. |

**Concrete implementation:** A post-generation validation pipeline: (1) run a consistency check (generate N samples, measure agreement), (2) run a factual check (verify claims against retrieved sources), (3) run a format/policy check. Combine these into a composite confidence score. If below threshold, trigger re-generation with escalated resources. Log all (output, confidence, outcome) for continuous calibration.

---

## Summary: Integrated Architecture

The nine brain functions map to a layered agent architecture with the following key components:

```
┌─────────────────────────────────────────────────────────────────────┐
│                    METACOGNITION / SELF-MONITORING                   │
│   (ACC analog: validation, confidence, error detection, control)    │
├─────────────────────────────────────────────────────────────────────┤
│                    GLOBAL WORKSPACE / BLACKBOARD                     │
│  (Integration arena: parallel module results → serial reasoning)     │
├──────────────────┬──────────────────┬───────────────────────────────┤
│   SLOW PATH       │   FAST PATH      │   REFLEXIVE LAYER             │
│   (System 2 / PFC)│   (System 1 / BG)│   (Brainstem / reflex analog) │
│   Large model     │   Small model    │   Rule-based guardrails       │
│   Planning        │   Pattern match  │   Pre-compiled checks          │
│   Novel problems  │   Cached skills  │   Safety gates                │
│   High cost       │   Low cost       │   Near-zero cost              │
├──────────────────┴──────────────────┴───────────────────────────────┤
│              PREDICTIVE PROCESSING / RPE LEARNING                   │
│  (Prediction → error → update. RPE drives skill & routing updates.) │
├─────────────────────────────────────────────────────────────────────┤
│                    MEMORY HIERARCHY                                  │
│  WM = context window │ LTM = vector DB │ Episodic = session log      │
│  Consolidation = offline extraction pass                            │
├─────────────────────────────────────────────────────────────────────┤
│                    ATTENTION / RESOURCE ALLOCATION                   │
│  Top-down (goal priority map) + Bottom-up (anomaly detection)       │
│  Gain modulation = context budget management                        │
└─────────────────────────────────────────────────────────────────────┘
```

### Cross-Cutting Design Principles

1. **Default to cheap, escalate to expensive.** The brain's core optimization. Most processing should be fast/cheap; expensive processing is reserved for prediction errors and high-stakes decisions.
2. **Prediction error drives escalation and learning.** Every step generates a prediction. Mismatches trigger deeper processing and update internal models.
3. **Parallel modules, serial integration.** Specialized tools run in parallel; a central reasoning pass integrates results. This is the global workspace pattern.
4. **Habit formation reduces cost.** Repeated successful patterns are compiled into cached skills. The routing classifier shifts traffic from the planning layer to the skill cache over time.
5. **Continuous metacognitive calibration.** Every output is validated and scored. Confidence is calibrated against outcomes. The system improves its self-assessment over time.
6. **Hierarchical latency tiers.** Reflexive rules (ms) → fast model (s) → slow model (10s of s). Escalation is driven by prediction error and confidence, not by a fixed schedule.
7. **Attention as budgeting.** Context window is the scarcest resource. The agent explicitly manages what enters context, what gets compressed, and what gets evicted, guided by task relevance (top-down) and salience (bottom-up).
8. **Memory consolidation is offline.** Learning from experience (RPE signals, skill compilation, confidence calibration) happens in background passes, not during real-time task execution — mirroring sleep consolidation.

---

## References

- Friston, K. (2010). The free-energy principle: a unified brain theory? *Nature Reviews Neuroscience*, 11(2), 127–138.
- Clark, A. (2013). Whatever next? Predictive brains, situated agents, and the future of cognitive science. *Behavioral and Brain Sciences*, 36(3), 181–204.
- Kahneman, D. (2011). *Thinking, Fast and Slow*. Farrar, Straus and Giroux.
- Miller, G. A. (1956). The magical number seven, plus or minus two. *Psychological Review*, 63(2), 81–97.
- Baddeley, A. (2000). The episodic buffer: a new component of working memory? *Trends in Cognitive Sciences*, 4(11), 417–423.
- Schultz, W. (1997). A neural substrate of prediction and reward. *Science*, 275(5306), 1593–1599.
- Baars, B. J. (1988). *A Cognitive Theory of Consciousness*. Cambridge University Press.
- Dehaene, S., & Naccache, L. (2001). Towards a cognitive neuroscience of consciousness. In *Cognitive Neuroscience of Consciousness* (pp. 1–37).
- Botvinick, M. M., Braver, T. S., Carter, C. S., Cohen, J. D., & MacDonald, A. W. (2004). Conflict monitoring and anterior cingulate cortex. *Trends in Cognitive Sciences*, 8(12), 539–546.
- Itti, L., & Koch, C. (2001). Computational modelling of visual attention. *Nature Reviews Neuroscience*, 2(3), 194–203.
- Yin, H. H., & Knowlton, B. J. (2006). The role of the basal ganglia in habit formation. *Nature Reviews Neuroscience*, 7(6), 464–476.