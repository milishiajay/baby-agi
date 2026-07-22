# Cognitive Harness — Implementation Guide

Condensed actionable reference for implementing the 5-layer tiered-determinism architecture. Full design rationale in SKILL.md; deep research in the other reference files.

## Phase 1: Deterministic Scripts (Highest ROI)

Identify tasks where you're currently using LLM reasoning but a script would work:

```
PATTERN: "LLM reads X and reasons about Y" → "Script reads X and deterministically computes Y"
```

Examples:
- Job eligibility: compare posting requirements against hardcoded profile → boolean per field
- Keyword matching: check if resume contains keywords from posting → count + list
- Format validation: regex/schema check on structured output → pass/fail
- Counting/enumeration: `wc -l`, `find ... | wc -l`, `grep -c` instead of "check if comprehensive"

Each script: input → deterministic transform → structured output (`{status, summary, next_actions, artifacts}`).

## Phase 2: Output Validation Layer

For every LLM call that returns structured data:

```python
def validated_llm_call(prompt, schema, max_retries=3):
    for attempt in range(max_retries):
        output = llm(prompt)
        result = validate_schema(output, schema)
        if result.valid:
            confidence = score_confidence(output)  # 0.0-1.0
            return output, confidence
        prompt += f"\n\nPrevious output failed validation: {result.error}. Fix and retry."
    return fallback_default(), 0.0
```

Confidence score = weighted average of: schema pass (0.25), factual check (0.30), consistency (0.20), completeness (0.15), safety (0.10).

## Phase 3: Two-Tier Model Routing

```
planner_model = "top-tier"     # e.g., Claude Sonnet, GPT-4o
executor_model = "cheap"       # e.g., Haiku, mini, 7B local

if task is novel/complex/failed-at-tier-2:
    plan = planner_model.decompose(task)  # structured JSON plan
    for step in plan.steps:
        result, conf = validated_llm_call(step, step.schema)
        if conf < 0.7: escalate
else:
    result, conf = validated_llm_call(task, schema)  # executor handles directly
```

80% of routing = hard rules (instant, no LLM). 20% = LLM classifier constrained to N categories.

## Phase 4: Tracing

JSONL on every action:
```json
{"ts":"...","trace_id":"...","span_id":"...","parent":"...","layer":2,"model":"...","tokens_in":N,"tokens_out":N,"cost":X,"latency_ms":N,"tool":"...","validation":"pass","confidence":0.85}
```

Enables: replay, cost analysis, error forensics, idempotency testing.

## Phase 5: Metacognition

Post-output 5-axis validation (accuracy, completeness, format, safety, consistency). If any axis fails → retry or escalate. Log RPE (actual - expected outcome) for offline calibration.

## Phase 6: Skill Compilation

Monitor for repeated task patterns. After N successful executions with low variance → extract as deterministic script (Layer 0). Route future instances to script cache. This is the compounding cost reduction loop.

## The Idempotency Test

Run the agent twice with no changes. If outputs are identical (or within acceptable variance), the architecture is working. If they diverge, a layer is leaking non-determinism. Run weekly.

## Cost Reality

| Approach | Variance | Cost | Use For |
|---|---|---|---|
| Single agent, open prompt | 30-50% | Low | Never in production |
| Constrained small model + validation | 10-20% | Low | 80% of tasks |
| Two-tier (planner + executor) | 5-10% | Medium | Complex tasks |
| Full deterministic + multi-agent | <2% | 8x | High-stakes tasks |