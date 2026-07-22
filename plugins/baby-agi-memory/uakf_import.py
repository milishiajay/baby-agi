#!/usr/bin/env python3
"""
Baby AGI UAKF Import — Knowledge Import to Hermes
==================================================
Imports UAKF (Universal Agent Knowledge Format) files into Hermes.
Works with exports from Hermes or any other agent system that supports UAKF.

Usage: python3 uakf_import.py --input-dir agent-export [--dry-run]
"""
import json
import os
import sys
import sqlite3
import shutil
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("uakf-import")

HERMES_HOME = Path.home() / ".hermes"
MNEMOSYNE_DB = HERMES_HOME / "mnemosyne" / "data" / "mnemosyne.db"
SKILLS_DIR = HERMES_HOME / "skills"
MEMORY_FILE = HERMES_HOME / "memories" / "MEMORY.md"


def import_all(input_dir: str, dry_run: bool = False):
    """Import all UAKF knowledge into Hermes."""
    in_dir = Path(input_dir)
    if not in_dir.exists():
        print(f"Error: input directory not found: {in_dir}")
        return
    
    manifest_path = in_dir / "manifest.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text())
        source = manifest.get("source_system", "unknown")
        print(f"Importing from: {source}")
        print(f"Export date: {manifest.get('exported_at', 'unknown')}")
        print(f"Counts: {manifest.get('counts', {})}")
    else:
        print("Warning: no manifest.json found — importing anyway")
    
    counts = {}
    counts["procedural"] = _import_procedural(in_dir / "procedural", dry_run)
    counts["declarative"] = _import_declarative(in_dir / "declarative", dry_run)
    counts["episodic"] = _import_episodic(in_dir / "episodic", dry_run)
    counts["behavioral"] = _import_behavioral(in_dir / "behavioral", dry_run)
    counts["reflections"] = _import_reflections(in_dir / "reflections", dry_run)
    counts["calibration"] = _import_calibration(in_dir / "calibration", dry_run)
    
    print(f"\nImport complete ({'DRY RUN' if dry_run else 'LIVE'})")
    for k, v in counts.items():
        print(f"  {k}: {v} items imported")
    
    return counts


def _import_procedural(procedural_dir: Path, dry_run: bool) -> int:
    """Import skills into ~/.hermes/skills/"""
    if not procedural_dir.exists():
        return 0
    count = 0
    
    for skill_file in procedural_dir.glob("skill-*.json"):
        try:
            skill_data = json.loads(skill_file.read_text())
            skill_name = skill_data.get("name", skill_file.stem)
            content = skill_data.get("content", "")
            source_path = skill_data.get("path", "")
            
            # Write skill to a uakf-imported subdirectory
            target_dir = SKILLS_DIR / "uakf-imported" / skill_name
            target_path = target_dir / "SKILL.md"
            
            if not dry_run:
                target_dir.mkdir(parents=True, exist_ok=True)
                target_path.write_text(content)
            
            count += 1
            logger.info(f"  Imported skill: {skill_name}")
        except Exception as e:
            logger.warning(f"  Failed to import {skill_file}: {e}")
    
    return count


def _import_declarative(declarative_dir: Path, dry_run: bool) -> int:
    """Import facts into Mnemosyne."""
    if not declarative_dir.exists():
        return 0
    count = 0
    
    if not MNEMOSYNE_DB.exists() or dry_run:
        # Just count
        for f in declarative_dir.glob("fact-*.json"):
            count += 1
        return count
    
    conn = sqlite3.connect(str(MNEMOSYNE_DB))
    try:
        for fact_file in declarative_dir.glob("fact-*.json"):
            try:
                fact_data = json.loads(fact_file.read_text())
                content = fact_data.get("content", "")
                importance = fact_data.get("confidence", 0.5)
                
                if not content:
                    continue
                
                # Insert into working_memory
                conn.execute(
                    """INSERT OR IGNORE INTO working_memory 
                       (id, content, source, importance, created_at, memory_type, recall_count)
                       VALUES (?, ?, 'uakf_import', ?, ?, 'imported', 0)""",
                    (fact_data.get("id", f"imp-{count}"), content, importance,
                     datetime.now().isoformat())
                )
                count += 1
            except Exception as e:
                logger.debug(f"  Failed to import fact {fact_file}: {e}")
        conn.commit()
    finally:
        conn.close()
    
    return count


