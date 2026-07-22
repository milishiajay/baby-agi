"""
Baby AGI Memory Engine
======================
Core memory operations: inline capture, activation scoring, reflection storage/retrieval,
calibration tracking, and cross-session context retrieval.

All operations work on the existing Mnemosyne SQLite DB with baby-agi schema extensions.
"""
import json
import sqlite3
import os
import time
import math
import uuid
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Mnemosyne DB path
MNEMOSYNE_DB = Path.home() / ".hermes" / "mnemosyne" / "data" / "mnemosyne.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"

# Decay rate for ACT-R activation (lower = slower decay)
DECAY_RATE = 0.5
# Recency half-life in seconds (7 days)
RECENCY_HALFLIFE = 7 * 24 * 3600


def get_db() -> sqlite3.Connection:
    """Get a connection to the Mnemosyne DB with baby-agi extensions."""
    conn = sqlite3.connect(str(MNEMOSYNE_DB))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def ensure_schema():
    """Ensure baby-agi tables exist in the Mnemosyne DB."""
    if not MNEMOSYNE_DB.exists():
        logger.warning(f"Mnemosyne DB not found at {MNEMOSYNE_DB}")
        return
    
    conn = get_db()
    try:
        schema_sql = SCHEMA_PATH.read_text()
        conn.executescript(schema_sql)
        conn.commit()
        logger.info("Baby AGI schema verified/installed")
    except Exception as e:
        logger.error(f"Schema installation failed: {e}")
    finally:
        conn.close()


def now_iso() -> str:
    return datetime.now().isoformat()


# ============================================================
# INLINE MEMORY CAPTURE (real-time during conversation)
# ============================================================

def store_reflection(
    task_description: str,
    what_went_wrong: str,
    what_to_try_next: str,
    retrieval_cues: List[str],
    session_id: str = "",
    importance: float = 0.5,
) -> str:
    """Store a failure reflection (Reflexion pattern)."""
    reflection_id = str(uuid.uuid4())
    conn = get_db()
    try:
        conn.execute(
            """INSERT INTO baby_agi_reflections 
               (id, task_description, what_went_wrong, what_to_try_next, 
                retrieval_cues, created, times_retrieved, last_retrieved, 
                session_id, importance)
               VALUES (?, ?, ?, ?, ?, ?, 0, NULL, ?, ?)""",
            (reflection_id, task_description, what_went_wrong,
             what_to_try_next, json.dumps(retrieval_cues), now_iso(),
             session_id, importance)
        )
        # Also index in FTS
        conn.execute(
            """INSERT INTO fts_reflections 
               (task_description, what_went_wrong, what_to_try_next, retrieval_cues)
               VALUES (?, ?, ?, ?)""",
            (task_description, what_went_wrong, what_to_try_next,
             " ".join(retrieval_cues))
        )
        conn.commit()
        logger.info(f"Stored reflection for task: {task_description[:60]}")
        return reflection_id
    finally:
        conn.close()


def retrieve_reflections(task_description: str, limit: int = 3) -> List[Dict]:
    """Retrieve relevant reflections for a task (FTS + LIKE fallback)."""
    conn = get_db()
    try:
        # Try FTS first, with proper rowid linking
        # baby_agi_reflections has implicit rowid (SQLite auto-increments)
        # FTS5 default operator is AND; use OR for broader recall
        fts_query = " OR ".join(task_description.split()[:5])
        results = conn.execute(
            """SELECT r.id, r.task_description, r.what_went_wrong, 
                      r.what_to_try_next, r.importance, r.created,
                      r.times_retrieved
               FROM baby_agi_reflections r
               WHERE r.rowid IN (
                   SELECT rowid FROM fts_reflections WHERE fts_reflections MATCH ?
               )
               ORDER BY r.importance DESC, r.created DESC
               LIMIT ?""",
               (fts_query, limit)
        ).fetchall()
        
        # Fallback to LIKE if FTS returns nothing
        if not results:
            keywords = task_description.split()[:3]
            like_pattern = "%" + "%".join(keywords) + "%"
            results = conn.execute(
                """SELECT r.id, r.task_description, r.what_went_wrong, 
                          r.what_to_try_next, r.importance, r.created,
                          r.times_retrieved
                   FROM baby_agi_reflections r
                   WHERE r.task_description LIKE ? OR r.what_went_wrong LIKE ?
                          OR r.retrieval_cues LIKE ?
                   ORDER BY r.importance DESC, r.created DESC
                   LIMIT ?""",
                (like_pattern, like_pattern, like_pattern, limit)
            ).fetchall()
        
        # Update retrieval stats
        for r in results:
            conn.execute(
                """UPDATE baby_agi_reflections 
                   SET times_retrieved = times_retrieved + 1,
                       last_retrieved = ?
                   WHERE id = ?""",
                (now_iso(), r["id"])
            )
        conn.commit()
        
        return [dict(r) for r in results]
    except Exception as e:
        logger.debug(f"Reflection retrieval failed: {e}")
        return []
    finally:
        conn.close()


