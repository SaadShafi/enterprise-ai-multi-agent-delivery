"""The five role agents."""

from __future__ import annotations

import ast
import re

from agentteam.agents.llm import LlmPort
from agentteam.agents.state import DeliveryState, Example

SIGNATURE = re.compile(r"`([a-z_][a-z0-9_]*)\(([^`]*)\)`")
EXAMPLE = re.compile(r"^\s*([a-z_][a-z0-9_]*\(.*\))\s*->\s*(.+?)\s*$", re.MULTILINE)
BANNED_IMPORTS = {"os", "subprocess", "socket", "shutil", "sys", "importlib", "pathlib", "requests"}
BANNED_CALLS = {"eval", "exec", "open", "compile", "__import__", "input"}


class ProductManager:
    def run(self, state: DeliveryState) -> None:
        match = SIGNATURE.search(state.feature_request)
        if not match:
            raise ValueError(
                "feature request must name a function, e.g. `calculate_emi(principal, ...)`"
            )
        state.function_name = match.group(1)
        state.signature = f"{match.group(1)}({match.group(2)})"
        state.examples = [Example(c, e) for c, e in EXAMPLE.findall(state.feature_request)]
        if not state.examples:
            raise ValueError("feature request needs at least one example: f(args) -> expected")
        first_line = state.feature_request.strip().splitlines()[0]
        state.story = f"As a developer, I want to {first_line[0].lower() + first_line[1:]}"
        state.log("pm", f"spec with {len(state.examples)} acceptance example(s)")


class Architect:
    def run(self, state: DeliveryState) -> None:
        state.design = (
            f"Module solution.py exposes `{state.signature}` as a pure function: "
            "no I/O, no global state, raises ValueError on invalid input. "
            "Tests live in tests_generated.py and import from solution."
        )
        state.log("architect", "design ready")


class Developer:
    def __init__(self, llm: LlmPort) -> None:
        self.llm = llm

    def run(self, state: DeliveryState, feedback: str = "") -> None:
        state.code = self.llm.implement(state.function_name, state.signature, state.story, feedback)
        state.calls_used += 1
        state.log("developer", f"implementation v{state.iteration + 1}")


class QA:
    def run(self, state: DeliveryState) -> None:
        lines = [f"from solution import {state.function_name}", "", ""]
        for i, ex in enumerate(state.examples, start=1):
            lines += [
                f"def test_example_{i}():",
                f"    result = {ex.call}",
                f"    expected = {ex.expected}",
                "    if isinstance(expected, float):",
                "        assert abs(result - expected) < 1e-6, (result, expected)",
                "    else:",
                "        assert result == expected, (result, expected)",
                "",
                "",
            ]
        state.tests = "\n".join(lines).rstrip() + "\n"
        state.log("qa", f"{len(state.examples)} test(s) generated")


class Reviewer:
    def run(self, state: DeliveryState) -> list[str]:
        findings: list[str] = []
        try:
            tree = ast.parse(state.code)
        except SyntaxError as exc:
            return [f"syntax error: {exc.msg}"]
        for node in ast.walk(tree):
            if isinstance(node, ast.Import | ast.ImportFrom):
                names = (
                    [a.name.split(".")[0] for a in node.names]
                    if isinstance(node, ast.Import)
                    else [(node.module or "").split(".")[0]]
                )
                findings += [f"banned import: {n}" for n in names if n in BANNED_IMPORTS]
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in BANNED_CALLS
            ):
                findings.append(f"banned call: {node.func.id}")
        if not any(
            isinstance(n, ast.FunctionDef) and n.name == state.function_name for n in tree.body
        ):
            findings.append(f"function {state.function_name} not defined at module level")
        if len(state.code.splitlines()) > 200:
            findings.append("implementation too long (> 200 lines)")
        state.review_findings = findings
        state.log("reviewer", "approved" if not findings else f"{len(findings)} finding(s)")
        return findings
