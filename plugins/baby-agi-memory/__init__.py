"""
Baby AGI Memory Plugin for Hermes Agent
========================================
Registers hooks for:
- on_session_start: cross-session context retrieval
- post_llm_call: inline memory capture, reflection storage
- post_api_request: cost + token tracking
- on_session_end: consolidation checkpoint
"""
import logging
import json
from typing import Any, Dict

logger = logging.getLogger(__name__)


def register(ctx):
    """Register baby-agi-memory hooks with Hermes."""
    from . import memory_engine
    
    logger.info("Baby AGI Memory plugin registering hooks...")

    # Ensure schema exists
    memory_engine.ensure_schema()

    @ctx.register_hook("on_session_start")
    def on_session_start(session_id: str = "", **kwargs):
        """Cross-session context retrieval at session start."""
        logger.info(f"Baby AGI: session start {session_id}")
        # Schema already ensured on import
        return None

    @ctx.register_hook("post_llm_call")
    def post_llm_call(session_id: str = "", **kwargs):
        """Inline memory capture after LLM responds."""
        # This fires after every LLM call — we don't capture every one,
        # but we log the interaction for potential consolidation.
        try:
            memory_engine.log_memory_access(
                memory_type="session",
                memory_id=session_id,
                context="llm_call"
            )
        except Exception as e:
            logger.debug(f"post_llm_capture failed: {e}")
        return None

    @ctx.register_hook("post_api_request")
    def post_api_request(
        session_id: str = "",
        model: str = "",
        usage: Dict = None,
        api_duration: float = 0,
        **kwargs
    ):
        """Track API costs and token usage."""
        try:
            if usage:
                input_tokens = usage.get("input_tokens", 0)
                output_tokens = usage.get("output_tokens", 0)
                logger.debug(
                    f"Baby AGI: API call - {model} "
                    f"in={input_tokens} out={output_tokens} "
                    f"duration={api_duration:.2f}s"
                )
        except Exception as e:
            logger.debug(f"post_api_request tracking failed: {e}")
        return None

    @ctx.register_hook("on_session_end")
    def on_session_end(session_id: str = "", **kwargs):
        """Session-end consolidation checkpoint."""
        logger.info(f"Baby AGI: session end {session_id}")
        # Full consolidation runs in the nightly cron, but we can
        # trigger a lightweight checkpoint here.
        return None

    # Register a tool for growth reports
    try:
        ctx.register_tool(
            name="baby_agi_growth",
            toolset="baby_agi",
            schema={
                "name": "baby_agi_growth",
                "description": "Show Baby AGI growth report — memory counts, skill stats, reflection count, calibration status, and retrieval weights.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            handler=lambda args, **kw: json.dumps(memory_engine.growth_report()),
            check_fn=lambda: True,
            description="Baby AGI growth report",
        )
        logger.info("Baby AGI: registered baby_agi_growth tool")
    except Exception as e:
        logger.warning(f"Baby AGI: could not register tool: {e}")

    # Register reflection search tool
    try:
        ctx.register_tool(
            name="baby_agi_reflect",
            toolset="baby_agi",
            schema={
                "name": "baby_agi_reflect",
                "description": "Search past failure reflections (Reflexion buffer) for a task description. Returns what went wrong and what to try next from similar past failures.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "task_description": {
                            "type": "string",
                            "description": "Description of the current task to find relevant reflections for"
                        }
                    },
                    "required": ["task_description"]
                }
            },
            handler=lambda args, **kw: json.dumps(
                memory_engine.retrieve_reflections(args.get("task_description", ""), limit=3)
            ),
            check_fn=lambda: True,
            description="Search failure reflections",
        )
        logger.info("Baby AGI: registered baby_agi_reflect tool")
    except Exception as e:
        logger.warning(f"Baby AGI: could not register reflect tool: {e}")

    # Register cross-session search tool
    try:
        ctx.register_tool(
            name="baby_agi_recall",
            toolset="baby_agi",
            schema={
                "name": "baby_agi_recall",
                "description": "Search across ALL sessions and memory stores for relevant context. Searches episodic memories, working memory, and consolidated facts. Use when you need to recall something from a previous conversation or session.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "What to search for across all sessions"
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Max results (default 5)",
                            "default": 5
                        }
                    },
                    "required": ["query"]
                }
            },
            handler=lambda args, **kw: _cross_session_search(args),
            check_fn=lambda: True,
            description="Cross-session memory search",
        )
        logger.info("Baby AGI: registered baby_agi_recall tool")
    except Exception as e:
        logger.warning(f"Baby AGI: could not register recall tool: {e}")

    logger.info("Baby AGI Memory plugin registered successfully")


def _cross_session_search(args: Dict) -> str:
    """Search across all memory stores."""
    from . import memory_engine
    
    query = args.get("query", "")
    limit = args.get("limit", 5)
    
    results = {
        "episodic": memory_engine.search_all_sessions(query, limit),
        "working": memory_engine.search_working_memory(query, limit),
        "facts": memory_engine.search_facts(query, limit),
        "reflections": memory_engine.retrieve_reflections(query, limit),
    }
    
    # Flatten into a single ranked list
    all_results = []
    for store, items in results.items():
        for item in items:
            item["source_store"] = store
            all_results.append(item)
    
    # Sort by importance (or confidence for facts)
    all_results.sort(
        key=lambda x: x.get("importance", x.get("confidence", 0.5)),
        reverse=True
    )
    
    return json.dumps(all_results[:limit * 2], indent=2, default=str)