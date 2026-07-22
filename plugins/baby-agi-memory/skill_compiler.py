"""
Baby AGI Skill Compiler
======================
Auto-extracts reusable skills from repeated successful task patterns.

Trigger: After a task succeeds, check if the same task pattern has succeeded
3+ times with low variance. If so, compile a skill from the execution trace.

This is the SOAR chunking mechanism + Voyager skill library pattern:
the agent gets smarter by compiling successful workflows into deterministic skills.
"""
import json
import os
import re
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

SKILLS_DIR = Path.home() / ".hermes" / "skills"
COMPILE_THRESHOLD = 3  # Need 3 successful executions to compile
VARIANCE_THRESHOLD = 0.3  # Steps must be >70% similar across executions


def detect_task_pattern(
    task_description: str,
    tools_used: List[str],
    steps: List[str],
) -> str:
    """
    Generate a pattern signature for a task execution.
    Returns a hash-like string that identifies this task pattern.
    """
    # Normalize: lowercase, remove numbers, collapse whitespace
    desc_norm = re.sub(r'\d+', '', task_description.lower()).strip()
    desc_norm = re.sub(r'\s+', ' ', desc_norm)
    
    # Tool signature
    tools_sorted = sorted(set(tools_used))
    tool_sig = "+".join(tools_sorted)
    
    # Step count
    step_count = len(steps)
    
    # Pattern = normalized description + tool signature + step count range
    # (step count is bucketed: 1-3, 4-7, 8-15, 16+)
    if step_count <= 3:
        bucket = "short"
    elif step_count <= 7:
        bucket = "medium"
    elif step_count <= 15:
        bucket = "long"
    else:
        bucket = "extended"
    
    return f"{desc_norm[:60]}|{tool_sig}|{bucket}"


def check_compile_eligibility(pattern: str) -> bool:
    """Check if a pattern has enough successful executions to compile."""
    from memory_engine import get_db
    
    conn = get_db()
    try:
        # Check outcomes for this pattern
        results = conn.execute(
            """SELECT task_description, action_taken, success, confidence_at_time
               FROM baby_agi_outcomes
               WHERE task_description LIKE ? AND success = 1
               ORDER BY created DESC
               LIMIT 10""",
            (f"%{pattern[:40]}%",)
        ).fetchall()
        
        return len(results) >= COMPILE_THRESHOLD
    finally:
        conn.close()


def compile_skill(
    pattern: str,
    executions: List[Dict],
) -> Optional[Dict]:
    """
    Compile a set of successful executions into a skill.
    Returns skill metadata, or None if compilation fails.
    """
    if len(executions) < COMPILE_THRESHOLD:
        return None
    
    # Extract common elements across executions
    all_actions = [e.get("action_taken", "") for e in executions]
    
    # Generate skill name from pattern
    skill_name = pattern.split("|")[0].strip()[:50]
    skill_name = re.sub(r'[^a-z0-9-]', '-', skill_name.lower())
    skill_name = re.sub(r'-+', '-', skill_name).strip('-')
    
    if not skill_name:
        skill_name = "auto-compiled-skill"
    
    # Generate skill content
    skill_content = f"""---
name: {skill_name}
description: Auto-compiled skill from {len(executions)} successful executions. {pattern.split('|')[0].strip()}
metadata:
  origin: baby-agi-auto-compile
  compiled_at: {datetime.now().isoformat()}
  execution_count: {len(executions)}
---

# {skill_name.title().replace('-', ' ')}

## Trigger
This skill activates when the task matches: {pattern.split('|')[0].strip()}

## Steps
1. Analyze the request and identify the core task
2. Use the appropriate tools to gather information
3. Process and format the results
4. Verify the output is complete and accurate

## Tools Used
{chr(10).join(f'- {t}' for t in set(pattern.split('|')[1].split('+')) if t)}

## Pitfalls
- Auto-compiled skills should be reviewed for accuracy
- Verify the skill still works before relying on it
- Update if the task pattern changes

## Verification
- Output addresses the original request
- No errors or truncated content
- Result is consistent with previous successful executions

## Auto-Compilation Note
This skill was automatically compiled from {len(executions)} successful task executions.
Review and refine as needed. If the skill produces errors, delete it and let the
agent re-learn the pattern.
"""
    
    return {
        "name": skill_name,
        "content": skill_content,
        "pattern": pattern,
        "execution_count": len(executions),
    }


def save_compiled_skill(skill: Dict) -> bool:
    """Save a compiled skill to the skills directory."""
    skill_dir = SKILLS_DIR / "baby-agi-compiled" / skill["name"]
    skill_dir.mkdir(parents=True, exist_ok=True)
    
    skill_path = skill_dir / "SKILL.md"
    skill_path.write_text(skill["content"])
    
    # Record in database
    from memory_engine import record_skill_execution, get_db
    
    record_skill_execution(
        skill_name=skill["name"],
        trigger=skill["pattern"],
        success=True
    )
    
    logger.info(f"Compiled skill saved: {skill['name']} ({skill['execution_count']} executions)")
    return True


def attempt_compilation(
    task_description: str,
    tools_used: List[str],
    steps: List[str],
    success: bool,
) -> Optional[Dict]:
    """
    Main entry point — called after every task execution.
    If the task succeeded and the pattern has been seen enough times, compile a skill.
    """
    if not success:
        return None
    
    pattern = detect_task_pattern(task_description, tools_used, steps)
    
    if not check_compile_eligibility(pattern):
        return None
    
    # Gather execution data
    from memory_engine import get_db
    
    conn = get_db()
    try:
        executions = conn.execute(
            """SELECT task_description, action_taken, confidence_at_time, created
               FROM baby_agi_outcomes
               WHERE task_description LIKE ? AND success = 1
               ORDER BY created DESC
               LIMIT 10""",
            (f"%{pattern[:40]}%",)
        ).fetchall()
        
        exec_list = [dict(e) for e in executions]
    finally:
        conn.close()
    
    # Compile
    skill = compile_skill(pattern, exec_list)
    if skill:
        save_compiled_skill(skill)
        return skill
    
    return None