# ============================================================
# ACTIVATION SCORING (ACT-R inspired)
# ============================================================

def compute_activation(
    times_accessed: int,
    last_accessed: Optional[str],
    importance: float = 0.5,
    created: Optional[str] = None,
) -> float:
    """
    ACT-R activation: B_i = ln(sum(t_j^(-d)) + recency_boost + frequency_boost.
    """
    # Base-level activation (decays with time, restored by access)
    if times_accessed == 0:
        base = 0.0
    else:
        # Simplified: ln(access_count) * decay factor
        base = math.log(1 + times_accessed) * (1 - DECAY_RATE)
    
    # Recency boost (exponential decay from last access)
    if last_accessed:
        try:
            last_dt = datetime.fromisoformat(last_accessed)
            elapsed = (datetime.now() - last_dt).total_seconds()
            recency = math.exp(-elapsed / RECENCY_HALFLIFE)
        except (ValueError, TypeError):
            recency = 0.0
    else:
        recency = 0.0
    
    # Frequency boost
    frequency = math.log(1 + times_accessed)
    
    # Importance weight
    imp = importance
    
    # Weighted combination
    # Weights are learned per-user (see retrieval_weights table)
    # Default: 0.4 semantic, 0.2 recency, 0.2 frequency, 0.2 importance
    activation = 0.2 * base + 0.3 * recency + 0.2 * frequency + 0.3 * imp
    
    return activation


def get_retrieval_weights() -> Tuple[float, float, float, float]:
    """Get learned retrieval weight vector."""
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT w_semantic, w_recency, w_frequency, w_importance FROM baby_agi_retrieval_weights WHERE id = 1"
        ).fetchone()
        if row:
            return row["w_semantic"], row["w_recency"], row["w_frequency"], row["w_importance"]
        return 0.4, 0.2, 0.2, 0.2
    finally:
        conn.close()


def update_retrieval_weights(w_sem: float, w_rec: float, w_freq: float, w_imp: float):
    """Update retrieval weights (from RPE learning)."""
    conn = get_db()
    try:
        conn.execute(
            """UPDATE baby_agi_retrieval_weights 
               SET w_semantic = ?, w_recency = ?, w_frequency = ?, w_importance = ?, 
                   last_updated = ?
               WHERE id = 1""",
            (w_sem, w_rec, w_freq, w_imp, now_iso())
        )
        conn.commit()
    finally:
        conn.close()


def log_memory_access(memory_type: str, memory_id: str, context: str = ""):
    """Log a memory access for activation tracking."""
    conn = get_db()
    try:
        conn.execute(
            """INSERT INTO baby_agi_activation_log (memory_type, memory_id, accessed_at, context)
               VALUES (?, ?, ?, ?)""",
            (memory_type, memory_id, now_iso(), context)
        )
        conn.commit()
    finally:
        conn.close()


# ============================================================
# OUTCOME TRACKING & CALIBRATION (RPE learning)
# ============================================================

