from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import os


def _read_int_env(name: str, default: int) -> int:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default
    try:
        return int(raw_value)
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    workspace_root: Path
    state_dir: Path
    chroma_dir: Path
    model: str
    default_test_command: str
    api_base: Optional[str]
    max_repair_rounds: int
    max_test_seconds: int
    llm_timeout_seconds: int


def load_settings() -> Settings:
    workspace_root = Path(os.getenv("CODE_AGENT_WORKSPACE", ".")).resolve()
    state_dir = workspace_root / ".code-agent"
    chroma_dir = state_dir / "chroma"

    return Settings(
        workspace_root=workspace_root,
        state_dir=state_dir,
        chroma_dir=chroma_dir,
        model=os.getenv("CODE_AGENT_MODEL", "gpt-4o-mini"),
        default_test_command=os.getenv("CODE_AGENT_DEFAULT_TEST", "pytest -q"),
        api_base=os.getenv("CODE_AGENT_BASE_URL"),
        max_repair_rounds=_read_int_env("CODE_AGENT_MAX_REPAIR_ROUNDS", 2),
        max_test_seconds=_read_int_env("CODE_AGENT_MAX_TEST_SECONDS", 180),
        llm_timeout_seconds=_read_int_env("CODE_AGENT_LLM_TIMEOUT", 300),
    )
