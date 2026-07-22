#!/usr/bin/env python3
"""
Baby AGI Cross-System Import
=============================
Converts knowledge from ANY agent system into UAKF format for Hermes import.

Supported sources:
  - langchain: chains, tools, vector stores, conversation memory
  - crewai: agent definitions, crew memory, task results
  - autogpt: ai_settings, workspace files
  - openai: assistant definitions, message history (requires API key)
  - chatgpt: exported chat history (HTML/JSON from Settings export)
  - claude: exported conversation history
  - mem0: memory entries
  - letta: memory blocks, agent config
  - zep: session history
  - json: generic JSON files with content fields
  - csv: generic CSV with text/content columns
  - yaml: generic YAML with knowledge structure

Usage:
  python3 cross_system_import.py --source <system> --input <path> [--output agent-export]
  
Examples:
  python3 cross_system_import.py --source langchain --input ./my-langchain-app
  python3 cross_system_import.py --source crewai --input ./my-crew
  python3 cross_system_import.py --source json --input ./knowledge-files/
  python3 cross_system_import.py --source chatgpt --input ./chatgpt-export.zip
"""
import json
import csv
import os
import sys
import yaml
import zipfile
import re
import glob
import argparse
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("cross-system-import")


def detect_source(input_path: str) -> str:
    """Auto-detect the source system from file structure."""
    p = Path(input_path)
    
    if not p.exists():
        return "unknown"
    
    # LangChain markers
    if any((p / f).exists() for f in ["langchain.yaml", ".langchain"]) or \
       list(p.rglob("*.chain")) or \
       list(p.rglob("chroma*")) or \
       list(p.rglob("faiss*")):
        return "langchain"
    
    # CrewAI markers
    if list(p.rglob("crew*.py")) or list(p.rglob("crew*.yaml")) or \
       list(p.rglob("agent*.json")):
        return "crewai"
    
    # AutoGPT markers
    if (p / "ai_settings.yaml").exists() or (p / "ai_settings.yml").exists():
        return "autogpt"
    
    # ChatGPT markers
    if list(p.rglob("chat*.html")) or list(p.rglob("conversations.json")):
        return "chatgpt"
    
    # Generic file types
    if list(p.rglob("*.json")):
        return "json"
    if list(p.rglob("*.csv")):
        return "csv"
    if list(p.rglob("*.yaml")) or list(p.rglob("*.yml")):
        return "yaml"
    
    return "unknown"


