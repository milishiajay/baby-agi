#!/usr/bin/env python3
"""
Baby AGI Consolidation Engine — Nightly Sleep-Learning
=====================================================
Runs as a cron job (3am daily) to:
1. Update activation scores for all memories
2. Update calibration for all task types
3. Prune low-activation memories (mark as degraded, never delete)
4. Check for skill staleness
5. Generate growth report

Usage: python3 consolidation.py [--dry-run]
"""
import sys
import os
import json
import logging
from datetime import datetime
from pathlib import Path

# Add plugin to path
PLUGIN_DIR = Path(__file__).parent
sys.path.insert(0, str(PLUGIN_DIR))

from memory_engine import (
    ensure_schema, update_all_calibration, prune_low_activation_memories,
    log_consolidation, growth_report, get_db, now_iso
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("baby-agi-consolidation")


def run_consolidation(dry_run: bool = False):
    """Run the nightly consolidation pass."""
    logger.info(f"Baby AGI consolidation starting (dry_run={dry_run})")
    
    ensure_schema()
    
    # 1. Update calibration for all task types
    logger.info("Step 1: Updating calibration...")
    if not dry_run:
        cal_count = update_all_calibration()
        logger.info(f"  Updated {cal_count} task types")
    else:
        cal_count = 0
    
    # 2. Prune low-activation memories
    logger.info("Step 2: Pruning low-activation memories...")
    if not dry_run:
        pruned = prune_low_activation_memories(threshold=0.05)
        logger.info(f"  Degraded {pruned} memories (marked, not deleted)")
    else:
        pruned = 0
    
    # 3. Check for stale skills
    logger.info("Step 3: Checking skill staleness...")
    conn = get_db()
    try:
        stale = conn.execute(
            """UPDATE baby_agi_skills 
               SET staleness_flag = 1 
               WHERE last_executed < datetime('now', '-90 days')
               AND staleness_flag = 0"""
        ).rowcount
        if not dry_run:
            conn.commit()
        logger.info(f"  Marked {stale} skills as stale")
    finally:
        conn.close()
    
    # 4. Generate growth report
    logger.info("Step 4: Generating growth report...")
    report = growth_report()
    report_text = json.dumps(report, indent=2, default=str)
    logger.info(f"  Report:\n{report_text}")
    
    # 5. Log the consolidation run
    if not dry_run:
        log_consolidation(
            facts_extracted=0,  # Fact extraction requires LLM — separate step
            reflections_stored=0,  # Reflections are stored inline, not in consolidation
            skills_compiled=0,  # Skill compilation requires pattern detection — separate step
            memories_pruned=pruned,
            memories_promoted=0,
            calibration_updated=cal_count,
            growth_report_text=report_text,
        )
    
    logger.info("Consolidation complete.")
    
    # Print summary for cron delivery
    summary = f"""
🌙 Baby AGI Nightly Consolidation — {datetime.now().strftime('%Y-%m-%d %H:%M')}

Memory State:
  Working memories: {report['working_memory_count']}
  Episodic memories: {report['episodic_memory_count']}
  Consolidated facts: {report['consolidated_facts']}
  Reflections: {report['reflections']}
  Tracked skills: {report['tracked_skills']}
  Registered tools: {report['registered_tools']}
  Stale skills: {report['stale_skills']}

This run:
  Calibration updated: {cal_count} task types
  Memories degraded: {pruned}
  Retrieval weights: {report.get('retrieval_weights', 'default')}
"""
    print(summary)
    return summary


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    run_consolidation(dry_run=dry)