"""Clientes de modelos con respaldo (fallback) entre proveedores.

Un nivel (small, medium, frontier) tiene una lista ordenada de proveedores.
Se usa el primero disponible: así el mismo código funciona con Ollama en tu
portátil y con la API de Anthropic en CI, sin tocar nada más que models.yaml.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import httpx

from .config import Config


@dataclass
class LLMResult:
    text: str
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_eur: float | None
    dry_run: bool = False


def _cost(price: dict[str, Any] | None, tin: int, tout: int) -> float | None:
    if not price or price.get("input") is None or price.get("output") is None:
        return None
    return round(tin / 1e6 * price["input"] + tout / 1e6 * price["output"], 6)


def _estimate_tokens(text: str) -> int:
    # Aproximación habitual: ~4 caracteres por token en texto inglés/código.
    return max(1, len(text) // 4)


class OllamaProvider:
    def __init__(self, spec: dict[str, Any]):
        self.spec = spec
        self.base = spec.get("base_url", "http://localhost:11434")

    def available(self) -> bool:
        if spec_disabled(self.spec):
            return False
        try:
            return httpx.get(f"{self.base}/api/tags", timeout=1.5).status_code == 200
        except httpx.HTTPError:
            return False

    def complete(self, system: str, prompt: str, max_tokens: int) -> LLMResult:
        r = httpx.post(
            f"{self.base}/api/chat",
            json={
                "model": self.spec["model"],
                "stream": False,
                "options": {"num_predict": max_tokens},
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
            },
            timeout=600,
        )
        r.raise_for_status()
        data = r.json()
        tin, tout = data.get("prompt_eval_count", 0), data.get("eval_count", 0)
        return LLMResult(data["message"]["content"], "ollama", self.spec["model"], tin, tout,
                         _cost(self.spec.get("price_per_mtok"), tin, tout))


class AnthropicProvider:
    def __init__(self, spec: dict[str, Any]):
        self.spec = spec

    def available(self) -> bool:
        return not spec_disabled(self.spec) and bool(os.environ.get("ANTHROPIC_API_KEY"))

    def complete(self, system: str, prompt: str, max_tokens: int) -> LLMResult:
        import anthropic  # dependencia opcional

        client = anthropic.Anthropic()
        msg = client.messages.create(
            model=self.spec["model"],
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        tin, tout = msg.usage.input_tokens, msg.usage.output_tokens
        return LLMResult(text, "anthropic", self.spec["model"], tin, tout,
                         _cost(self.spec.get("price_per_mtok"), tin, tout))


def spec_disabled(spec: dict[str, Any]) -> bool:
    return spec.get("enabled", True) is False


PROVIDERS = {"ollama": OllamaProvider, "anthropic": AnthropicProvider}


class LLMRouter:
    """Elige proveedor dentro de un nivel y llama al modelo."""

    def __init__(self, config: Config, dry_run: bool = False):
        self.config = config
        self.dry_run = dry_run

    def providers(self, tier: str) -> list[Any]:
        specs = self.config.models["tiers"][tier].get("providers", [])
        return [PROVIDERS[s["type"]](s) for s in specs if s["type"] in PROVIDERS]

    def complete(self, tier: str, system: str, prompt: str, max_tokens: int = 4000) -> LLMResult:
        provs = self.providers(tier)
        if not provs:
            raise ValueError(f"El nivel {tier} no tiene proveedores de modelo")
        if self.dry_run:
            first = provs[0].spec
            tin = _estimate_tokens(system + prompt)
            return LLMResult("", first["type"], first["model"], tin, 0, None, dry_run=True)
        for p in provs:
            if p.available():
                return p.complete(system, prompt, max_tokens)
        names = [p.spec["model"] for p in provs]
        raise RuntimeError(f"Ningún proveedor disponible para {tier}: {names}")
