-- Baby AGI Schema Extension for Mnemosyne
-- Adds: reflections, calibration, outcomes, skill tracking, tool registry
-- Extends: existing episodic_memory and working_memory with activation scoring

-- ============================================================
-- REFLECTIONS (Reflexion engine — failure lessons)
-- ============================================================
CREATE TABLE IF NOT EXISTS baby_agi_reflections (
    id TEXT PRIMARY KEY,
    task_description TEXT NOT NULL,
    what_went_wrong TEXT NOT NULL,
    what_to_try_next TEXT NOT NULL,
    retrieval_cues TEXT,  -- JSON array of keywords
    created TEXT NOT NULL,
    times_retrieved INTEGER DEFAULT 0,
    last_retrieved TEXT,
    session_id TEXT,
    importance REAL DEFAULT 0.5,
    embedding BLOB  -- embedded on retrieval_cues + task_description
);

CREATE INDEX IF NOT EXISTS idx_reflections_created ON baby_agi_reflections(created);
CREATE INDEX IF NOT EXISTS idx_reflections_last_retrieved ON baby_agi_reflections(last_retrieved);

-- FTS for reflections
CREATE VIRTUAL TABLE IF NOT EXISTS fts_reflections USING fts5(
    task_description,
    what_went_wrong,
    what_to_try_next,
    retrieval_cues
);

-- ============================================================
-- OUTCOMES (RPE learning — expected vs actual)
-- ============================================================
CREATE TABLE IF NOT EXISTS baby_agi_outcomes (
    id TEXT PRIMARY KEY,
    task_type TEXT NOT NULL,
    task_description TEXT,
    action_taken TEXT,
    expected_outcome TEXT,
    actual_outcome TEXT,
    success INTEGER,  -- 1 = success, 0 = failure, -1 = partial
    rpe REAL,  -- reward prediction error: actual - expected
    confidence_at_time REAL,
    model_used TEXT,
    cost_usd REAL,
    duration_seconds REAL,
    session_id TEXT,
    created TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_outcomes_task_type ON baby_agi_outcomes(task_type);
CREATE INDEX IF NOT EXISTS idx_outcomes_created ON baby_agi_outcomes(created);
CREATE INDEX IF NOT EXISTS idx_outcomes_success ON baby_agi_outcomes(success);

-- ============================================================
-- CALIBRATION (confidence thresholds per task type)
-- ============================================================
CREATE TABLE IF NOT EXISTS baby_agi_calibration (
    task_type TEXT PRIMARY KEY,
    total_executions INTEGER DEFAULT 0,
    success_count INTEGER DEFAULT 0,
    avg_confidence REAL DEFAULT 0.5,
    actual_success_rate REAL DEFAULT 0.5,
    calibration_offset REAL DEFAULT 0.0,  -- adjustment factor
    auto_execute_threshold REAL DEFAULT 0.8,  -- confidence needed to auto-execute
    ask_human_threshold REAL DEFAULT 0.5,  -- confidence below which to ask human
    last_updated TEXT
);

-- ============================================================
-- SKILL TRACKING (success rates, staleness, auto-compilation)
-- ============================================================
CREATE TABLE IF NOT EXISTS baby_agi_skills (
    skill_name TEXT PRIMARY KEY,
    trigger_description TEXT,  -- what tasks this skill handles
    times_executed INTEGER DEFAULT 0,
    success_count INTEGER DEFAULT 0,
    failure_count INTEGER DEFAULT 0,
    last_executed TEXT,
    first_compiled TEXT,
    auto_compiled INTEGER DEFAULT 0,  -- 1 if auto-compiled, 0 if manual
    staleness_flag INTEGER DEFAULT 0,  -- 1 if stale (>90 days unused or <50% success)
    embedding BLOB  -- embedded on trigger_description for skill matching
);

CREATE INDEX IF NOT EXISTS idx_skills_last_executed ON baby_agi_skills(last_executed);
CREATE INDEX IF NOT EXISTS idx_skills_staleness ON baby_agi_skills(staleness_flag);

-- ============================================================
-- TOOL REGISTRY (discovered, built, adapted tools)
-- ============================================================
CREATE TABLE IF NOT EXISTS baby_agi_tools (
    tool_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL,  -- 'script', 'skill', 'package', 'mcp_server', 'api'
    source TEXT NOT NULL,  -- 'self_built', 'community', 'adapted'
    trigger TEXT,  -- what tasks this tool handles
    capabilities TEXT,  -- JSON array of capability tags
    dependencies TEXT,  -- JSON array of dependencies
    install_date TEXT NOT NULL,
    last_used TEXT,
    success_rate REAL DEFAULT 0.5,
    times_used INTEGER DEFAULT 0,
    self_built_from TEXT,  -- description of what manual workaround it replaced
    embedding BLOB  -- embedded on trigger + capabilities for discovery
);

CREATE INDEX IF NOT EXISTS idx_tools_last_used ON baby_agi_tools(last_used);
CREATE INDEX IF NOT EXISTS idx_tools_type ON baby_agi_tools(type);

-- ============================================================
-- ACTIVATION LOG (track memory access for ACT-R scoring)
-- ============================================================
CREATE TABLE IF NOT EXISTS baby_agi_activation_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    memory_type TEXT NOT NULL,  -- 'working', 'episodic', 'reflection', 'skill', 'tool'
    memory_id TEXT NOT NULL,
    accessed_at TEXT NOT NULL,
    context TEXT  -- what task triggered the access
);

CREATE INDEX IF NOT EXISTS idx_activation_memory ON baby_agi_activation_log(memory_type, memory_id);
CREATE INDEX IF NOT EXISTS idx_activation_accessed ON baby_agi_activation_log(accessed_at);

-- ============================================================
-- CONSOLIDATION LOG (nightly sleep-learning runs)
-- ============================================================
CREATE TABLE IF NOT EXISTS baby_agi_consolidation_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_date TEXT NOT NULL,
    facts_extracted INTEGER DEFAULT 0,
    reflections_stored INTEGER DEFAULT 0,
    skills_compiled INTEGER DEFAULT 0,
    memories_pruned INTEGER DEFAULT 0,
    memories_promoted INTEGER DEFAULT 0,
    calibration_updated INTEGER DEFAULT 0,
    growth_report TEXT,
    created TEXT NOT NULL
);

-- ============================================================
-- RETRIEVAL WEIGHTS (learned per-user weight vector)
-- ============================================================
CREATE TABLE IF NOT EXISTS baby_agi_retrieval_weights (
    id INTEGER PRIMARY KEY DEFAULT 1,
    w_semantic REAL DEFAULT 0.4,
    w_recency REAL DEFAULT 0.2,
    w_frequency REAL DEFAULT 0.2,
    w_importance REAL DEFAULT 0.2,
    last_updated TEXT
);

INSERT OR IGNORE INTO baby_agi_retrieval_weights (id, last_updated) 
VALUES (1, datetime('now'));