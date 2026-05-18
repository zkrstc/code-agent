from pathlib import Path

import pytest

from code_agent.diff_editor import PatchOperation, apply_operations, restore_snapshot


def test_apply_operations_replace_lines(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    source_file = workspace / "sample.py"
    source_file.write_text("a\nb\nc\n", encoding="utf-8")

    operations = [
        PatchOperation(
            file_path="sample.py",
            start_line=2,
            end_line=2,
            new_text="B\n",
        )
    ]

    results, snapshot_path = apply_operations(
        workspace_root=workspace,
        operations=operations,
        snapshot_dir=workspace / ".code-agent" / "snapshots",
    )

    assert len(results) == 1
    assert source_file.read_text(encoding="utf-8") == "a\nB\nc\n"

    restored_files = restore_snapshot(workspace, snapshot_path)
    assert restored_files == ["sample.py"]
    assert source_file.read_text(encoding="utf-8") == "a\nb\nc\n"


def test_apply_operations_insert_new_file(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    operations = [
        PatchOperation(
            file_path="new_file.py",
            start_line=1,
            end_line=0,
            new_text="print('hello')\n",
        )
    ]

    apply_operations(
        workspace_root=workspace,
        operations=operations,
        snapshot_dir=workspace / ".code-agent" / "snapshots",
    )

    assert (workspace / "new_file.py").read_text(encoding="utf-8") == "print('hello')\n"


def test_apply_operations_rejects_escape_path(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()

    operations = [
        PatchOperation(
            file_path="../outside.py",
            start_line=1,
            end_line=0,
            new_text="print('x')\n",
        )
    ]

    with pytest.raises(ValueError, match="Unsafe path"):
        apply_operations(
            workspace_root=workspace,
            operations=operations,
            snapshot_dir=workspace / ".code-agent" / "snapshots",
        )
