from pathlib import Path

from code_agent.config import Settings
from code_agent.workflow import CodeAgentWorkflow


def _make_settings(workspace_root: Path) -> Settings:
    state_dir = workspace_root / ".code-agent"
    return Settings(
        workspace_root=workspace_root,
        state_dir=state_dir,
        chroma_dir=state_dir / "chroma",
        model="gpt-4o-mini",
        default_test_command="pytest -q",
        max_repair_rounds=2,
        max_test_seconds=120,
    )


def test_scaffold_plan_generated_without_openai_key(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    workflow = CodeAgentWorkflow(_make_settings(tmp_path))

    plan = workflow._build_plan(
        task="请开发一个旅游网站，包含前后端和测试",
        context_text="",
        latest_error="",
        attempt=0,
    )

    assert len(plan.operations) >= 5
    file_paths = [str(item["file_path"]) for item in plan.operations]

    assert any(path.endswith("/backend/app.py") for path in file_paths)
    assert any(path.endswith("/frontend/index.html") for path in file_paths)
    assert any(path.endswith("/backend/tests/test_api.py") for path in file_paths)
    assert plan.test_commands[0].startswith("pytest -q")