def store_outcome(
    task_type: str,
    task_description: str,
    action_taken: str,
    expected_outcome: str,
    actual_outcome: str,
    success: int,
    confidence_at_time: float = 0.5,
    rpe: float = 0.0,
    model_used: str = "",
    cost_usd: float = 0.0,
    duration_seconds: float = 0.0,
    session_id: str = "",
) -> str:
    """Store a task outcome for calibration."""
    outcome_id = str(uuid.uuid4())
    conn = get_db()
    try:
        conn.execute(
            """INSERT INTO baby_agi_outcomes
               (id, task_type, task_description, action_taken, expected_outcome,
                actual_outcome, success, rpe, confidence_at_time, model_used,
                cost_usd, duration_seconds, session_id, created)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (outcome_id, task_type, task_description, action_taken,
             expected_outcome, actual_outcome, success, rpe,
             confidence_at_time, model_used, cost_usd, duration_seconds,
             session_id, now_iso())
        )
        conn.commit()
        return outcome_id
    finally:
        conn.close()


def update_calibration(task_type: str):
    """Recalculate calibration for a task type."""
    conn = get_db()
    try:
        # Get all outcomes for this task type
        outcomes = conn.execute(
            """SELECT success, confidence_at_time FROM baby_agi_outcomes 
               WHERE task_type = ? ORDER BY created DESC LIMIT 50""",
            (task_type,)
        ).fetchall()
        
        if not outcomes:
            return
        
        total = len(outcomes)
        success_count = sum(1 for o in outcomes if o["success"] == 1)
        avg_conf = sum(o["confidence_at_time"] for o in outcomes) / total
        actual_rate = success_count / total
        
        # Calibration offset: if overconfident, offset is negative (discount future confidence)
        offset = actual_rate - avg_conf
        
        # Adjust thresholds
        if actual_rate > 0.9:
            auto_threshold = 0.7  # very reliable, lower bar
            human_threshold = 0.4
        elif actual_rate > 0.7:
            auto_threshold = 0.8
            human_threshold = 0.5
        elif actual_rate > 0.5:
            auto_threshold = 0.85
            human_threshold = 0.6
        else:
            auto_threshold = 0.95  # unreliable, require high confidence
            human_threshold = 0.8
        
        conn.execute(
            """INSERT OR REPLACE INTO baby_agi_calibration
               (task_type, total_executions, success_count, avg_confidence,
                actual_success_rate, calibration_offset, auto_execute_threshold,
                ask_human_threshold, last_updated)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (task_type, total, success_count, avg_conf, actual_rate,
             offset, auto_threshold, human_threshold, now_iso())
        )
        conn.commit()
        logger.info(f"Calibration updated for '{task_type}': success_rate={actual_rate:.2f}")
    finally:
        conn.close()


def get_calibration(task_type: str) -> Optional[Dict]:
    """Get calibration data for a task type."""
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT * FROM baby_agi_calibration WHERE task_type = ?",
            (task_type,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


# ============================================================
# SKILL TRACKING
# ============================================================

def record_skill_execution(skill_name: str, trigger: str, success: bool):
    """Record a skill execution for tracking."""
    conn = get_db()
    try:
        # Check if skill exists
        row = conn.execute(
            "SELECT skill_name FROM baby_agi_skills WHERE skill_name = ?",
            (skill_name,)
        ).fetchone()
        
        if row:
            conn.execute(
                """UPDATE baby_agi_skills 
                   SET times_executed = times_executed + 1,
                       success_count = success_count + ?,
                       failure_count = failure_count + ?,
                       last_executed = ?,
                       staleness_flag = 0
                   WHERE skill_name = ?""",
                (1 if success else 0, 0 if success else 1, now_iso(), skill_name)
            )
        else:
            conn.execute(
                """INSERT INTO baby_agi_skills
                   (skill_name, trigger_description, times_executed, success_count,
                    failure_count, last_executed, first_compiled, auto_compiled,
                    staleness_flag)
                   VALUES (?, ?, 1, ?, 0, ?, ?, 0, 0)""",
                (skill_name, trigger, 1 if success else 0, now_iso(), now_iso())
            )
        
        # Check for staleness (>90 days unused)
        conn.execute(
            """UPDATE baby_agi_skills 
               SET staleness_flag = 1 
               WHERE last_executed < datetime('now', '-90 days')"""
        )
        
        conn.commit()
    finally:
        conn.close()


def get_skill_stats(skill_name: str) -> Optional[Dict]:
    """Get execution stats for a skill."""
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT * FROM baby_agi_skills WHERE skill_name = ?",
            (skill_name,)
        ).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


# ============================================================
# TOOL REGISTRY
# ============================================================

