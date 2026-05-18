# Code-Agent (LangChain + RAG + Diff Patch + Test Loop)

This repository is a runnable starter for an automated code generation workflow inspired by Cursor/Aider style systems.

## Features in this MVP

- Agentic workflow orchestrator with planning, apply, test, and repair stages.
- Repository-aware retrieval with AST-based chunking for Python files.
- Optional ChromaDB indexing (falls back to lexical retrieval if Chroma is unavailable).
- Diff-style line-range patch application with snapshot rollback support.
- Self-healing test loop (generate -> run pytest -> feed errors -> retry).
- Flask SSE endpoint for streaming workflow events.

## Project Structure

- backend/app.py: Flask app and API endpoints.
- backend/code_agent/workflow.py: Core workflow orchestration.
- backend/code_agent/rag.py: Code indexing and retrieval.
- backend/code_agent/diff_editor.py: Line-range patch engine + rollback snapshots.
- backend/code_agent/testing_loop.py: Guarded pytest execution.
- frontend/index.html: Minimal web console for streaming events.

## Quick Start (Conda)

1. Create conda environment:

```bash
conda create -n code-agent python=3.11 -y
```

2. Activate environment:

```bash
conda activate code-agent
```

3. Install ChromaDB from conda-forge:

```bash
conda install -c conda-forge chromadb -y
```

4. Install remaining dependencies:

```bash
pip install -r requirements.txt
```

5. Copy environment template and fill in key:

```bash
copy .env.example .env
```

6. Set `OPENAI_API_KEY` in `.env`.
7. Start backend:

```bash
python backend/app.py
```

8. Open `frontend/index.html` in browser.

Detailed architecture and workflow guide:

- `docs/WORKFLOW_ARCHITECTURE_CN.md`
- `docs/TRAVEL_WEBSITE_WORKFLOW_CN.md`

## API

- `GET /api/health`
- `POST /api/index`
- `POST /api/workflow/stream` (SSE response)

Request example:

```json
{
  "task": "Add a Fibonacci utility with tests",
  "reindex": true
}
```

## Important Notes

- Patch operations use line ranges, so retrieval and planning quality directly impact edit precision.
- Only pytest commands are allowed in the test loop for safety.
- Rollback snapshot files are written under `.code-agent/snapshots/`.
- This starter intentionally focuses on backend architecture first; Vue/xterm integration can be added next.
