from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from agentteam.adapters.api import routes
from agentteam.adapters.api.app import create_app
from agentteam.agents.llm import OpenAICompatibleLlm, TemplateLlm, llm_from_env
from agentteam.agents.sandbox import run_tests
from agentteam.agents.state import CheckpointStore
from agentteam.agents.supervisor import Supervisor
from agentteam.config import Settings

TOKEN = "a" * 40
EMI = """Add a function `calculate_emi(principal, annual_rate, months)` for the monthly instalment.
Examples:
calculate_emi(100000, 12, 12) -> 8884.88
calculate_emi(1200, 0, 12) -> 100.0
"""


class BrokenThenFixedLlm:
    """First attempt imports os (reviewer rejects), second attempt is correct."""

    def __init__(self) -> None:
        self.calls = 0

    def implement(self, function_name: str, signature: str, story: str, feedback: str) -> str:
        self.calls += 1
        if self.calls == 1:
            return f"import os\ndef {function_name}(a, b):\n    return a + b\n"
        return f"def {function_name}(a, b):\n    return a + b\n"


def test_full_delivery_with_gates(tmp_path: Path) -> None:
    sup = Supervisor(TemplateLlm(), CheckpointStore(tmp_path))
    state = sup.start(EMI)
    assert state.status == "AWAITING_SPEC_APPROVAL" and len(state.examples) == 2
    state = sup.approve(state.delivery_id, "spec")
    assert state.status == "AWAITING_RELEASE_APPROVAL", state.history
    assert "PASS test_example_1" in state.test_output
    with pytest.raises(ValueError):
        sup.approve(state.delivery_id, "spec")
    state = sup.approve(state.delivery_id, "release")
    assert state.status == "DONE"
    assert CheckpointStore(tmp_path).load(state.delivery_id).history == state.history


def test_review_feedback_loop(tmp_path: Path) -> None:
    llm = BrokenThenFixedLlm()
    sup = Supervisor(llm, CheckpointStore(tmp_path))
    state = sup.start("Add `add_amounts(a, b)` that adds two amounts.\nadd_amounts(2, 3) -> 5")
    state = sup.approve(state.delivery_id, "spec")
    assert state.status == "AWAITING_RELEASE_APPROVAL"
    assert llm.calls == 2
    assert any("1 finding" in h for h in state.history)


def test_failures_are_bounded(tmp_path: Path) -> None:
    sup = Supervisor(TemplateLlm(), CheckpointStore(tmp_path))
    unknown = sup.start("Add `predict_weather(city)` please.\npredict_weather('x') -> 'sunny'")
    assert sup.approve(unknown.delivery_id, "spec").status == "FAILED"
    assert sup.start("no function here").status == "FAILED"
    assert sup.start("Add `f(x)` with no examples").status == "FAILED"
    wrong = sup.start(
        "Add `mask_card(card_number)` masking.\nmask_card('4111111111111111') -> 'wrong'"
    )
    final = sup.approve(wrong.delivery_id, "spec")
    assert final.status == "FAILED" and final.iteration == 3


def test_sandbox_isolation_and_timeout() -> None:
    ok = run_tests(
        "def f():\n    return 1\n", "from solution import f\ndef test_a():\n    assert f() == 1\n"
    )
    assert ok.passed
    slow = run_tests(
        "def f():\n    while True:\n        pass\n",
        "from solution import f\ndef test_a():\n    f()\n",
        timeout=2,
    )
    assert not slow.passed


def test_openai_compatible_llm_extracts_code() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        content = "Here you go:\n```python\ndef f(x):\n    return x\n```"
        return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})

    client = httpx.Client(base_url="http://llm", transport=httpx.MockTransport(handler))
    llm = OpenAICompatibleLlm("http://llm", "m", "k", client=client)
    assert llm.implement("f", "f(x)", "identity", "") == "def f(x):\n    return x\n"


def test_llm_selection(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ML_LLM_BASE_URL", raising=False)
    assert isinstance(llm_from_env(), TemplateLlm)
    monkeypatch.setenv("ML_LLM_BASE_URL", "http://localhost:9")
    assert isinstance(llm_from_env(), OpenAICompatibleLlm)


def test_api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ML_LLM_BASE_URL", raising=False)
    monkeypatch.setenv("ML_CHECKPOINT_DIR", str(tmp_path))
    routes.supervisor.cache_clear()
    client = TestClient(create_app(Settings(environment="test", service_token=SecretStr(TOKEN))))
    h = {"X-Service-Token": TOKEN}
    started = client.post("/v1/deliveries", json={"feature_request": EMI}, headers=h).json()
    did = started["delivery_id"]
    built = client.post(f"/v1/deliveries/{did}/approve", json={"gate": "spec"}, headers=h).json()
    assert built["status"] == "AWAITING_RELEASE_APPROVAL"
    assert (
        client.get(f"/v1/deliveries/{did}", headers=h)
        .json()["code"]
        .startswith("def calculate_emi")
    )
    assert client.get("/v1/deliveries/missing", headers=h).status_code == 404
    assert client.get("/v1/deliveries/..%2Fx", headers=h).status_code in {404, 422}
    conflict = client.post(f"/v1/deliveries/{did}/approve", json={"gate": "spec"}, headers=h)
    assert conflict.status_code == 409
    routes.supervisor.cache_clear()
