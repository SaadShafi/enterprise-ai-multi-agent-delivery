"""Delivery state and checkpoints (Memento)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class Example:
    call: str
    expected: str


@dataclass
class DeliveryState:
    delivery_id: str
    feature_request: str
    status: str = (
        "NEW"  # NEW, AWAITING_SPEC_APPROVAL, BUILDING, AWAITING_RELEASE_APPROVAL, DONE, FAILED
    )
    function_name: str = ""
    signature: str = ""
    story: str = ""
    examples: list[Example] = field(default_factory=list)
    design: str = ""
    code: str = ""
    tests: str = ""
    test_output: str = ""
    review_findings: list[str] = field(default_factory=list)
    iteration: int = 0
    calls_used: int = 0
    history: list[str] = field(default_factory=list)

    def log(self, agent: str, message: str) -> None:
        self.history.append(f"{agent}: {message}")


class CheckpointStore:
    def __init__(self, root: Path) -> None:
        self.root = root
        root.mkdir(parents=True, exist_ok=True)

    def save(self, state: DeliveryState) -> Path:
        path = self.root / f"{state.delivery_id}.json"
        path.write_text(json.dumps(asdict(state), indent=2))
        return path

    def load(self, delivery_id: str) -> DeliveryState:
        data = json.loads((self.root / f"{delivery_id}.json").read_text())
        data["examples"] = [Example(**e) for e in data["examples"]]
        return DeliveryState(**data)