def register_tool(
    name: str,
    tool_type: str,
    source: str,
    trigger: str = "",
    capabilities: List[str] = None,
    dependencies: List[str] = None,
    self_built_from: str = "",
) -> str:
    """Register a discovered/built tool."""
    tool_id = str(uuid.uuid4())
    conn = get_db()
    try:
        conn.execute(
            """INSERT INTO baby_agi_tools
               (tool_id, name, type, source, trigger, capabilities, dependencies,
                install_date, last_used, success_rate, times_used, self_built_from)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL, 0.5, 0, ?)""",
            (tool_id, name, tool_type, source, trigger,
             json.dumps(capabilities or []), json.dumps(dependencies or []),
             now_iso(), self_built_from)
        )
        conn.commit()
        return tool_id
    finally:
        conn.close()


def find_tool(task_description: str) -> List[Dict]:
    """Find tools that match a task description."""
    conn = get_db()
    try:
        # FTS search on trigger
        results = conn.execute(
            """SELECT tool_id, name, type, source, trigger, capabilities,
                      success_rate, times_used, last_used
               FROM baby_agi_tools
               WHERE trigger LIKE ? OR capabilities LIKE ?
               ORDER BY success_rate DESC, times_used DESC
               LIMIT 5""",
            (f"%{task_description[:50]}%", f"%{task_description[:50]}%")
        ).fetchall()
        return [dict(r) for r in results]
    finally:
        conn.close()


# ============================================================
# CROSS-SESSION MEMORY (the key fix for Discord multi-chat)
# ============================================================

def search_all_sessions(query: str, limit: int = 5) -> List[Dict]:
    """Search across ALL sessions for relevant context (cross-session)."""
    conn = get_db()
    try:
        # Search episodic memories across all sessions
        results = conn.execute(
            """SELECT e.id, e.content, e.session_id, e.importance,
                      e.created_at, e.recall_count, e.last_recalled,
                      e.memory_type, e.source
               FROM episodic_memory e
               JOIN fts_episodes f ON f.rowid = e.rowid
               WHERE fts_episodes MATCH ?
               ORDER BY e.importance DESC, e.created_at DESC
               LIMIT ?""",
            (query, limit)
        ).fetchall()
        
        # Update recall stats
        for r in results:
            conn.execute(
                """UPDATE episodic_memory 
                   SET recall_count = recall_count + 1,
                       last_recalled = ?
                   WHERE id = ?""",
                (now_iso(), r["id"])
            )
        conn.commit()
        
        return [dict(r) for r in results]
    except Exception as e:
        logger.debug(f"Cross-session search failed: {e}")
        return []
    finally:
        conn.close()


def search_working_memory(query: str, limit: int = 5) -> List[Dict]:
    """Search working memory (hot memory) for relevant facts."""
    conn = get_db()
    try:
        results = conn.execute(
            """SELECT w.id, w.content, w.source, w.importance,
                      w.memory_type, w.created_at, w.recall_count,
                      w.last_recalled, w.veracity
               FROM working_memory w
               JOIN fts_working f ON f.rowid = w.rowid
               WHERE fts_working MATCH ?
               ORDER BY w.importance DESC, w.recall_count DESC
               LIMIT ?""",
            (query, limit)
        ).fetchall()
        
        # Update recall
        for r in results:
            conn.execute(
                """UPDATE working_memory 
                   SET recall_count = recall_count + 1,
                       last_recalled = ?
                   WHERE id = ?""",
                (now_iso(), r["id"])
            )
        conn.commit()
        
        return [dict(r) for r in results]
    except Exception as e:
        logger.debug(f"Working memory search failed: {e}")
        return []
    finally:
        conn.close()


def search_facts(query: str, limit: int = 5) -> List[Dict]:
    """Search consolidated facts (subject/predicate/object triples)."""
    conn = get_db()
    try:
        results = conn.execute(
            """SELECT fact_id, subject, predicate, object, confidence,
                      mention_count, last_seen, veracity
               FROM consolidated_facts
               WHERE subject LIKE ? OR predicate LIKE ? OR object LIKE ?
               ORDER BY confidence DESC, mention_count DESC
               LIMIT ?""",
            (f"%{query}%", f"%{query}%", f"%{query}%", limit)
        ).fetchall()
        return [dict(r) for r in results]
    except Exception as e:
        logger.debug(f"Fact search failed: {e}")
        return []
    finally:
        conn.close()


# ============================================================
# GROWTH REPORT
# ============================================================

