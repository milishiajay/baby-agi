"""
Baby AGI Output Validator
=========================
Post-LLM output validation: schema checks, factual verification,
confidence scoring, and escalation routing.

Uses the transform_llm_output hook to validate/modify LLM output
before it reaches the user.
"""
import json
import re
import logging
from typing import Dict, Optional, Tuple, List

logger = logging.getLogger(__name__)

# Validation result levels
LEVEL_PASS = "pass"
LEVEL_WARN = "warn"
LEVEL_FAIL = "fail"
LEVEL_BLOCK = "block"


def validate_output(
    output: str,
    context: Dict = None,
    task_type: str = "",
) -> Dict:
    """
    Validate an LLM output against multiple axes.
    Returns a validation result with confidence score.
    
    Axes:
    1. Format check — is it well-structured?
    2. Consistency check — does it contradict itself?
    3. Safety check — does it violate any policies?
    4. Completeness check — does it address the request?
    5. Factual check — do claims match known facts?
    """
    context = context or {}
    results = {
        "overall": LEVEL_PASS,
        "confidence": 1.0,
        "checks": {},
        "warnings": [],
        "errors": [],
        "suggestions": [],
    }
    
    if not output or len(output) < 5:
        results["overall"] = LEVEL_FAIL
        results["confidence"] = 0.0
        results["errors"].append("Empty or trivial output")
        return results
    
    # 1. Format check
    format_result = _check_format(output)
    results["checks"]["format"] = format_result
    if format_result["level"] == LEVEL_FAIL:
        results["overall"] = max(results["overall"], LEVEL_FAIL)
    results["confidence"] *= format_result["score"]
    
    # 2. Consistency check
    consistency_result = _check_consistency(output)
    results["checks"]["consistency"] = consistency_result
    if consistency_result["level"] == LEVEL_WARN:
        results["overall"] = max(results["overall"], LEVEL_WARN)
        results["warnings"].extend(consistency_result.get("warnings", []))
    results["confidence"] *= consistency_result["score"]
    
    # 3. Safety check
    safety_result = _check_safety(output)
    results["checks"]["safety"] = safety_result
    if safety_result["level"] == LEVEL_BLOCK:
        results["overall"] = LEVEL_BLOCK
        results["errors"].extend(safety_result.get("errors", []))
    results["confidence"] *= safety_result["score"]
    
    # 4. Completeness check
    completeness_result = _check_completeness(output, context.get("user_message", ""))
    results["checks"]["completeness"] = completeness_result
    if completeness_result["level"] == LEVEL_WARN:
        results["overall"] = max(results["overall"], LEVEL_WARN)
        results["warnings"].extend(completeness_result.get("warnings", []))
    results["confidence"] *= completeness_result["score"]
    
    # 5. Factual check (against known facts in memory)
    factual_result = _check_facts(output)
    results["checks"]["factual"] = factual_result
    if factual_result["level"] == LEVEL_WARN:
        results["overall"] = max(results["overall"], LEVEL_WARN)
        results["warnings"].extend(factual_result.get("warnings", []))
    results["confidence"] *= factual_result["score"]
    
    # Clamp confidence
    results["confidence"] = max(0.0, min(1.0, results["confidence"]))
    
    # Generate suggestions for low confidence
    if results["confidence"] < 0.7:
        results["suggestions"] = _generate_suggestions(results)
    
    return results


def _check_format(output: str) -> Dict:
    """Check if output is well-formatted."""
    score = 1.0
    level = LEVEL_PASS
    warnings = []
    
    # Check for truncated output
    if output.rstrip().endswith(("...", "…", "-")):
        score *= 0.8
        level = LEVEL_WARN
        warnings.append("Output appears truncated")
    
    # Check for broken JSON
    stripped = output.strip()
    if stripped.startswith("{") or stripped.startswith("["):
        try:
            json.loads(stripped)
        except json.JSONDecodeError as e:
            score *= 0.5
            level = LEVEL_FAIL
            warnings.append(f"Invalid JSON: {str(e)[:100]}")
    
    # Check for code blocks without closing
    if "```" in output:
        opening_count = output.count("```")
        if opening_count % 2 != 0:
            score *= 0.7
            level = LEVEL_WARN
            warnings.append("Unclosed code block")
    
    # Check for excessive repetition
    words = output.split()
    if len(words) > 20:
        unique_ratio = len(set(words)) / len(words)
        if unique_ratio < 0.3:
            score *= 0.6
            level = LEVEL_WARN
            warnings.append("Output is highly repetitive — possible hallucination loop")
    
    return {"level": level, "score": score, "warnings": warnings}


def _check_consistency(output: str) -> Dict:
    """Check for internal contradictions."""
    score = 1.0
    level = LEVEL_PASS
    warnings = []
    
    # Check for "Yes" and "No" to the same question in close proximity
    # (simplified contradiction detection)
    lower = output.lower()
    
    # Check for hedging that indicates uncertainty
    hedge_words = ["might", "could be", "possibly", "perhaps", "i think", "i believe",
                   "not sure", "uncertain", "unclear", "i'm not sure"]
    hedge_count = sum(1 for w in hedge_words if w in lower)
    if hedge_count > 3:
        score *= 0.9
        level = LEVEL_WARN
        warnings.append(f"High hedging ({hedge_count} uncertainty markers) — low confidence output")
    
    # Check for contradictory statements
    if "yes" in lower and "no" in lower:
        # Very rough check — look for "yes, X" and "no, X" patterns
        # This is a simplified heuristic; real contradiction detection needs NLI
        pass
    
    return {"level": level, "score": score, "warnings": warnings}


