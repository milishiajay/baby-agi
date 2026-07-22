#!/usr/bin/env python3
"""
Baby AGI UAKF Export — Hermes Knowledge Export
===============================================
Exports all Hermes agent knowledge to the Universal Agent Knowledge Format (UAKF).
This makes the agent's learned knowledge portable to any other agent system.

Usage: python3 uakf_export.py [--output-dir agent-export]
"""
import json
import os
import sys
import sqlite3
import yaml
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List

HERMES_HOME = Path.home() / ".hermes"
MNEMOSYNE_DB = HERMES_HOME / "mnemosyne" / "data" / "mnemosyne.db"
SKILLS_DIR = HERMES_HOME / "skills"
SESSIONS_DIR = HERMES_HOME / "sessions"
MEMORY_FILE = HERMES_HOME / "memories" / "MEMORY.md"
USER_FILE = HERMES_HOME / "memories" / "USER.md"
SOUL_FILE = HERMES_HOME / "SOUL.md"
CONFIG_FILE = HERMES_HOME / "config.yaml"


def export_all(output_dir: str = "agent-export"):
    """Export all Hermes knowledge to UAKF format."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    
    manifest = {
        "source_system": "hermes",
        "version": "1.0",
        "exported_at": datetime.now().isoformat(),
        "hermes_version": _get_hermes_version(),
    }
    
    # Export each knowledge type
    counts = {}
    counts["procedural"] = _export_procedural(out / "procedural")
    counts["declarative"] = _export_declarative(out / "declarative")
    counts["episodic"] = _export_episodic(out / "episodic")
    counts["behavioral"] = _export_behavioral(out / "behavioral")
    counts["scheduled"] = _export_scheduled(out / "scheduled")
    counts["calibration"] = _export_calibration(out / "calibration")
    counts["reflections"] = _export_reflections(out / "reflections")
    
    manifest["counts"] = counts
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2))
    
    print(f"Export complete → {out}/")
    print(f"  Procedural (skills): {counts['procedural']}")
    print(f"  Declarative (facts): {counts['declarative']}")
    print(f"  Episodic (sessions): {counts['episodic']}")
    print(f"  Behavioral (soul/config): {counts['behavioral']}")
    print(f"  Scheduled (cron): {counts['scheduled']}")
    print(f"  Calibration: {counts['calibration']}")
    print(f"  Reflections: {counts['reflections']}")
    return manifest


def _get_hermes_version() -> str:
    try:
        import subprocess
        result = subprocess.run(["hermes", "--version"], capture_output=True, text=True, timeout=5)
        return result.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def _export_procedural(out_dir: Path) -> int:
    """Export skills as procedural knowledge."""
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    index = []
    
    if not SKILLS_DIR.exists():
        (out_dir / "index.json").write_text("[]")
        return 0
    
    # Find all SKILL.md files
    for skill_path in SKILLS_DIR.rglob("SKILL.md"):
        try:
            content = skill_path.read_text()
            # Extract name from frontmatter
            name_match = re.search(r'^name:\s*(.+)$', content, re.MULTILINE)
            name = name_match.group(1).strip() if name_match else skill_path.parent.name
            desc_match = re.search(r'^description:\s*(.+)$', content, re.MULTILINE)
            description = desc_match.group(1).strip() if desc_match else ""
            
            skill_data = {
                "id": f"skill-{count:03d}",
                "name": name,
                "description": description,
                "content": content,
                "source_system": "hermes",
                "path": str(skill_path.relative_to(HERMES_HOME)),
            }
            
            (out_dir / f"skill-{count:03d}.json").write_text(json.dumps(skill_data, indent=2))
            index.append({"id": skill_data["id"], "name": name, "description": description[:100]})
            count += 1
        except Exception as e:
            print(f"  WARN: Could not export skill {skill_path}: {e}")
    
    (out_dir / "index.json").write_text(json.dumps(index, indent=2))
    return count


def _export_declarative(out_dir: Path) -> int:
    """Export memory facts as declarative knowledge."""
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    index = []
    
    # Export MEMORY.md and USER.md entries
    for mem_file, category in [(MEMORY_FILE, "memory"), (USER_FILE, "user_profile")]:
        if mem_file.exists():
            content = mem_file.read_text()
            # Split on § delimiter (Hermes memory format)
            entries = [e.strip() for e in content.split("§") if e.strip() and not e.strip().startswith("═══")]
            for entry in entries:
                fact_data = {
                    "id": f"fact-{count:03d}",
                    "content": entry,
                    "category": category,
                    "confidence": 1.0,
                    "source": "hermes_memory",
                    "timestamp": datetime.now().isoformat(),
                }
                (out_dir / f"fact-{count:03d}.json").write_text(json.dumps(fact_data, indent=2))
                index.append({"id": fact_data["id"], "category": category, "preview": entry[:80]})
                count += 1
    
    # Also export consolidated facts from Mnemosyne
    if MNEMOSYNE_DB.exists():
        try:
            conn = sqlite3.connect(str(MNEMOSYNE_DB))
            conn.row_factory = sqlite3.Row
            facts = conn.execute(
                "SELECT subject, predicate, object, confidence, mention_count FROM consolidated_facts LIMIT 200"
            ).fetchall()
            for f in facts:
                fact_data = {
                    "id": f"fact-{count:03d}",
                    "content": f"{f['subject']} {f['predicate']} {f['object']}",
                    "category": "consolidated_fact",
                    "confidence": f["confidence"],
                    "source": "mnemosyne",
                    "mention_count": f["mention_count"],
                }
                (out_dir / f"fact-{count:03d}.json").write_text(json.dumps(fact_data, indent=2))
                index.append({"id": fact_data["id"], "category": "consolidated_fact", "preview": fact_data["content"][:80]})
                count += 1
            conn.close()
        except Exception as e:
            print(f"  WARN: Could not export Mnemosyne facts: {e}")
    
    (out_dir / "index.json").write_text(json.dumps(index, indent=2))
    return count


def _export_episodic(out_dir: Path) -> int:
    """Export session summaries as episodic knowledge."""
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    index = []
    
    if MNEMOSYNE_DB.exists():
        try:
            conn = sqlite3.connect(str(MNEMOSYNE_DB))
            conn.row_factory = sqlite3.Row
            sessions = conn.execute(
                "SELECT DISTINCT session_id, content, importance, created_at FROM episodic_memory ORDER BY created_at DESC LIMIT 100"
            ).fetchall()
            for s in sessions:
                session_data = {
                    "id": f"session-{count:03d}",
                    "session_id": s["session_id"],
                    "summary": s["content"][:500] if s["content"] else "",
                    "importance": s["importance"],
                    "timestamp": s["created_at"],
                }
                (out_dir / f"session-{count:03d}.json").write_text(json.dumps(session_data, indent=2))
                index.append({"id": session_data["id"], "session_id": s["session_id"], "preview": session_data["summary"][:80]})
                count += 1
            conn.close()
        except Exception as e:
            print(f"  WARN: Could not export episodic memory: {e}")
    
    (out_dir / "index.json").write_text(json.dumps(index, indent=2))
    return count


def _export_behavioral(out_dir: Path) -> int:
    """Export SOUL.md and config as behavioral knowledge."""
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    
    # SOUL.md
    if SOUL_FILE.exists():
        soul_data = {
            "id": "behavioral-001",
            "type": "soul",
            "content": SOUL_FILE.read_text(),
        }
        (out_dir / "soul.json").write_text(json.dumps(soul_data, indent=2))
        count += 1
    
    # config.yaml (non-secret parts)
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE) as f:
                config = yaml.safe_load(f) or {}
            # Remove sensitive fields
            safe_config = _sanitize_config(config)
            config_data = {
                "id": "behavioral-002",
                "type": "config",
                "content": safe_config,
            }
            (out_dir / "config.json").write_text(json.dumps(config_data, indent=2, default=str))
            count += 1
        except Exception as e:
            print(f"  WARN: Could not export config: {e}")
    
    return count


def _sanitize_config(config: Dict) -> Dict:
    """Remove sensitive fields from config before export."""
    safe = {}
    sensitive_keys = {"api_key", "token", "secret", "password", "key"}
    for k, v in config.items():
        if any(s in k.lower() for s in sensitive_keys):
            safe[k] = "***REDACTED***"
        elif isinstance(v, dict):
            safe[k] = _sanitize_config(v)
        else:
            safe[k] = v
    return safe


def _export_scheduled(out_dir: Path) -> int:
    """Export cron jobs as scheduled knowledge."""
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    index = []
    
    # Read cron jobs from Hermes
    try:
        import subprocess
        result = subprocess.run(
            ["hermes", "cron", "list", "--json"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            jobs = json.loads(result.stdout)
            for job in jobs:
                job_data = {
                    "id": f"routine-{count:03d}",
                    "name": job.get("name", ""),
                    "schedule": job.get("schedule", ""),
                    "enabled": job.get("enabled", True),
                    "prompt": job.get("prompt_preview", ""),
                }
                (out_dir / f"routine-{count:03d}.json").write_text(json.dumps(job_data, indent=2))
                index.append({"id": job_data["id"], "name": job_data["name"], "schedule": job_data["schedule"]})
                count += 1
    except Exception as e:
        print(f"  WARN: Could not export cron jobs: {e}")
    
    (out_dir / "index.json").write_text(json.dumps(index, indent=2))
    return count


def _export_calibration(out_dir: Path) -> int:
    """Export calibration data."""
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    
    if MNEMOSYNE_DB.exists():
        try:
            conn = sqlite3.connect(str(MNEMOSYNE_DB))
            conn.row_factory = sqlite3.Row
            
            # Outcomes
            outcomes = conn.execute("SELECT * FROM baby_agi_outcomes LIMIT 100").fetchall()
            if outcomes:
                (out_dir / "outcomes.json").write_text(
                    json.dumps([dict(o) for o in outcomes], indent=2, default=str)
                )
                count += len(outcomes)
            
            # Calibration
            cal = conn.execute("SELECT * FROM baby_agi_calibration").fetchall()
            if cal:
                (out_dir / "confidence-calibration.json").write_text(
                    json.dumps([dict(c) for c in cal], indent=2, default=str)
                )
                count += len(cal)
            
            # Skill success rates
            skills = conn.execute("SELECT * FROM baby_agi_skills").fetchall()
            if skills:
                (out_dir / "skill-success-rates.json").write_text(
                    json.dumps([dict(s) for s in skills], indent=2, default=str)
                )
                count += len(skills)
            
            conn.close()
        except Exception as e:
            print(f"  WARN: Could not export calibration: {e}")
    
    return count


def _export_reflections(out_dir: Path) -> int:
    """Export reflections (Reflexion buffer)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    index = []
    
    if MNEMOSYNE_DB.exists():
        try:
            conn = sqlite3.connect(str(MNEMOSYNE_DB))
            conn.row_factory = sqlite3.Row
            reflections = conn.execute("SELECT * FROM baby_agi_reflections").fetchall()
            for r in reflections:
                refl_data = {
                    "id": f"reflection-{count:03d}",
                    "task": r["task_description"],
                    "what_went_wrong": r["what_went_wrong"],
                    "what_to_try_next": r["what_to_try_next"],
                    "retrieval_cues": json.loads(r["retrieval_cues"]) if r["retrieval_cues"] else [],
                    "timestamp": r["created"],
                }
                (out_dir / f"reflection-{count:03d}.json").write_text(json.dumps(refl_data, indent=2))
                index.append({"id": refl_data["id"], "task": r["task_description"][:60]})
                count += 1
            conn.close()
        except Exception as e:
            print(f"  WARN: Could not export reflections: {e}")
    
    (out_dir / "index.json").write_text(json.dumps(index, indent=2))
    return count


if __name__ == "__main__":
    output = sys.argv[sys.argv.index("--output-dir") + 1] if "--output-dir" in sys.argv else "agent-export"
    export_all(output)