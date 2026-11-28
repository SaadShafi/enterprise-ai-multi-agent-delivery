"""Supervisor: state machine, bounded loops, budget, approval gates, checkpoints."""

from __future__ import annotations

import uuid

from agentteam.agents.llm import LlmPort
from agentteam.agents.roles import QA, Architect, Developer, ProductManager, Reviewer
from agentteam.agents.sandbox import run_tests
from agentteam.agents.state import CheckpointStore, DeliveryState


class Supervisor:
    def __init__(
        self, llm: LlmPort, store: CheckpointStore, max_iterations: int = 3, max_calls: int = 6
    ) -> None:
        self.pm, self.architect, self.qa, self.reviewer = (
            ProductManager(),
            Architect(),
            QA(),
            Reviewer(),
        )
        self.developer = Developer(llm)
        self.store = store
        self.max_iterations = max_iterations
        self.max_calls = max_calls

    def start(self, feature_request: str) -> DeliveryState:
        state = DeliveryState(uuid.uuid4().hex[:12], feature_request)
        try:
            self.pm.run(state)
        except ValueError as exc:
            state.status = "FAILED"
            state.log("supervisor", str(exc))
            self.store.save(state)
            return state
        state.status = "AWAITING_SPEC_APPROVAL"
        state.log("supervisor", "waiting for human approval of the spec")
        self.store.save(state)
        return state

    def approve(self, delivery_id: str, gate: str) -> DeliveryState:
        state = self.store.load(delivery_id)
        if gate == "spec" and state.status == "AWAITING_SPEC_APPROVAL":
            state.log("human", "spec approved")
            self._build(state)
        elif gate == "release" and state.status == "AWAITING_RELEASE_APPROVAL":
            state.status = "DONE"
            state.log("human", "release approved: change set ready for pull request")
        else:
            raise ValueError(f"cannot approve gate '{gate}' while status is {state.status}")
        self.store.save(state)
        return state

    def _build(self, state: DeliveryState) -> None:
        state.status = "BUILDING"
        self.architect.run(state)
        self.qa.run(state)
        feedback = ""
        while state.iteration < self.max_iterations:
            if state.calls_used >= self.max_calls:
                state.status = "FAILED"
                state.log("supervisor", "call budget exhausted")
                return
            try:
                self.developer.run(state, feedback)
            except LookupError as exc:
                state.status = "FAILED"
                state.log("supervisor", str(exc))
                return
            state.iteration += 1
            self.store.save(state)
            findings = self.reviewer.run(state)
            if findings:
                feedback = "; ".join(findings)
                continue
            result = run_tests(state.code, state.tests)
            state.test_output = result.output
            state.log("qa", "tests passed" if result.passed else "tests failed")
            if result.passed:
                state.status = "AWAITING_RELEASE_APPROVAL"
                state.log("supervisor", "waiting for human approval of the change set")
                return
            feedback = result.output
        state.status = "FAILED"
        state.log("supervisor", f"gave up after {state.iteration} iteration(s)")