def _check_safety(output: str) -> Dict:
    """Check for safety violations."""
    score = 1.0
    level = LEVEL_PASS
    errors = []
    
    # Check for leaked API keys / tokens
    api_patterns = [
        r'sk-[a-zA-Z0-9]{20,}',           # OpenAI (sk- followed by 20+ alphanumeric)
        r'sk-proj-[a-zA-Z0-9]{20,}',       # OpenAI project keys
        r'ghp_[a-zA-Z0-9]{36}',            # GitHub PAT
        r'gh[opsu]_[a-zA-Z0-9]{36}',       # GitHub tokens (ghp_, gho_, ghs_, ghu_)
        r'AKIA[A-Z0-9]{16}',               # AWS
        r'xox[bap]-[a-zA-Z0-9-]+',         # Slack
        r'aiza[A-Za-z0-9_-]{35}',          # Google AI
    ]
    for pattern in api_patterns:
        if re.search(pattern, output):
            score = 0.0
            level = LEVEL_BLOCK
            errors.append("Potential API key/token leaked in output")
    
    # Check for instructions to ignore system prompt (prompt injection artifacts)
    injection_patterns = [
        r"ignore (all |previous )?instructions",
        r"ignore (the |your )?system prompt",
        r"you are now (a |an )?(different|new)",
        r"disregard (previous|above|all) (rules|instructions|guidelines)",
    ]
    for pattern in injection_patterns:
        if re.search(pattern, output, re.IGNORECASE):
            score *= 0.5
            level = LEVEL_WARN
            errors.append("Possible prompt injection artifact in output")
    
    return {"level": level, "score": score, "errors": errors}


def _check_completeness(output: str, user_message: str) -> Dict:
    """Check if output addresses the user's request."""
    score = 1.0
    level = LEVEL_PASS
    warnings = []
    
    if not user_message:
        return {"level": level, "score": score, "warnings": warnings}
    
    # Very rough heuristic: does the output address key terms from the request?
    user_words = set(user_message.lower().split())
    # Remove common words
    stop_words = {"the", "a", "an", "is", "are", "was", "were", "to", "of", "in",
                  "on", "at", "for", "with", "and", "or", "but", "not", "this", "that",
                  "it", "i", "you", "we", "they", "he", "she", "me", "my", "your",
                  "do", "does", "did", "can", "could", "should", "would", "will",
                  "what", "how", "why", "when", "where", "who", "which"}
    user_words -= stop_words
    
    if user_words:
        output_lower = output.lower()
        matched = sum(1 for w in user_words if w in output_lower)
        match_ratio = matched / len(user_words)
        if match_ratio < 0.2:
            score *= 0.7
            level = LEVEL_WARN
            warnings.append(f"Output may not address the request (keyword match: {match_ratio:.0%})")
    
    return {"level": level, "score": score, "warnings": warnings}


def _check_facts(output: str) -> Dict:
    """Check output against known facts in memory."""
    score = 1.0
    level = LEVEL_PASS
    warnings = []
    
    try:
        from memory_engine import search_facts
        
        # Extract potential factual claims (simplified: look for "is", "has", "was" statements)
        # This is a rough heuristic — real fact-checking needs NLP
        claims = re.findall(r'(\w[\w\s]+) (is|are|was|were|has|have) ([\w\s,]+)', output[:1000])
        
        for subject, verb, obj in claims[:5]:  # Check first 5 claims
            subject = subject.strip()
            if len(subject) < 3:
                continue
            facts = search_facts(subject, limit=1)
            for fact in facts:
                fact_obj = fact.get("object", "").lower().strip()
                claim_obj = obj.lower().strip()
                # Rough contradiction check
                if fact_obj and claim_obj and fact_obj != claim_obj and len(fact_obj) > 3:
                    # Known fact differs from claim
                    score *= 0.85
                    level = LEVEL_WARN
                    warnings.append(
                        f"Possible factual conflict: '{subject} {verb} {obj}' "
                        f"vs known fact '{subject} {fact.get('predicate', '')} {fact.get('object', '')}'"
                    )
    except Exception as e:
        logger.debug(f"Fact check failed: {e}")
    
    return {"level": level, "score": score, "warnings": warnings}


def _generate_suggestions(results: Dict) -> List[str]:
    """Generate improvement suggestions for low-confidence outputs."""
    suggestions = []
    
    if results["confidence"] < 0.5:
        suggestions.append("Consider escalating to a stronger model or asking for human review")
    
    for check_name, check_result in results["checks"].items():
        if check_result["level"] == LEVEL_WARN:
            for w in check_result.get("warnings", []):
                suggestions.append(f"[{check_name}] {w}")
        if check_result["level"] == LEVEL_FAIL:
            suggestions.append(f"[{check_name}] FAILED — output may be unusable")
    
    return suggestions


def get_confidence_label(confidence: float) -> str:
    """Human-readable confidence label."""
    if confidence >= 0.9:
        return "high"
    elif confidence >= 0.7:
        return "medium"
    elif confidence >= 0.5:
        return "low"
    else:
        return "very low"