---
name: tool-discovery
description: Baby AGI Tool Discovery — when the agent encounters a task it can't do, it searches for existing tools, attempts to self-build one, or adapts an existing tool. Auto-registers discovered tools in the baby_agi_tools registry.
metadata:
  origin: baby-agi
---

# Tool Discovery

When you encounter a task that no existing skill or tool can handle, follow this discovery pipeline:

## Step 1: Check Existing Tools

```
1. Call skills_list() to check if a matching skill exists
2. Call baby_agi_recall with "tool for <task description>" to search the tool registry
3. If found → use it. Done.
```

## Step 2: Self-Build (Preferred)

If no tool exists, attempt to solve the task manually using existing tools:
```
1. Break the task into steps
2. Use browser_navigate, terminal, web_search, read_file, write_file to solve it
3. If you succeed → compile the solution into a reusable script:
   - Write the script to ~/.hermes/plugins/baby-agi-memory/scripts/<task_name>.py
   - Register it: call baby_agi_register_tool
4. If you fail → move to Step 3
```

## Step 3: Community Search

If self-build fails, search for existing community tools:
```
1. web_search: "github <task keywords> tool python"
2. web_search: "pypi <task keywords> library"
3. web_search: "hermes skill <task keywords>"
4. web_search: "npm <task keywords> package"
5. Evaluate candidates:
   - Is it maintained? (recent commits)
   - Does it fit our architecture? (Python, CLI, API-based)
   - Does it have good docs?
6. If found → install (pip install / gh clone / hermes skills install)
7. Register in tool registry: call baby_agi_register_tool
```

## Step 4: Adapt

If a tool exists but doesn't quite fit:
```
1. Read the existing tool's source
2. Identify what needs to change
3. Create a modified version in scripts/
4. Register as an adapted tool: call baby_agi_register_tool with source="adapted"
```

## Step 5: Ask User

If all else fails:
```
1. Explain what you tried
2. Explain what failed
3. Ask the user for guidance or alternative approaches
```

## Registration

Every discovered/built/adapted tool gets registered:
```python
baby_agi_register_tool(
    name="instagram_reel_download",
    tool_type="script",  # script, skill, package, mcp_server, api
    source="self_built",  # self_built, community, adapted
    trigger="User asks to download Instagram reel/video",
    capabilities=["download", "extract_audio", "transcribe"],
    dependencies=["curl", "ffmpeg", "whisper"],
    self_built_from="Manual workaround using embed page method"
)
```

## Discovery Principles

1. **Self-build first** — if you can solve it with existing tools, compile the solution. No external dependencies.
2. **Community second** — only search externally if self-build fails. Avoid adding dependencies.
3. **Adapt third** — modify existing tools rather than building from scratch.
4. **Always register** — every tool gets recorded so the agent doesn't need to rediscover it.
5. **Track success rate** — tools that fail repeatedly get flagged for review.