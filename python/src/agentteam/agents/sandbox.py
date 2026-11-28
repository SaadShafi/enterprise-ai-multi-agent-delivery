"""Run untrusted generated code in an isolated, resource-limited subprocess."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

RUNNER = """
import resource, sys
resource.setrlimit(resource.RLIMIT_CPU, (5, 5))
resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))
sys.path.insert(0, ".")
ns = {}
exec(compile(open("tests_generated.py").read(), "tests_generated.py", "exec"), ns)
failed = 0
for name, fn in sorted(ns.items()):
    if name.startswith("test_") and callable(fn):
        try:
            fn()
            print("PASS", name)
        except Exception as exc:
            failed += 1
            print("FAIL", name, type(exc).__name__, exc)
sys.exit(1 if failed else 0)
"""


@dataclass(frozen=True)
class SandboxResult:
    passed: bool
    output: str


def run_tests(code: str, tests: str, timeout: float = 10.0) -> SandboxResult:
    with tempfile.TemporaryDirectory(prefix="sandbox-") as tmp:
        root = Path(tmp)
        (root / "solution.py").write_text(code)
        (root / "tests_generated.py").write_text(tests)
        (root / "runner.py").write_text(RUNNER)
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "runner.py"],
                cwd=root,
                capture_output=True,
                text=True,
                timeout=timeout,
                env={"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"},
            )
        except subprocess.TimeoutExpired:
            return SandboxResult(False, "TIMEOUT")
        output = (proc.stdout + proc.stderr)[-4_000:]
        return SandboxResult(proc.returncode == 0, output)
