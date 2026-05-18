from __future__ import annotations

from flask import Flask, Response, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
from pathlib import Path
import os

from code_agent import CodeAgentWorkflow, load_settings
from code_agent.sse import format_sse


load_dotenv()

app = Flask(__name__)
CORS(app)
settings = load_settings()
workflow = CodeAgentWorkflow(settings)


def _to_bool(value: object, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"1", "true", "yes", "y", "on"}:
            return True
        if normalized in {"0", "false", "no", "n", "off"}:
            return False
    return default


@app.get("/api/health")
def health() -> Response:
    return jsonify({"status": "ok"})


@app.post("/api/index")
def rebuild_index() -> Response:
    chunk_count = workflow.index.rebuild()
    return jsonify({"chunk_count": chunk_count})


@app.post("/api/workflow/stream")
def run_workflow_stream() -> Response:
    payload = request.get_json(silent=True) or {}
    task = str(payload.get("task", "")).strip()
    reindex = _to_bool(payload.get("reindex", True), default=True)
    allow_shell = _to_bool(payload.get("allow_shell", False), default=False)
    api_key = str(payload.get("api_key", "")).strip()

    print(f"Received workflow request: task='{task}', allow_shell={allow_shell}")

    if not task:
        return jsonify({"error": "task is required"}), 400

    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key

    workspace_root_path = payload.get("workspace_root")
    if workspace_root_path:
        new_root = Path(workspace_root_path).resolve()
        if new_root.exists():
            print(f"Switching workspace_root to: {new_root}")
            workflow.update_workspace(new_root)

    def event_stream():
        for event in workflow.run(task=task, reindex=reindex, allow_shell=allow_shell):
            event_name = str(event.pop("event", "message"))
            yield format_sse(event_name, event)

    return Response(event_stream(), mimetype="text/event-stream")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True, use_reloader=False)