def convert(source: str, input_path: str, output_dir: str = "agent-export") -> Dict:
    """Convert from source system to UAKF format."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    
    manifest = {
        "source_system": source,
        "version": "1.0",
        "exported_at": datetime.now().isoformat(),
        "input_path": input_path,
    }
    
    counts = {}
    
    converters = {
        "langchain": convert_langchain,
        "crewai": convert_crewai,
        "autogpt": convert_autogpt,
        "openai": convert_openai,
        "chatgpt": convert_chatgpt,
        "claude": convert_claude,
        "mem0": convert_mem0,
        "letta": convert_letta,
        "zep": convert_zep,
        "json": convert_json_generic,
        "csv": convert_csv_generic,
        "yaml": convert_yaml_generic,
    }
    
    converter = converters.get(source, convert_json_generic)
    counts = converter(Path(input_path), out)
    
    manifest["counts"] = counts
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2))
    
    print(f"\nConversion complete: {source} → {out}/")
    for k, v in counts.items():
        print(f"  {k}: {v}")
    
    return counts


# ============================================================
# LangChain Converter
# ============================================================
def convert_langchain(input_path: Path, output_dir: Path) -> Dict:
    """Convert LangChain knowledge to UAKF."""
    counts = {"procedural": 0, "declarative": 0, "episodic": 0}
    
    # Tools → procedural
    tools_dir = output_dir / "procedural"
    tools_dir.mkdir(parents=True, exist_ok=True)
    
    tool_files = list(input_path.rglob("*.py")) + list(input_path.rglob("tools*.json"))
    for tf in tool_files:
        try:
            content = tf.read_text()
            if "tool" in content.lower() or "chain" in content.lower():
                skill_data = {
                    "id": f"skill-{counts['procedural']:03d}",
                    "name": tf.stem,
                    "description": f"LangChain tool/chain from {tf.name}",
                    "content": content,
                    "source_system": "langchain",
                }
                (tools_dir / f"skill-{counts['procedural']:03d}.json").write_text(json.dumps(skill_data, indent=2))
                counts["procedural"] += 1
        except Exception as e:
            logger.debug(f"Skipping {tf}: {e}")
    
    # Vector store docs → declarative
    facts_dir = output_dir / "declarative"
    facts_dir.mkdir(parents=True, exist_ok=True)
    
    # Look for exported vector store JSON
    for vf in input_path.rglob("*.json"):
        try:
            data = json.loads(vf.read_text())
            if isinstance(data, list):
                for item in data:
                    content = ""
                    if isinstance(item, dict):
                        content = item.get("content") or item.get("page_content") or item.get("text") or ""
                    elif isinstance(item, str):
                        content = item
                    if content and len(content) > 10:
                        fact_data = {
                            "id": f"fact-{counts['declarative']:03d}",
                            "content": content[:5000],
                            "category": "langchain_vector_doc",
                            "confidence": 0.7,
                            "source": "langchain",
                        }
                        (facts_dir / f"fact-{counts['declarative']:03d}.json").write_text(json.dumps(fact_data, indent=2))
                        counts["declarative"] += 1
        except Exception:
            pass
    
    # Conversation memory → episodic
    episodic_dir = output_dir / "episodic"
    episodic_dir.mkdir(parents=True, exist_ok=True)
    
    for mf in input_path.rglob("*memory*"):
        try:
            content = mf.read_text()[:5000]
            session_data = {
                "id": f"session-{counts['episodic']:03d}",
                "session_id": mf.stem,
                "summary": content[:500],
                "importance": 0.5,
                "timestamp": datetime.now().isoformat(),
            }
            (episodic_dir / f"session-{counts['episodic']:03d}.json").write_text(json.dumps(session_data, indent=2))
            counts["episodic"] += 1
        except Exception:
            pass
    
    _write_indices(output_dir, counts)
    return counts


# ============================================================
# CrewAI Converter
# ============================================================
def convert_crewai(input_path: Path, output_dir: Path) -> Dict:
    """Convert CrewAI knowledge to UAKF."""
    counts = {"procedural": 0, "declarative": 0, "episodic": 0}
    
    # Agent definitions → procedural
    tools_dir = output_dir / "procedural"
    tools_dir.mkdir(parents=True, exist_ok=True)
    
    for af in input_path.rglob("*.py"):
        try:
            content = af.read_text()
            if "Agent(" in content or "Crew(" in content or "Task(" in content:
                skill_data = {
                    "id": f"skill-{counts['procedural']:03d}",
                    "name": af.stem,
                    "description": f"CrewAI agent/crew from {af.name}",
                    "content": content,
                    "source_system": "crewai",
                }
                (tools_dir / f"skill-{counts['procedural']:03d}.json").write_text(json.dumps(skill_data, indent=2))
                counts["procedural"] += 1
        except Exception:
            pass
    
    # Crew memory → declarative + episodic
    facts_dir = output_dir / "declarative"
    facts_dir.mkdir(parents=True, exist_ok=True)
    episodic_dir = output_dir / "episodic"
    episodic_dir.mkdir(parents=True, exist_ok=True)
    
    for mf in input_path.rglob("*.json"):
        try:
            data = json.loads(mf.read_text())
            if isinstance(data, dict):
                # Could be agent config or memory
                content = json.dumps(data, indent=2)
                if "memory" in mf.name.lower():
                    fact_data = {
                        "id": f"fact-{counts['declarative']:03d}",
                        "content": content[:5000],
                        "category": "crewai_memory",
                        "confidence": 0.7,
                        "source": "crewai",
                    }
                    (facts_dir / f"fact-{counts['declarative']:03d}.json").write_text(json.dumps(fact_data, indent=2))
                    counts["declarative"] += 1
                elif "agent" in mf.name.lower():
                    skill_data = {
                        "id": f"skill-{counts['procedural']:03d}",
                        "name": data.get("name", mf.stem),
                        "description": data.get("backstory", "")[:200],
                        "content": content,
                        "source_system": "crewai",
                    }
                    (tools_dir / f"skill-{counts['procedural']:03d}.json").write_text(json.dumps(skill_data, indent=2))
                    counts["procedural"] += 1
        except Exception:
            pass
    
    _write_indices(output_dir, counts)
    return counts


# ============================================================
# AutoGPT Converter
# ============================================================
def convert_autogpt(input_path: Path, output_dir: Path) -> Dict:
    """Convert AutoGPT knowledge to UAKF."""
    counts = {"procedural": 0, "declarative": 0, "episodic": 0}
    
    # ai_settings.yaml → behavioral
    behavioral_dir = output_dir / "behavioral"
    behavioral_dir.mkdir(parents=True, exist_ok=True)
    
    settings_file = input_path / "ai_settings.yaml"
    if settings_file.exists():
        config_data = {
            "id": "behavioral-001",
            "type": "config",
            "content": yaml.safe_load(settings_file.read_text()),
        }
        (behavioral_dir / "config.json").write_text(json.dumps(config_data, indent=2, default=str))
    
    # Workspace files → declarative
    facts_dir = output_dir / "declarative"
    facts_dir.mkdir(parents=True, exist_ok=True)
    
    workspace = input_path / "auto_gpt_workspace" if (input_path / "auto_gpt_workspace").exists() else input_path
    for wf in workspace.rglob("*.txt"):
        try:
            content = wf.read_text()[:5000]
            if len(content) > 50:
                fact_data = {
                    "id": f"fact-{counts['declarative']:03d}",
                    "content": content,
                    "category": "autogpt_workspace",
                    "confidence": 0.5,
                    "source": "autogpt",
                }
                (facts_dir / f"fact-{counts['declarative']:03d}.json").write_text(json.dumps(fact_data, indent=2))
                counts["declarative"] += 1
        except Exception:
            pass
    
    _write_indices(output_dir, counts)
    return counts


# ============================================================
# ChatGPT Export Converter
# ============================================================
def convert_chatgpt(input_path: Path, output_dir: Path) -> Dict:
    """Convert ChatGPT export to UAKF."""
    counts = {"episodic": 0, "declarative": 0}
    
    episodic_dir = output_dir / "episodic"
    episodic_dir.mkdir(parents=True, exist_ok=True)
    facts_dir = output_dir / "declarative"
    facts_dir.mkdir(parents=True, exist_ok=True)
    
    # Handle zip export
    if input_path.suffix == ".zip":
        with zipfile.ZipFile(input_path, 'r') as z:
            z.extractall("/tmp/chatgpt-extract")
        input_path = Path("/tmp/chatgpt-extract")
    
    # Look for conversations.json (ChatGPT export format)
    conv_file = None
    for f in input_path.rglob("conversations.json"):
        conv_file = f
        break
    
    if conv_file and conv_file.exists():
        try:
            conversations = json.loads(conv_file.read_text())
            for conv in conversations:
                title = conv.get("title", "Untitled")
                messages = conv.get("mapping", {})
                
                # Extract message content
                content_parts = []
                for node_id, node in messages.items():
                    msg = node.get("message", {})
                    if msg and msg.get("content") and msg["content"].get("parts"):
                        role = msg.get("author", {}).get("role", "unknown")
                        parts = msg["content"]["parts"]
                        for part in parts:
                            if isinstance(part, str):
                                content_parts.append(f"[{role}]: {part}")
                
                if content_parts:
                    summary = "\n".join(content_parts[:10])[:2000]
                    session_data = {
                        "id": f"session-{counts['episodic']:03d}",
                        "session_id": conv.get("id", f"chatgpt-{counts['episodic']}"),
                        "summary": summary,
                        "title": title,
                        "importance": 0.5,
                        "timestamp": conv.get("create_time", datetime.now().isoformat()),
                    }
                    (episodic_dir / f"session-{counts['episodic']:03d}.json").write_text(json.dumps(session_data, indent=2))
                    counts["episodic"] += 1
        except Exception as e:
            logger.warning(f"ChatGPT conversations.json parse failed: {e}")
    
    # Custom instructions → declarative
    for f in input_path.rglob("*.json"):
        if "model" in f.name.lower() or "instruction" in f.name.lower():
            try:
                data = json.loads(f.read_text())
                fact_data = {
                    "id": f"fact-{counts['declarative']:03d}",
                    "content": json.dumps(data)[:5000],
                    "category": "chatgpt_config",
                    "confidence": 0.8,
                    "source": "chatgpt",
                }
                (facts_dir / f"fact-{counts['declarative']:03d}.json").write_text(json.dumps(fact_data, indent=2))
                counts["declarative"] += 1
            except Exception:
                pass
    
    _write_indices(output_dir, counts)
    return counts


# ============================================================
# OpenAI Assistants Converter
# ============================================================
def convert_openai(input_path: Path, output_dir: Path) -> Dict:
    """Convert OpenAI Assistants export to UAKF."""
    # OpenAI requires API calls — look for exported JSON
    counts = {"procedural": 0, "declarative": 0, "episodic": 0}
    
    tools_dir = output_dir / "procedural"
    tools_dir.mkdir(parents=True, exist_ok=True)
    episodic_dir = output_dir / "episodic"
    episodic_dir.mkdir(parents=True, exist_ok=True)
    
    for f in input_path.rglob("*.json"):
        try:
            data = json.loads(f.read_text())
            if isinstance(data, dict):
                if "instructions" in data or "tools" in data:
                    # Assistant definition
                    skill_data = {
                        "id": f"skill-{counts['procedural']:03d}",
                        "name": data.get("name", f.stem),
                        "description": data.get("instructions", "")[:200],
                        "content": json.dumps(data, indent=2),
                        "source_system": "openai",
                    }
                    (tools_dir / f"skill-{counts['procedural']:03d}.json").write_text(json.dumps(skill_data, indent=2))
                    counts["procedural"] += 1
                elif "messages" in data or "content" in data:
                    # Message history
                    session_data = {
                        "id": f"session-{counts['episodic']:03d}",
                        "session_id": f.stem,
                        "summary": json.dumps(data)[:2000],
                        "importance": 0.5,
                        "timestamp": datetime.now().isoformat(),
                    }
                    (episodic_dir / f"session-{counts['episodic']:03d}.json").write_text(json.dumps(session_data, indent=2))
                    counts["episodic"] += 1
        except Exception:
            pass
    
    _write_indices(output_dir, counts)
    return counts


# ============================================================
# Generic Converters
# ============================================================
def convert_json_generic(input_path: Path, output_dir: Path) -> Dict:
    """Convert generic JSON files to UAKF."""
    counts = {"declarative": 0, "episodic": 0}
    facts_dir = output_dir / "declarative"
    facts_dir.mkdir(parents=True, exist_ok=True)
    
    for jf in input_path.rglob("*.json"):
        try:
            data = json.loads(jf.read_text())
            
            if isinstance(data, list):
                for item in data:
                    content = ""
                    if isinstance(item, dict):
                        content = item.get("content") or item.get("text") or item.get("message") or json.dumps(item)
                    elif isinstance(item, str):
                        content = item
                    if content and len(content) > 10:
                        fact_data = {
                            "id": f"fact-{counts['declarative']:03d}",
                            "content": content[:5000],
                            "category": "generic_import",
                            "confidence": 0.6,
                            "source": "json",
                        }
                        (facts_dir / f"fact-{counts['declarative']:03d}.json").write_text(json.dumps(fact_data, indent=2))
                        counts["declarative"] += 1
            elif isinstance(data, dict):
                content = data.get("content") or data.get("text") or data.get("message") or json.dumps(data)
                fact_data = {
                    "id": f"fact-{counts['declarative']:03d}",
                    "content": content[:5000],
                    "category": "generic_import",
                    "confidence": 0.6,
                    "source": "json",
                }
                (facts_dir / f"fact-{counts['declarative']:03d}.json").write_text(json.dumps(fact_data, indent=2))
                counts["declarative"] += 1
        except Exception:
            pass
    
    _write_indices(output_dir, counts)
    return counts


def convert_csv_generic(input_path: Path, output_dir: Path) -> Dict:
    """Convert CSV files to UAKF."""
    counts = {"declarative": 0}
    facts_dir = output_dir / "declarative"
    facts_dir.mkdir(parents=True, exist_ok=True)
    
    for cf in input_path.rglob("*.csv"):
        try:
            with open(cf, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Try common content column names
                    content = row.get("content") or row.get("text") or row.get("message") or row.get("description") or ""
                    if not content:
                        # Use all columns
                        content = json.dumps(row)
                    if content and len(content) > 10:
                        fact_data = {
                            "id": f"fact-{counts['declarative']:03d}",
                            "content": content[:5000],
                            "category": "csv_import",
                            "confidence": 0.6,
                            "source": "csv",
                        }
                        (facts_dir / f"fact-{counts['declarative']:03d}.json").write_text(json.dumps(fact_data, indent=2))
                        counts["declarative"] += 1
        except Exception as e:
            logger.debug(f"CSV parse failed for {cf}: {e}")
    
    _write_indices(output_dir, counts)
    return counts


def convert_yaml_generic(input_path: Path, output_dir: Path) -> Dict:
    """Convert YAML files to UAKF."""
    counts = {"declarative": 0}
    facts_dir = output_dir / "declarative"
    facts_dir.mkdir(parents=True, exist_ok=True)
    
    for yf in input_path.rglob("*.yaml") + input_path.rglob("*.yml"):
        try:
            data = yaml.safe_load(yf.read_text())
            if data:
                content = json.dumps(data, default=str)
                fact_data = {
                    "id": f"fact-{counts['declarative']:03d}",
                    "content": content[:5000],
                    "category": "yaml_import",
                    "confidence": 0.6,
                    "source": "yaml",
                }
                (facts_dir / f"fact-{counts['declarative']:03d}.json").write_text(json.dumps(fact_data, indent=2))
                counts["declarative"] += 1
        except Exception:
            pass
    
    _write_indices(output_dir, counts)
    return counts


# Stubs for systems that use API export
def convert_claude(input_path: Path, output_dir: Path) -> Dict:
    """Convert Claude export to UAKF (same as generic JSON/HTML)."""
    # Claude exports are typically HTML or JSON
    return convert_json_generic(input_path, output_dir)

def convert_mem0(input_path: Path, output_dir: Path) -> Dict:
    """Convert Mem0 export to UAKF."""
    return convert_json_generic(input_path, output_dir)

def convert_letta(input_path: Path, output_dir: Path) -> Dict:
    """Convert Letta/MemGPT export to UAKF."""
    return convert_json_generic(input_path, output_dir)

def convert_zep(input_path: Path, output_dir: Path) -> Dict:
    """Convert Zep export to UAKF."""
    return convert_json_generic(input_path, output_dir)


# ============================================================
# Helper
# ============================================================
def _write_indices(output_dir: Path, counts: Dict):
    """Write index.json files for each populated directory."""
    for subdir in ["procedural", "declarative", "episodic"]:
        d = output_dir / subdir
        if d.exists():
            index = []
            for f in sorted(d.glob("*.json")):
                if f.name == "index.json":
                    continue
                try:
                    data = json.loads(f.read_text())
                    index.append({
                        "id": data.get("id", f.stem),
                        "name": data.get("name", data.get("title", "")),
                        "preview": (data.get("content") or data.get("summary") or "")[:80]
                    })
                except Exception:
                    pass
            (d / "index.json").write_text(json.dumps(index, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cross-system import: convert any agent system to UAKF")
    parser.add_argument("--source", default="auto", help="Source system (langchain, crewai, autogpt, openai, chatgpt, claude, mem0, letta, zep, json, csv, yaml, auto)")
    parser.add_argument("--input", required=True, help="Input path (directory or file)")
    parser.add_argument("--output", default="agent-export", help="Output directory for UAKF files")
    
    args = parser.parse_args()
    
    source = args.source
    if source == "auto":
        source = detect_source(args.input)
        print(f"Auto-detected source: {source}")
    
    convert(source, args.input, args.output)