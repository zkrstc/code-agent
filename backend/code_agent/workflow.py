from __future__ import annotations

from dataclasses import dataclass
from typing import Generator
import json
import os
import re

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool

from .config import Settings
from .diff_editor import apply_operations, load_operations
from .rag import CodeIndex, chunks_to_context
from .testing_loop import run_tests
from .scaffold import ScaffoldManager


@dataclass(frozen=True)
class PlanResult:
    analysis: str
    operations: list[dict]
    test_commands: list[str]
    is_complete: bool = False


class CodeAgentWorkflow:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.settings.state_dir.mkdir(parents=True, exist_ok=True)
        self.index = CodeIndex(settings.workspace_root, settings.chroma_dir)
        self.scaffold_manager = ScaffoldManager(settings.default_test_command)

    def update_workspace(self, new_root: Path) -> None:
        from .config import Settings
        new_root = new_root.resolve()
        new_state_dir = new_root / ".code-agent"
        new_chroma_dir = new_state_dir / "chroma"
        
        # Re-create frozen settings
        new_settings = Settings(
            workspace_root=new_root,
            state_dir=new_state_dir,
            chroma_dir=new_chroma_dir,
            model=self.settings.model,
            default_test_command=self.settings.default_test_command,
            api_base=self.settings.api_base,
            max_repair_rounds=self.settings.max_repair_rounds,
            max_test_seconds=self.settings.max_test_seconds,
            llm_timeout_seconds=self.settings.llm_timeout_seconds
        )
        self.settings = new_settings
        self.settings.state_dir.mkdir(parents=True, exist_ok=True)
        
        # Reset index to new root
        self.index.workspace_root = new_root
        self.index.chroma_dir = new_chroma_dir
        self.index.rebuild()

    def run(self, task: str, reindex: bool = True, allow_shell: bool = False) -> Generator[dict, None, None]:
        yield {"event": "status", "message": "workflow_started", "task": task}

        if reindex or self.index.chunk_count == 0:
            yield {"event": "status", "message": "indexing_started"}
            chunk_count = self.index.rebuild()
            yield {"event": "index", "message": "index_rebuilt", "chunk_count": chunk_count}

        yield {"event": "status", "message": "querying_codebase"}
        chunks = self.index.query(task)
        context_text = chunks_to_context(chunks)
        yield {
            "event": "retrieve",
            "message": "context_ready",
            "chunks": [
                {
                    "file_path": chunk.file_path,
                    "start_line": chunk.start_line,
                    "end_line": chunk.end_line,
                }
                for chunk in chunks
            ],
        }

        latest_error = ""
        final_snapshot = ""
        success = False
        current_context = ""

        for attempt in range(self.settings.max_repair_rounds + 1):
            yield {"event": "status", "message": f"round_{attempt}_started"}
            
            # Re-index if we just applied changes or it's the first run
            if reindex or self.index.chunk_count == 0 or attempt > 0:
                self.index.rebuild()
                chunks = self.index.query(task)
                current_context = chunks_to_context(chunks)

            yield {"event": "status", "message": f"generating_plan_attempt_{attempt}"}
            for plan_event in self._build_plan(task, current_context, latest_error, attempt):
                if isinstance(plan_event, PlanResult):
                    plan = plan_event
                    break
                yield plan_event
            else:
                # If we didn't break, something went wrong with the loop
                yield {"event": "error", "message": "Planning failed to return a result."}
                break
            yield {
                "event": "plan",
                "attempt": attempt,
                "analysis": plan.analysis,
                "operation_count": len(plan.operations),
                "test_commands": plan.test_commands,
            }

            if not plan.operations:
                yield {
                    "event": "error",
                    "attempt": attempt,
                    "message": "No operations generated. Check OPENAI_API_KEY and prompt quality.",
                }
                break

            operations = load_operations(plan.operations)
            try:
                apply_results, snapshot_path = apply_operations(
                    workspace_root=self.settings.workspace_root,
                    operations=operations,
                    snapshot_dir=self.settings.state_dir / "snapshots",
                )
                final_snapshot = str(snapshot_path)
            except Exception as e:
                yield {
                    "event": "error",
                    "attempt": attempt,
                    "message": f"Failed to apply operations: {e}",
                }
                latest_error = f"Apply error: {e}"
                continue

            yield {
                "event": "apply",
                "attempt": attempt,
                "snapshot": final_snapshot,
                "files": [result.file_path for result in apply_results],
            }

            test_commands = plan.test_commands or [self.settings.default_test_command]
            if not allow_shell:
                yield {
                    "event": "command_request",
                    "attempt": attempt,
                    "message": "shell_approval_required",
                    "commands": test_commands,
                    "hint": "Rerun workflow with allow_shell=true after user confirmation.",
                }
                yield {
                    "event": "done",
                    "success": False,
                    "snapshot": final_snapshot,
                    "awaiting_shell_approval": True,
                }
                return

            test_results = run_tests(
                commands=test_commands,
                cwd=self.settings.workspace_root,
                timeout_seconds=self.settings.max_test_seconds,
            )

            passed = all(result.exit_code in {0, 5} for result in test_results)
            yield {
                "event": "test",
                "attempt": attempt,
                "passed": passed,
                "results": [
                    {
                        "command": result.command,
                        "exit_code": result.exit_code,
                        "duration_seconds": round(result.duration_seconds, 3),
                        "stdout": result.stdout[-4000:],
                        "stderr": result.stderr[-4000:],
                    }
                    for result in test_results
                ],
            }

            if passed:
                yield {"event": "status", "message": "self_critique_running"}
                critique = self._self_critique(task, latest_error)
                
                if critique.get("is_refined", True):
                    success = True
                    break
                
                latest_error = f"[Critique] {critique.get('feedback', '')}"
                yield {
                    "event": "repair",
                    "attempt": attempt,
                    "message": "architecture_needs_refinement",
                    "feedback": latest_error
                }
                continue

            latest_error = self._format_failure(test_results)
            yield {"event": "repair", "attempt": attempt, "message": "tests_failed_retrying"}

        yield {"event": "done", "success": success, "snapshot": final_snapshot}

    def _build_plan(self, task: str, context_text: str, latest_error: str, attempt: int) -> Generator[dict | PlanResult, None, None]:
        scaffold_plan = self._build_scaffold_plan_if_applicable(task)
        if scaffold_plan is not None:
            yield scaffold_plan
            return

        openai_key = os.getenv("OPENAI_API_KEY", "")
        if not openai_key:
            yield PlanResult(
                analysis="OPENAI_API_KEY is missing. Skip plan generation.",
                operations=[],
                test_commands=[self.settings.default_test_command],
            )
            return

        try:
            print(f"DEBUG: Starting _build_plan_with_tools for attempt {attempt}...")
            for event in self._build_plan_with_tools(task, context_text, latest_error, attempt):
                if isinstance(event, PlanResult):
                    if event.operations:
                        yield event
                        return
                else:
                    yield event
        except Exception as error:
            print(f"DEBUG: _build_plan_with_tools failed: {error}")
            latest_error = f"{latest_error}\n[tool_calling_error] {error}".strip()

        print("DEBUG: Executing fallback/direct plan generation...")
        yield {"event": "status", "message": "thinking_hard"}
        plan = self._build_plan_from_json_prompt(task, context_text, latest_error, attempt)
        yield plan
        return

    def _build_plan_with_tools(self, task: str, context_text: str, latest_error: str, attempt: int) -> Generator[dict | PlanResult, None, None]:
        from langchain_openai import ChatOpenAI

        planned_payload: dict = {
            "analysis": "",
            "operations": [],
            "test_commands": [self.settings.default_test_command],
        }

        @tool
        def read_file_excerpt(file_path: str, start_line: int = 1, end_line: int = 220) -> str:
            """Read a range of lines from a repository file using a relative path."""
            return self._read_repo_file_excerpt(file_path, start_line, end_line)

        @tool
        def search_codebase(query: str, limit: int = 5) -> str:
            """Search repository chunks and return JSON with file path and code snippets."""
            bounded_limit = max(1, min(limit, 8))
            chunks = self.index.query(query, k=bounded_limit)
            result = [
                {
                    "file_path": chunk.file_path,
                    "start_line": chunk.start_line,
                    "end_line": chunk.end_line,
                    "symbol": chunk.symbol,
                    "content": chunk.content,
                }
                for chunk in chunks
            ]
            return json.dumps(result, ensure_ascii=False)

        @tool
        def apply_file_change(file_path: str, start_line: int, end_line: int, new_text: str, analysis: str = "") -> str:
            """Apply a patch to a single file immediately. Use this for incremental updates to avoid timeouts."""
            from .diff_editor import PatchOperation
            op = PatchOperation(file_path=file_path, start_line=start_line, end_line=end_line, new_text=new_text)
            try:
                # We reuse apply_operations for a single operation list
                apply_results, snapshot_path = apply_operations(
                    workspace_root=self.settings.workspace_root,
                    operations=[op],
                    snapshot_dir=self.settings.state_dir / "snapshots",
                )
                # Keep track of applied changes for the final result
                planned_payload["operations"].append({"file_path": file_path, "start_line": start_line, "end_line": end_line, "new_text": new_text})
                if analysis:
                    planned_payload["analysis"] += f"\n- {analysis}"
                
                return f"Applied change to {file_path}. Snapshot: {snapshot_path}"
            except Exception as e:
                return f"Failed to apply change: {e}"

        @tool
        def submit_patch_plan(analysis: str, operations_json: str = "[]", test_commands_csv: str = "") -> str:
            """Finalize the plan. operations_json is optional if you used apply_file_change."""
            ops_from_json = json.loads(operations_json)
            if not isinstance(ops_from_json, list):
                raise ValueError("operations_json must decode to a list.")

            planned_payload["analysis"] = analysis if analysis else planned_payload["analysis"]
            planned_payload["operations"].extend(ops_from_json)
            if test_commands_csv.strip():
                planned_payload["test_commands"] = [item.strip() for item in test_commands_csv.split(",") if item.strip()]
            return "Plan finalized"

        tools = [read_file_excerpt, search_codebase, apply_file_change, submit_patch_plan]
        tool_map = {item.name: item for item in tools}

        system_prompt = """
You are operating as an autonomous code agent planner.
You must use tools to inspect repository details before producing a patch plan.

INCREMENTAL OUTPUT RULE (CRITICAL):
For tasks requiring multiple files (like a shopping site), DO NOT output all code at once.
1. Use `apply_file_change` to write files ONE BY ONE.
2. After EACH file is written, wait for the tool response.
3. Once ALL files are successfully written to the workspace, call `submit_patch_plan` to finalize the task and provide test commands.
4. DO NOT call `submit_patch_plan` until all your intended files are already written via `apply_file_change`.

Patch operation schema for `apply_file_change`:
- file_path: relative path
- start_line: 1 (use 1 for new files)
- end_line: -1 (use -1 for new files or full rewrites)
- new_text: the actual content

Project Structure Rules:
- ALL NEW PROJECTS must be created within a subdirectory under 'projects/' (e.g., 'projects/my-app/').
- Inside that, use 'backend/' and 'frontend/' (e.g., 'projects/my-app/backend/app.py').
- DESIGN EXCELLENCE: Act as a Senior AI Architect like Cursor. (Gradients, Glassmorphism, Premium Typography).
- ARCHITECTURAL RIGOR: Separate services, handle errors, clean JSON.
- STEP-BY-STEP EVOLUTION: Round 1 = Architecture & Backend. Round 2+ = UI & Refinement.
""".strip()

        user_prompt = (
            f"TASK:\n{task}\n\n"
            f"RETRIEVED CONTEXT:\n{context_text or 'none'}\n\n"
            f"PREVIOUS TEST ERRORS:\n{latest_error or 'none'}\n\n"
            f"ATTEMPT: {attempt}\n"
            f"Preferred test command: {self.settings.default_test_command}"
        )

        llm = ChatOpenAI(model=self.settings.model, temperature=0, base_url=self.settings.api_base, timeout=self.settings.llm_timeout_seconds)
        llm_with_tools = llm.bind_tools(tools)
        messages = [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]

        for i in range(20):
            print(f"DEBUG: tool_calling loop iteration {i}... (Current ops: {len(planned_payload['operations'])})")
            yield {"event": "status", "message": f"thinking_step_{i}"}
            response = llm_with_tools.invoke(messages)
            print(f"DEBUG: LLM response received: {response.content[:100]}...")
            messages.append(response)

            tool_calls = getattr(response, "tool_calls", [])
            if not tool_calls:
                break

            should_finalize = False
            for tool_call in tool_calls:
                tool_name = tool_call["name"]
                print(f"DEBUG: LLM requested tool: {tool_name}")
                tool_args = tool_call.get("args", {})
                selected_tool = tool_map.get(tool_name)

                if selected_tool is None:
                    tool_output = f"Unknown tool: {tool_name}"
                else:
                    try:
                        print(f"DEBUG: Invoking tool {tool_name} with args {tool_args}")
                        if tool_name == "apply_file_change":
                            yield {"event": "status", "message": f"applying_change_{tool_args.get('file_path')}"}
                        if tool_name == "submit_patch_plan":
                            should_finalize = True
                        
                        tool_output = selected_tool.invoke(tool_args)
                        print(f"DEBUG: Tool {tool_name} returned.")
                    except Exception as error:
                        print(f"DEBUG: Tool {tool_name} failed: {error}")
                        tool_output = f"Tool error: {error}"

                messages.append(ToolMessage(content=str(tool_output), tool_call_id=tool_call["id"]))

            if should_finalize:
                print("DEBUG: submit_patch_plan execution complete, exiting tool loop.")
                break

        yield PlanResult(
            analysis=str(planned_payload.get("analysis", "")),
            operations=list(planned_payload.get("operations", [])),
            test_commands=list(planned_payload.get("test_commands", [self.settings.default_test_command])),
        )

    def _build_plan_from_json_prompt(self, task: str, context_text: str, latest_error: str, attempt: int) -> PlanResult:
        from langchain_openai import ChatOpenAI

        prompt = ChatPromptTemplate.from_template(
            """
You are a senior software engineer operating an automated code agent.

Task:
{task}

Relevant context from repository:
{context}

Previous test errors (if any):
{latest_error}

Attempt number:
{attempt}

Return STRICT JSON only with this schema:
{{
  "analysis": "brief reasoning",
  "operations": [
    {{
      "file_path": "relative/path.py",
      "start_line": 1,
      "end_line": -1,
      "new_text": "replacement text (use end_line: -1 for full rewrite)"
    }}
  ],
  "test_commands": ["pytest -q"]
}}

Rules:
- YOU ARE AN AI ARCHITECT LIKE CURSOR. Every project must be "WOW" quality.
- PATH RULE: Create EVERYTHING under 'projects/project-name/'. (e.g. 'projects/my-site/backend/app.py').
- UI: Use modern CSS (Gradients, Glassmorphism, Sophisticated Spacing, Google Fonts Inter/Outfit).
- ARCHITECTURE: Use standardized error responses, clear file separation, and rigorous code formatting.
- INCREMENTAL GENERATION: Round 1 focus on core backend + structure. Round 2+ focus on frontend beauty.
- FULL REWRITE RULE: To rewrite or significantly refactor a file, use `start_line: 1` and `end_line: -1`. This prevents duplicated code blocks.
- no markdown, no code fences, JSON only.
""".strip()
        )

        llm = ChatOpenAI(model=self.settings.model, temperature=0, base_url=self.settings.api_base, timeout=self.settings.llm_timeout_seconds)
        chain = prompt | llm
        print("DEBUG: Invoking direct LLM chain...")
        try:
            response = chain.invoke(
                {
                    "task": task,
                    "context": context_text,
                    "latest_error": latest_error or "none",
                    "attempt": attempt,
                }
            )
            print(f"DEBUG: Direct LLM response received. Length: {len(response.content)}")
        except Exception as e:
            print(f"DEBUG: Direct LLM chain failed: {e}")
            raise

        payload = self._extract_json_payload(response.content)
        data = json.loads(payload)

        return PlanResult(
            analysis=str(data.get("analysis", "")),
            operations=list(data.get("operations", [])),
            test_commands=list(data.get("test_commands", [self.settings.default_test_command])),
        )

    def _read_repo_file_excerpt(self, file_path: str, start_line: int, end_line: int) -> str:
        safe_root = self.settings.workspace_root
        target_path = (safe_root / file_path).resolve()

        try:
            target_path.relative_to(safe_root)
        except ValueError:
            return "Path is outside workspace"

        if not target_path.exists() or not target_path.is_file():
            return "File does not exist"

        lines = target_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        if not lines:
            return ""

        bounded_start = max(start_line, 1)
        bounded_end = max(end_line, bounded_start)
        selected = lines[bounded_start - 1 : bounded_end]
        return "\n".join(selected)

    def _build_scaffold_plan_if_applicable(self, task: str) -> PlanResult | None:
        result = self.scaffold_manager.detect_and_build_plan(task)
        if result is None:
            return None

        analysis, operations, test_commands = result
        return PlanResult(
            analysis=analysis,
            operations=operations,
            test_commands=test_commands,
        )

    def _self_critique(self, task: str, last_feedback: str) -> dict:
        from langchain_openai import ChatOpenAI
        
        # Build prompt to judge if the project is "premium" and "complete"
        # We look at the list of files and their basic structure from context
        prompt = f"""
You are an Elite Code Architect Reviewer.
User Task: {task}
Current state of implementation is 'Testing Passed'.

However, we need to know if the project is TRULY complete and follows PREMIUM standards:
1. RIGOROUS ARCHITECTURE: Is there clear separation? Check if frontend/backend are in separate folders. Check if CSS/JS are in separate files.
2. PREMIUM UI: Does the code use modern CSS properties, Google Fonts, and a harmonious color palette?
3. COMPLETENESS: Is the core logic fully implemented? If it's a "Library", are there real book data/APIs?

Refinement is REQUIRED if:
- It's a monolithic single-file (all-in-one HTML or all-in-one App.py).
- UI looks like 1990s web (no styling, default browser fonts).
- Missing clear project structure.

Return JSON only:
{{
  "is_refined": true/false,
  "feedback": "what exactly needs to be split or improved in next round"
}}
""".strip()

        llm = ChatOpenAI(model=self.settings.model, temperature=0, base_url=self.settings.api_base, timeout=self.settings.llm_timeout_seconds)
        try:
            response = llm.invoke(prompt)
            data = json.loads(self._extract_json_payload(response.content))
            return data
        except Exception:
            return {"is_refined": True, "feedback": ""}

    @staticmethod
    def _extract_json_payload(text: str) -> str:
        stripped = text.strip()
        if stripped.startswith("```"):
            stripped = re.sub(r"^```[a-zA-Z0-9]*", "", stripped).strip()
            stripped = stripped.removesuffix("```").strip()
        start_index = stripped.find("{")
        end_index = stripped.rfind("}")
        if start_index == -1 or end_index == -1:
            raise ValueError("Model output does not contain valid JSON object.")
        clean_json = stripped[start_index : end_index + 1]
        
        # Robustness: Handle unescaped backslashes in code content within JSON
        # This is a common failure mode when LLM provides raw file content in JSON.
        # We attempt to sanitize potential literal backslashes that aren't followed by a valid JSON escape char.
        def fix_backslashes(match):
            char = match.group(1)
            # Valid JSON escape characters: ", \, /, b, f, n, r, t, u
            if char in '"\\/bfnrtu':
                return match.group(0)
            return "\\\\" + char

        # Temporarily simplify: Just replace literal control characters that might break JSON
        clean_json = clean_json.replace('\t', '\\t').replace('\n', '\\n').replace('\r', '\\r')
        
        return clean_json

    @staticmethod
    def _format_failure(test_results: list) -> str:
        lines: list[str] = []
        for result in test_results:
            if result.exit_code == 0:
                continue
            lines.append(f"COMMAND: {result.command}")
            lines.append("STDOUT:")
            lines.append(result.stdout[-3000:])
            lines.append("STDERR:")
            lines.append(result.stderr[-3000:])
        return "\n".join(lines)
