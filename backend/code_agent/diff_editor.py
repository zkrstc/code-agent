from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
import json


@dataclass(frozen=True)
class PatchOperation:
    file_path: str
    start_line: int
    end_line: int
    new_text: str


@dataclass(frozen=True)
class ApplyResult:
    file_path: str
    before_line_count: int
    after_line_count: int


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _to_safe_abs_path(workspace_root: Path, relative_path: str) -> Path:
    abs_path = (workspace_root / relative_path).resolve()
    if not _is_relative_to(abs_path, workspace_root):
        raise ValueError(f"Unsafe path outside workspace: {relative_path}")
    return abs_path


def _as_line_list(text: str) -> list[str]:
    if not text:
        return []
    return text.splitlines(keepends=True)


def load_operations(raw_operations: list[dict]) -> list[PatchOperation]:
    operations: list[PatchOperation] = []
    for item in raw_operations:
        operation = PatchOperation(
            file_path=str(item["file_path"]),
            start_line=int(item["start_line"]),
            end_line=int(item["end_line"]),
            new_text=str(item.get("new_text", "")),
        )
        if operation.start_line < 0:
            raise ValueError("start_line must be >= 0")
        if operation.end_line < -1:
            raise ValueError("end_line must be >= -1")
        if operation.end_line != -1 and operation.start_line > operation.end_line + 1:
            raise ValueError("start_line must be <= end_line + 1")
        operations.append(operation)
    return operations


def apply_operations(
    workspace_root: Path,
    operations: list[PatchOperation],
    snapshot_dir: Path,
) -> tuple[list[ApplyResult], Path]:
    snapshot_dir.mkdir(parents=True, exist_ok=True)

    original_contents: dict[str, str] = {}
    results: list[ApplyResult] = []

    for operation in operations:
        abs_path = _to_safe_abs_path(workspace_root, operation.file_path)
        abs_path.parent.mkdir(parents=True, exist_ok=True)

        old_text = abs_path.read_text(encoding="utf-8") if abs_path.exists() else ""
        if operation.file_path not in original_contents:
            original_contents[operation.file_path] = old_text

        old_lines = _as_line_list(old_text)
        
        # Robustly handle line indices - cap them to valid range
        # start_line=1 -> start_index=0
        # end_line=0   -> end_index=0 (insert at start)
        # end_line=-1  -> end_index=len(old_lines) (replace until end)
        start_index = max(0, min(operation.start_line - 1, len(old_lines)))
        
        if operation.end_line == -1:
            end_index = len(old_lines)
        else:
            end_index = max(0, min(operation.end_line, len(old_lines)))
        
        # Ensure start <= end for valid slice
        if start_index > end_index:
            end_index = start_index

        replacement_lines = _as_line_list(operation.new_text)
        new_lines = old_lines[:start_index] + replacement_lines + old_lines[end_index:]
        new_text = "".join(new_lines)
        abs_path.write_text(new_text, encoding="utf-8")

        results.append(
            ApplyResult(
                file_path=operation.file_path,
                before_line_count=len(old_lines),
                after_line_count=len(new_lines),
            )
        )

    now_utc = datetime.now(timezone.utc)
    timestamp = now_utc.strftime("%Y%m%d-%H%M%S")
    snapshot_path = snapshot_dir / f"snapshot-{timestamp}.json"
    snapshot_path.write_text(
        json.dumps(
            {
                "created_at_utc": now_utc.isoformat(),
                "files": original_contents,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    return results, snapshot_path


def restore_snapshot(workspace_root: Path, snapshot_path: Path) -> list[str]:
    data = json.loads(snapshot_path.read_text(encoding="utf-8"))
    restored_files: list[str] = []
    for relative_path, old_text in data.get("files", {}).items():
        abs_path = _to_safe_abs_path(workspace_root, relative_path)
        abs_path.parent.mkdir(parents=True, exist_ok=True)
        abs_path.write_text(old_text, encoding="utf-8")
        restored_files.append(relative_path)
    return restored_files