def growth_report() -> Dict:
    """Generate a growth report showing current agent state."""
    conn = get_db()
    try:
        stats = {}
        
        # Memory counts
        stats["working_memory_count"] = conn.execute("SELECT COUNT(*) FROM working_memory").fetchone()[0]
        stats["episodic_memory_count"] = conn.execute("SELECT COUNT(*) FROM episodic_memory").fetchone()[0]
        stats["consolidated_facts"] = conn.execute("SELECT COUNT(*) FROM consolidated_facts").fetchone()[0]
        stats["reflections"] = conn.execute("SELECT COUNT(*) FROM baby_agi_reflections").fetchone()[0]
        stats["outcomes"] = conn.execute("SELECT COUNT(*) FROM baby_agi_outcomes").fetchone()[0]
        stats["calibrated_tasks"] = conn.execute("SELECT COUNT(*) FROM baby_agi_calibration").fetchone()[0]
        stats["tracked_skills"] = conn.execute("SELECT COUNT(*) FROM baby_agi_skills").fetchone()[0]
        stats["registered_tools"] = conn.execute("SELECT COUNT(*) FROM baby_agi_tools").fetchone()[0]
        stats["stale_skills"] = conn.execute("SELECT COUNT(*) FROM baby_agi_skills WHERE staleness_flag = 1").fetchone()[0]
        
        # Recent activity (last 24h)
        stats["recent_outcomes"] = conn.execute(
            "SELECT COUNT(*) FROM baby_agi_outcomes WHERE created > datetime('now', '-1 day')"
        ).fetchone()[0]
        stats["recent_reflections"] = conn.execute(
            "SELECT COUNT(*) FROM baby_agi_reflections WHERE created > datetime('now', '-1 day')"
        ).fetchone()[0]
        
        # Retrieval weights
        weights = conn.execute(
            "SELECT w_semantic, w_recency, w_frequency, w_importance FROM baby_agi_retrieval_weights WHERE id = 1"
        ).fetchone()
        if weights:
            stats["retrieval_weights"] = {
                "semantic": round(weights["w_semantic"], 3),
                "recency": round(weights["w_recency"], 3),
                "frequency": round(weights["w_frequency"], 3),
                "importance": round(weights["w_importance"], 3),
            }
        
        return stats
    finally:
        conn.close()


# ============================================================
# CONSOLIDATION (nightly sleep-learning)
# ============================================================

def log_consolidation(
    facts_extracted: int = 0,
    reflections_stored: int = 0,
    skills_compiled: int = 0,
    memories_pruned: int = 0,
    memories_promoted: int = 0,
    calibration_updated: int = 0,
    growth_report_text: str = "",
):
    """Log a consolidation run."""
    conn = get_db()
    try:
        conn.execute(
            """INSERT INTO baby_agi_consolidation_log
               (run_date, facts_extracted, reflections_stored, skills_compiled,
                memories_pruned, memories_promoted, calibration_updated,
                growth_report, created)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (datetime.now().strftime("%Y-%m-%d"), facts_extracted, reflections_stored,
             skills_compiled, memories_pruned, memories_promoted,
             calibration_updated, growth_report_text, now_iso())
        )
        conn.commit()
    finally:
        conn.close()


def update_all_calibration():
    """Recalculate calibration for all task types."""
    conn = get_db()
    try:
        task_types = conn.execute(
            "SELECT DISTINCT task_type FROM baby_agi_outcomes"
        ).fetchall()
        
        for tt in task_types:
            update_calibration(tt["task_type"])
        
        return len(task_types)
    finally:
        conn.close()


def prune_low_activation_memories(threshold: float = 0.05):
    """Demote low-activation memories (don't delete, just mark degraded)."""
    conn = get_db()
    try:
        # Find episodic memories with low recall and old last_recalled
        old_memories = conn.execute(
            """SELECT id, recall_count, last_recalled, importance
               FROM episodic_memory
               WHERE (last_recalled IS NULL OR last_recalled < datetime('now', '-30 days'))
               AND recall_count < 2
               AND importance < 0.3
               AND degraded_at IS NULL
               LIMIT 50"""
        ).fetchall()
        
        count = 0
        for mem in old_memories:
            activation = compute_activation(
                mem["recall_count"] or 0,
                mem["last_recalled"],
                mem["importance"] or 0.3
            )
            if activation < threshold:
                conn.execute(
                    "UPDATE episodic_memory SET degraded_at = ? WHERE id = ?",
                    (now_iso(), mem["id"])
                )
                count += 1
        
        conn.commit()
        return count
    finally:
        conn.close()


# Initialize schema on import
ensure_schema()