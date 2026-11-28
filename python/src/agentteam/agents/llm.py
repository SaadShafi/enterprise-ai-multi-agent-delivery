"""LLM port: OpenAI-compatible endpoint or the offline template library."""

from __future__ import annotations

import os
import re
from typing import Protocol

import httpx

TEMPLATES: dict[str, str] = {
    "emi": """
def {name}(principal: float, annual_rate: float, months: int) -> float:
    if principal <= 0 or months <= 0 or annual_rate < 0:
        raise ValueError("principal and months must be positive, rate non-negative")
    r = annual_rate / 12 / 100
    if r == 0:
        return round(principal / months, 2)
    return round(principal * r * (1 + r) ** months / ((1 + r) ** months - 1), 2)
""",
    "iban": """
def {name}(iban: str) -> bool:
    value = iban.replace(" ", "").upper()
    if len(value) < 15 or len(value) > 34 or not value[:2].isalpha() or not value[2:4].isdigit():
        return False
    if not value.isalnum():
        return False
    rearranged = value[4:] + value[:4]
    return int("".join(str(int(ch, 36)) for ch in rearranged)) % 97 == 1
""",
    "mask": """
def {name}(card_number: str) -> str:
    digits = [c for c in card_number if c.isdigit()]
    if len(digits) < 12:
        raise ValueError("card number too short")
    return "*" * (len(digits) - 4) + "".join(digits[-4:])
""",
    "luhn": """
def {name}(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()][::-1]
    if len(digits) < 2:
        return False
    total = 0
    for i, d in enumerate(digits):
        if i % 2 == 1:
            d = d * 2 - 9 if d * 2 > 9 else d * 2
        total += d
    return total % 10 == 0
""",
    "cnic": """
def {name}(value: str) -> str:
    digits = "".join(c for c in value if c.isdigit())
    if len(digits) != 13:
        raise ValueError("CNIC must have 13 digits")
    return f"{{digits[:5]}}-{{digits[5:12]}}-{{digits[12]}}"
""",
    "compound": """
def {name}(principal: float, annual_rate: float, years: int, periods: int = 12) -> float:
    if principal < 0 or years < 0 or periods <= 0:
        raise ValueError("invalid input")
    return round(principal * (1 + annual_rate / 100 / periods) ** (periods * years), 2)
""",
}

KEYWORDS = {
    "emi": ("emi", "instalment", "installment"),
    "iban": ("iban",),
    "mask": ("mask",),
    "luhn": ("luhn",),
    "cnic": ("cnic",),
    "compound": ("compound",),
}


class LlmPort(Protocol):
    def implement(self, function_name: str, signature: str, story: str, feedback: str) -> str: ...


class TemplateLlm:
    """Offline developer: vetted implementations for known banking utilities."""

    def implement(self, function_name: str, signature: str, story: str, feedback: str) -> str:
        text = f"{function_name} {story}".lower()
        for key, words in KEYWORDS.items():
            if any(re.search(rf"\b{w}", text) for w in words):
                return TEMPLATES[key].format(name=function_name).strip() + "\n"
        raise LookupError("no offline template for this feature; configure ML_LLM_BASE_URL")


class OpenAICompatibleLlm:
    def __init__(
        self, base_url: str, model: str, api_key: str = "", client: httpx.Client | None = None
    ) -> None:
        self._client = client or httpx.Client(base_url=base_url, timeout=60)
        self._model = model
        self._headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}

    def implement(self, function_name: str, signature: str, story: str, feedback: str) -> str:
        prompt = (
            f"Write a single pure Python function `{signature}`.\nRequirement: {story}\n"
            f"Reviewer/QA feedback to address: {feedback or 'none'}\n"
            "Return only code. No imports of os, subprocess, socket; no eval/exec; no I/O."
        )
        response = self._client.post(
            "/v1/chat/completions",
            headers=self._headers,
            json={
                "model": self._model,
                "temperature": 0,
                "messages": [{"role": "user", "content": prompt}],
            },
        )
        response.raise_for_status()
        content = str(response.json()["choices"][0]["message"]["content"])
        match = re.search(r"```(?:python)?\n(.*?)```", content, re.DOTALL)
        return (match.group(1) if match else content).strip() + "\n"


def llm_from_env() -> LlmPort:
    url = os.environ.get("ML_LLM_BASE_URL")
    if url:
        return OpenAICompatibleLlm(
            url, os.environ.get("ML_LLM_MODEL", "local-model"), os.environ.get("ML_LLM_API_KEY", "")
        )
    return TemplateLlm()
