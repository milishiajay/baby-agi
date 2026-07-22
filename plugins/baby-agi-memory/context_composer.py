"""
Baby AGI Context Composer
=========================
Adaptive context composition — uses full context for large models,
compresses for small models. Detects model size from config and adjusts.

Large models (>=32B or >=16K context): full memory injection, all tools, full history
Medium models (16-32B or 8-16K context): top-N memories, scoped tools, windowed history  
Small models (<16B or <8K context): minimal injection (~2000 tokens), tight tool scope, 3-turn window
"""
import json
import os
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

# Model size thresholds (in parameters, in billions)
LARGE_MODEL_B = 32    # 32B+ = large
MEDIUM_MODEL_B = 16    # 16-32B = medium
# Below 16B = small

# Context window thresholds (in tokens)
LARGE_CONTEXT = 32000   # 32K+ = large context
MEDIUM_CONTEXT = 8000   # 8-32K = medium context
# Below 8K = small context


def detect_model_tier(model_name: str = "", context_length: int = 0) -> str:
    """
    Detect model tier from model name and context length.
    Returns: 'large', 'medium', or 'small'
    """
    # Try to parse parameter count from model name
    model_lower = (model_name or "").lower()
    
    # Common patterns: "7b", "13b", "32b", "70b", "qwen-2.5-32b", "deepseek-33b", etc.
    param_count = 0
    for suffix in ["70b", "72b", "65b", "67b", "33b", "32b", "34b", "27b", "30b", "35b", 
                   "14b", "13b", "12b", "8b", "7b", "6b", "5b", "4b", "3b", "1.5b", "1b",
                   "104b", "120b", "236b", "235b"]:
        if suffix in model_lower:
            param_count = int(suffix.replace("b", ""))
            break
    
    # Also check for MoE patterns (e.g., "104b (35b active)")
    if "active" in model_lower:
        for suffix in ["35b", "27b", "22b", "15b", "12b", "8b", "7b"]:
            if suffix in model_lower and "active" in model_lower:
                param_count = int(suffix.replace("b", ""))
                break
    
    # Determine tier by parameter count
    if param_count >= LARGE_MODEL_B:
        tier = "large"
    elif param_count >= MEDIUM_MODEL_B:
        tier = "medium"
    elif param_count > 0:
        tier = "small"
    else:
        # Can't detect from name — use context length as fallback
        if context_length >= LARGE_CONTEXT:
            tier = "large"
        elif context_length >= MEDIUM_CONTEXT:
            tier = "medium"
        else:
            tier = "small"
    
    # Context length can upgrade tier (large context compensates for smaller model)
    if context_length >= LARGE_CONTEXT and tier == "small":
        tier = "medium"
    
    return tier


def get_context_budget(tier: str) -> Dict:
    """
    Get context budget allocation for a model tier.
    Returns limits for each context component.
    """
    budgets = {
        "large": {
            "total_target": 50000,  # tokens — let Hermes handle context normally
            "hot_memory_items": 50,       # inject all hot memory
            "warm_memory_items": 20,      # top-N retrieved
            "reflection_items": 5,        # top-N reflections
            "skill_steps": "full",        # full skill content
            "tool_descriptions": "all",   # all scoped tools
            "conversation_turns": 20,      # full recent history
            "compress": False,            # don't compress — model can handle it
        },
        "medium": {
            "total_target": 12000,
            "hot_memory_items": 20,
            "warm_memory_items": 10,
            "reflection_items": 3,
            "skill_steps": "full",
            "tool_descriptions": "scoped",  # 9 tools max
            "conversation_turns": 10,
            "compress": False,
        },
        "small": {
            "total_target": 2000,
            "hot_memory_items": 10,
            "warm_memory_items": 5,
            "reflection_items": 2,
            "skill_steps": "steps_only",   # just the numbered steps, not full SKILL.md
            "tool_descriptions": "scoped",  # 5-7 tools max
            "conversation_turns": 3,         # last 3 turns only
            "compress": True,
        },
    }
    return budgets.get(tier, budgets["large"])


