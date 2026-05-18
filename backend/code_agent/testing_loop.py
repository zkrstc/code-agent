from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import shlex
import subprocess
import time


@dataclass(frozen=True)
class TestRunResult:
    command: str
    exit_code: int
    duration_seconds: float
    stdout: str
    stderr: str


def _is_allowed_test_command(command: str) -> bool:
    # Allow commands that involve pytest
    if "pytest" not in command:
        return False
    # Disallow dangerous shell features like piping or redirection
    if ">" in command or "|" in command or ";" in command:
        return False
    return True


def run_tests(commands: list[str], cwd: Path, timeout_seconds: int) -> list[TestRunResult]:
    results: list[TestRunResult] = []

    for command in commands:
        if not _is_allowed_test_command(command):
            results.append(
                TestRunResult(
                    command=command,
                    exit_code=2,
                    duration_seconds=0.0,
                    stdout="",
                    stderr="Blocked command. Only pytest commands are allowed.",
                )
            )
            continue

        started_at = time.perf_counter()
        completed = subprocess.run(
            command,
            cwd=str(cwd),
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
        duration = time.perf_counter() - started_at

        results.append(
            TestRunResult(
                command=command,
                exit_code=completed.returncode,
                duration_seconds=duration,
                stdout=completed.stdout,
                stderr=completed.stderr,
            )
        )

    return results