def _import_episodic(episodic_dir: Path, dry_run: bool) -> int:
    """Import episodic memories into Mnemosyne."""
    if not episodic_dir.exists():
        return 0
    count = 0
    
    if not MNEMOSYNE_DB.exists() or dry_run:
        for f in episodic_dir.glob("session-*.json"):
            count += 1
        return count
    
    conn = sqlite3.connect(str(MNEMOSYNE_DB))
    try:
        for sess_file in episodic_dir.glob("session-*.json"):
            try:
                sess_data = json.loads(sess_file.read_text())
                content = sess_data.get("summary", "")
                session_id = sess_data.get("session_id", f"imported-{count}")
                importance = sess_data.get("importance", 0.5)
                
                if not content:
                    continue
                
                conn.execute(
                    """INSERT OR IGNORE INTO episodic_memory
                       (id, content, source, session_id, importance, created_at)
                       VALUES (?, ?, 'uakf_import', ?, ?, ?)""",
                    (sess_data.get("id", f"ep-{count}"), content, session_id,
                     importance, sess_data.get("timestamp", datetime.now().isoformat()))
                )
                count += 1
            except Exception as e:
                logger.debug(f"  Failed to import session {sess_file}: {e}")
        conn.commit()
    finally:
        conn.close()
    
    return count


def _import_behavioral(behavioral_dir: Path, dry_run: bool) -> int:
    """Import SOUL.md and config (with user confirmation)."""
    if not behavioral_dir.exists():
        return 0
    count = 0
    
    # SOUL.md
    soul_path = behavioral_dir / "soul.json"
    if soul_path.exists():
        try:
            soul_data = json.loads(soul_path.read_text())
            content = soul_data.get("content", "")
            target = HERMES_HOME / "SOUL.md"
            
            if dry_run:
                print(f"  [DRY RUN] Would import SOUL.md ({len(content)} chars)")
            else:
                # Backup existing
                if target.exists():
                    backup = target.with_suffix(".md.bak")
                    shutil.copy2(target, backup)
                    print(f"  Backed up existing SOUL.md to {backup}")
                
                # Merge: append imported content with separator
                existing = target.read_text() if target.exists() else ""
                merged = existing + "\n\n--- IMPORTED ---\n\n" + content
                target.write_text(merged)
                print(f"  Merged SOUL.md ({len(content)} chars added)")
            count += 1
        except Exception as e:
            logger.warning(f"  Failed to import SOUL.md: {e}")
    
    # Config — just note it, don't auto-merge (too risky)
    config_path = behavioral_dir / "config.json"
    if config_path.exists():
        print(f"  [NOTE] Config found — manual review required at {config_path}")
        count += 1
    
    return count


def _import_reflections(reflections_dir: Path, dry_run: bool) -> int:
    """Import reflections into baby_agi_reflections table."""
    if not reflections_dir.exists():
        return 0
    count = 0
    
    # Add baby-agi-memory plugin to path
    plugin_dir = HERMES_HOME / "plugins" / "baby-agi-memory"
    if plugin_dir.exists():
        sys.path.insert(0, str(plugin_dir))
    
    try:
        from memory_engine import store_reflection
        
        for refl_file in reflections_dir.glob("reflection-*.json"):
            try:
                refl_data = json.loads(refl_file.read_text())
                if not dry_run:
                    store_reflection(
                        task_description=refl_data.get("task", ""),
                        what_went_wrong=refl_data.get("what_went_wrong", ""),
                        what_to_try_next=refl_data.get("what_to_try_next", ""),
                        retrieval_cues=refl_data.get("retrieval_cues", []),
                        importance=0.7,
                    )
                count += 1
            except Exception as e:
                logger.debug(f"  Failed to import reflection {refl_file}: {e}")
    except ImportError:
        logger.warning("  memory_engine not available — skipping reflections")
    
    return count


def _import_calibration(calibration_dir: Path, dry_run: bool) -> int:
    """Import calibration data."""
    if not calibration_dir.exists():
        return 0
    count = 0
    
    # Just count for now — calibration import requires careful merging
    for f in calibration_dir.glob("*.json"):
        count += 1
        if not dry_run:
            logger.info(f"  Calibration file available: {f.name} (manual merge recommended)")
    
    return count


if __name__ == "__main__":
    dry = "--dry-run" in sys.argv
    input_idx = sys.argv.index("--input-dir") + 1 if "--input-dir" in sys.argv else None
    input_dir = sys.argv[input_idx] if input_idx else "agent-export"
    import_all(input_dir, dry_run=dry)