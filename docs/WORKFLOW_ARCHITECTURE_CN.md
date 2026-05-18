# Code-Agent Full Workflow Architecture

This document explains the complete end-to-end workflow of the current Code-Agent implementation, including architecture, execution stages, key algorithms, safety model, and startup process.

## 1. System Goal

Code-Agent is an automated repository assistant that turns a user task into controlled code changes, then validates those changes through tests.

Core idea:

1. Understand task in repository context (RAG for code).
2. Generate minimal patch operations (line-range diff model).
3. Apply changes safely with rollback snapshot.
4. Run tests and repair automatically when failing.
5. Stream every stage to frontend via SSE.

## 2. High-Level Architecture

### 2.1 Main Components

- API layer: receives requests and streams events.
- Workflow orchestrator: drives planning, patching, testing, and repair loop.
- Retrieval layer (RAG): indexes repository chunks and returns relevant code context.
- Patch engine: applies line-based operations and stores rollback snapshots.
- Test runner: runs guarded pytest commands and captures errors.
- UI console: displays workflow stream in near real-time.

### 2.2 File-to-Responsibility Map

- `backend/app.py`
  - Flask entrypoint.
  - Routes: `/api/health`, `/api/index`, `/api/workflow/stream`.

- `backend/code_agent/config.py`
  - Loads environment configuration.
  - Defines workspace path, model, test defaults, loop limits.

- `backend/code_agent/workflow.py`
  - Core orchestrator.
  - Emits lifecycle events: `status`, `index`, `retrieve`, `plan`, `apply`, `test`, `repair`, `done`.
  - Implements tool-calling planning + fallback JSON planning.

- `backend/code_agent/rag.py`
  - Builds and queries code index.
  - AST chunking for Python, window chunking fallback for other files.
  - Uses ChromaDB if available, otherwise lexical retrieval.

- `backend/code_agent/diff_editor.py`
  - Validates patch operations.
  - Applies line-range replacements.
  - Writes snapshot for rollback.

- `backend/code_agent/testing_loop.py`
  - Runs only allowed test commands (pytest family).
  - Captures stdout/stderr and execution metadata.

- `backend/code_agent/sse.py`
  - Formats Server-Sent Events payload.

- `frontend/index.html`
  - Minimal UI for triggering workflow.
  - Streams and renders event logs.

- `backend/tests/test_diff_editor.py`
  - Core safety tests for patch engine and snapshot restore.

## 3. Detailed End-to-End Execution Flow

### Stage 0. Request Inbound

1. Frontend sends POST to `/api/workflow/stream` with:
   - `task`: natural language coding request.
   - `reindex`: whether to rebuild index.
2. API validates input and starts generator response (`text/event-stream`).

### Stage 1. Index Build (optional)

1. Orchestrator calls `index.rebuild()` when needed.
2. Repository scan filters files:
   - allowed suffixes: `.py`, `.ts`, `.tsx`, `.js`, `.jsx`, `.vue`, `.md`.
   - skips large files and folders like `.git`, `.code-agent`, `node_modules`.
3. Chunks are generated and saved in memory.
4. If ChromaDB is present, chunks are also persisted into Chroma collection.

### Stage 2. Retrieval (RAG for Code)

1. Query expansion is applied:
   - original query.
   - query + `implementation`.
   - query + `tests`.
2. Retrieval path:
   - Chroma available: semantic vector query.
   - Chroma unavailable: lexical overlap scoring.
3. Top chunks are transformed into compact context text.
4. Workflow emits `retrieve` event with file/line hints.

### Stage 3. Planning (Agentic)

Planner can run in two modes:

1. Tool-calling mode (primary)
   - Model can call tools:
     - `read_file_excerpt`
     - `search_codebase`
     - `submit_patch_plan`
   - It can inspect code and finally submit structured patch plan.

2. JSON fallback mode
   - If tool-calling fails, model returns strict JSON directly.

Plan schema:

- `analysis`: short reasoning.
- `operations`: list of patch ops with `file_path`, `start_line`, `end_line`, `new_text`.
- `test_commands`: commands to validate change.