def compose_context(
    user_message: str,
    model_name: str = "",
    context_length: int = 0,
    session_id: str = "",
) -> Dict:
    """
    Compose context for the current turn.
    Returns a dict of context components to inject.
    Does NOT replace Hermes' system prompt — supplements it.
    """
    from memory_engine import (
        retrieve_reflections, search_all_sessions, 
        search_working_memory, search_facts, get_retrieval_weights
    )
    
    tier = detect_model_tier(model_name, context_length)
    budget = get_context_budget(tier)
    
    context = {
        "tier": tier,
        "budget": budget,
        "components": {},
    }
    
    # 1. Hot memory (working memory — always injected, sized by tier)
    try:
        hot = search_working_memory(user_message, limit=budget["hot_memory_items"])
        context["components"]["hot_memory"] = hot
    except Exception as e:
        logger.debug(f"Hot memory retrieval failed: {e}")
        context["components"]["hot_memory"] = []
    
    # 2. Warm memory (cross-session episodic search)
    try:
        warm = search_all_sessions(user_message, limit=budget["warm_memory_items"])
        context["components"]["warm_memory"] = warm
    except Exception as e:
        logger.debug(f"Warm memory retrieval failed: {e}")
        context["components"]["warm_memory"] = []
    
    # 3. Facts (consolidated knowledge)
    try:
        facts = search_facts(user_message, limit=budget["warm_memory_items"])
        context["components"]["facts"] = facts
    except Exception as e:
        logger.debug(f"Fact search failed: {e}")
        context["components"]["facts"] = []
    
    # 4. Reflections (failure lessons)
    try:
        reflections = retrieve_reflections(user_message, limit=budget["reflection_items"])
        context["components"]["reflections"] = reflections
    except Exception as e:
        logger.debug(f"Reflection retrieval failed: {e}")
        context["components"]["reflections"] = []
    
    # 5. Retrieval weights (for transparency/debugging)
    try:
        weights = get_retrieval_weights()
        context["components"]["retrieval_weights"] = weights
    except Exception:
        context["components"]["retrieval_weights"] = (0.4, 0.2, 0.2, 0.2)
    
    # 6. Format context as injectable text
    context["inject_text"] = _format_context_text(context["components"], tier, budget)
    
    return context


def _format_context_text(components: Dict, tier: str, budget: Dict) -> str:
    """Format context components into injectable text for the system prompt."""
    lines = []
    
    # Reflections (past lessons) — inject first so the model sees them before acting
    reflections = components.get("reflections", [])
    if reflections:
        lines.append("Past lessons from similar tasks:")
        for r in reflections[:budget["reflection_items"]]:
            lines.append(f"  ⚠ {r.get('what_went_wrong', 'Unknown issue')}")
            lines.append(f"  → {r.get('what_to_try_next', 'No guidance')}")
        lines.append("")
    
    # Hot memory (key facts)
    hot = components.get("hot_memory", [])
    if hot:
        lines.append("Relevant context from memory:")
        for m in hot[:budget["hot_memory_items"]]:
            content = m.get("content", "")[:200]
            lines.append(f"  • {content}")
        lines.append("")
    
    # Warm memory (cross-session)
    warm = components.get("warm_memory", [])
    if warm:
        lines.append("From previous sessions:")
        for m in warm[:budget["warm_memory_items"]]:
            content = m.get("content", "")[:200]
            session = m.get("session_id", "unknown")[:8]
            lines.append(f"  • [{session}] {content}")
        lines.append("")
    
    # Facts
    facts = components.get("facts", [])
    if facts:
        lines.append("Known facts:")
        for f in facts[:5]:
            subj = f.get("subject", "")
            pred = f.get("predicate", "")
            obj = f.get("object", "")[:100]
            conf = f.get("confidence", 0)
            lines.append(f"  • {subj} {pred} {obj} (conf: {conf:.0%})")
        lines.append("")
    
    if not lines:
        return ""
    
    return "\n".join(lines)


def get_context_for_pre_llm(
    user_message: str,
    model_name: str = "",
    context_length: int = 0,
    session_id: str = "",
) -> Optional[str]:
    """
    Main entry point for pre_llm_call hook.
    Returns context text to inject, or None if no enrichment needed.
    
    For large models: returns full enrichment (all memory + reflections + facts)
    For medium models: returns top-N enrichment
    For small models: returns minimal enrichment (~2000 tokens max)
    """
    if not user_message or len(user_message) < 10:
        return None
    
    try:
        context = compose_context(user_message, model_name, context_length, session_id)
        return context.get("inject_text") or None
    except Exception as e:
        logger.debug(f"Context composition failed: {e}")
        return None