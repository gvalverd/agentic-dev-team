"""Telemetría: un evento JSON por línea, con campos compatibles con Elastic (ECS).

Filebeat o Elastic Agent leen runs/*.jsonl y los envían a Elasticsearch;
Grafana o Kibana dibujan los paneles. Sin estos campos no se puede responder
a la pregunta que importa: cuánto cuesta cada tarea resuelta y en qué nivel.
"""

from __future__ import annotations

import json
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


class Telemetry:
    def __init__(self, path: str | Path, run_id: str | None = None):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.run_id = run_id or uuid.uuid4().hex[:12]

    def emit(self, action: str, **fields: Any) -> dict[str, Any]:
        event = {
            "@timestamp": datetime.now(UTC).isoformat(),
            "event": {"action": action, "dataset": "agentic.run"},
            "labels": {"run_id": self.run_id},
            **fields,
        }
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(event, ensure_ascii=False) + "\n")
        return event


class Timer:
    def __enter__(self) -> Timer:
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *exc: object) -> None:
        self.ms = round((time.perf_counter() - self.t0) * 1000, 1)


def read_events(path: str | Path) -> list[dict[str, Any]]:
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line]