### Stage 4. Patch Apply

1. Operations are parsed and validated.
2. Each path is converted to absolute path under workspace root.
3. Path traversal is blocked (`../outside.py` style).
4. Target line ranges are validated before write.
5. Changes are applied as line replacements (not whole-file overwrite).
6. Original content is saved to a snapshot file under `.code-agent/snapshots/`.

### Stage 5. Test and Self-Healing Loop

1. Test commands execute via subprocess.
2. Only pytest commands are accepted for safety.
3. On failure:
   - stdout/stderr are compressed into repair context.
   - planner retries with error-aware prompt.
4. Loop stops when:
   - tests pass, or
   - max retry rounds reached.

### Stage 6. Completion

Workflow emits `done` with:

- `success`: true/false.
- `snapshot`: latest snapshot path for potential rollback.

## 4. Core Concepts Explained

## 4.1 What is AST Chunking

AST (Abstract Syntax Tree) parses source code into structured nodes.

In this project:

- Python files are parsed with `ast.parse`.
- Top-level classes/functions become chunks.
- Each chunk includes `file_path`, line range, symbol name, and content.

Why this matters:

- Better semantic boundaries than fixed character windows.
- Retrieval returns self-contained code units.
- Improves planning precision for line-range patching.

## 4.2 What is Snapshot Rollback

Before patching, old file content is recorded into JSON snapshot:

- timestamp
- map of changed files and previous content

If a change is wrong, rollback restores all files exactly from snapshot.

Benefits:

- Safe experimentation.
- Fast undo for broken attempts.
- Auditable change trail.

## 4.3 How RAG Retrieval Works Here

RAG in this project is repository-grounded retrieval:

1. Index repository into chunks.
2. Retrieve top relevant chunks by semantic or lexical match.
3. Inject context into planner prompt.
4. Planner generates file-targeted patch ops.

This reduces hallucination and improves repository awareness.

## 5. Safety Model

Current safeguards:

1. Path sandbox: patches cannot escape workspace root.
2. Line-range validation: out-of-range edits are rejected.
3. Test command allowlist: only pytest family commands execute.
4. Snapshot rollback: recover from bad edits.
5. Event transparency: every stage is streamed and observable.

## 6. Startup Process (Conda + ChromaDB)

Use this process (no virtualenv):

1. Create environment (first time only):

```powershell
conda create -n code-agent python=3.11 -y
```

2. Activate environment:

```powershell
conda activate code-agent
```

3. Install ChromaDB from conda-forge:

```powershell
conda install -c conda-forge chromadb -y
```

4. Install the rest of Python dependencies:

```powershell
pip install -r requirements.txt
```

5. Configure runtime env:

```powershell
copy .env.example .env
```

Then set `OPENAI_API_KEY` in `.env`.

6. Start backend:

```powershell
python backend/app.py
```

7. Use frontend:

- Open `frontend/index.html` in browser.
- Submit task and watch stream logs.

8. Optional: force rebuild index through API:

```powershell
curl -X POST http://127.0.0.1:8000/api/index
```

## 7. Runtime Data and Paths

- Index state root: `.code-agent/`
- Chroma persistence path: `.code-agent/chroma/`
- Snapshots path: `.code-agent/snapshots/`

## 8. Typical Failure Cases and Fixes

1. No patch generated
   - Check `OPENAI_API_KEY` and model access.

2. Patch line out of range
   - Retrieval chunk may be stale; rerun with `reindex=true`.

3. Tests always blocked
   - Ensure command is pytest-compatible (`pytest ...` or `python -m pytest ...`).

4. Chroma not used
   - Verify `import chromadb` works inside active conda env.
   - Rebuild index after install.

## 9. Suggested Next Improvements

1. Add explicit rollback API endpoint for one-click restore.
2. Add Git commit per successful attempt.
3. Add symbol graph retrieval (call graph / import graph).
4. Add reranker for better top-k context quality.
5. Add execution budget controls (max changed files, max changed lines).
