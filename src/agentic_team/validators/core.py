from __future__ import annotations

import json
import operator
import re
import shlex
import subprocess  # noqa: S404  (los comandos vienen de la configuración, no del usuario final)
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from ..llm import LLMRouter


@dataclass
class ValidationResult:
    validator: str
    status: str
    detail: str = ""
    data: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.status == "passed"


@dataclass
class ValidationContext:
    root: Path                       # raíz del repositorio
    values: dict[str, str]           # valores para los {placeholders}
    llm: LLMRouter | None = None
    approvals_file: Path | None = None
    config_dir: Path | None = None

    def fill(self, text: str) -> str:
        out = text
        for k, v in self.values.items():
            out = out.replace("{" + k + "}", str(v))
        return out

    def path(self, text: str) -> Path:
        return self.root / self.fill(text)


Validator = Callable[[dict[str, Any], ValidationContext], ValidationResult]
VALIDATORS: dict[str, Validator] = {}


def register(name: str) -> Callable[[Validator], Validator]:
    def deco(fn: Validator) -> Validator:
        VALIDATORS[name] = fn
        return fn
    return deco


def run_validator(spec: dict[str, Any], ctx: ValidationContext) -> ValidationResult:
    kind = spec["type"]
    if kind not in VALIDATORS:
        return ValidationResult(kind, "failed", f"validador desconocido: {kind}")
    try:
        return VALIDATORS[kind](spec, ctx)
    except Exception as exc:  # un validador roto cuenta como fallo, nunca como éxito
        return ValidationResult(kind, "failed", f"error al validar: {exc}")


# --------------------------------------------------------------------------- deterministas

@register("command")
def command(spec: dict[str, Any], ctx: ValidationContext) -> ValidationResult:
    args = shlex.split(ctx.fill(spec["run"]))
    if args and args[0] == "python":
        args[0] = sys.executable
    proc = subprocess.run(args, cwd=ctx.root, capture_output=True, text=True, timeout=900)  # noqa: S603
    tail = (proc.stdout + proc.stderr).strip().splitlines()[-3:]
    status = "passed" if proc.returncode == 0 else "failed"
    return ValidationResult("command", status, f"{' '.join(args[1:])} -> {' | '.join(tail)}")


@register("file_exists")
def file_exists(spec: dict[str, Any], ctx: ValidationContext) -> ValidationResult:
    missing = []
    for p in spec["paths"]:
        path = ctx.path(p)
        if not path.exists() or (path.is_file() and path.stat().st_size == 0):
            missing.append(str(path.relative_to(ctx.root)))
    if missing:
        return ValidationResult("file_exists", "failed", f"faltan: {missing}")
    return ValidationResult("file_exists", "passed", f"{len(spec['paths'])} rutas presentes")


@register("markdown_sections")
def markdown_sections(spec: dict[str, Any], ctx: ValidationContext) -> ValidationResult:
    path = ctx.path(spec["path"])
    if not path.exists():
        missing = ctx.fill(spec["path"])
        return ValidationResult("markdown_sections", "failed", f"no existe {missing}")
    headings = [ln.lstrip("#").strip().lower() for ln in path.read_text(encoding="utf-8")
                .splitlines() if ln.startswith("#")]
    missing = [s for s in spec["sections"] if not any(s.lower() in h for h in headings)]
    if missing:
        return ValidationResult("markdown_sections", "failed", f"faltan secciones: {missing}")
    return ValidationResult("markdown_sections", "passed",
                            f"{len(spec['sections'])} secciones obligatorias presentes")


OPS: dict[str, Callable[[Any, Any], bool]] = {
    ">=": operator.ge, "<=": operator.le, ">": operator.gt, "<": operator.lt,
    "==": operator.eq, "!=": operator.ne,
}


def _dig(data: dict[str, Any], dotted: str) -> Any:
    cur: Any = data
    for part in dotted.split("."):
        cur = cur[part]
    return cur


@register("metric_threshold")
def metric_threshold(spec: dict[str, Any], ctx: ValidationContext) -> ValidationResult:
    path = ctx.path(spec["path"])
    if not path.exists():
        return ValidationResult("metric_threshold", "failed", f"no existe {ctx.fill(spec['path'])}")
    data = json.loads(path.read_text(encoding="utf-8"))
    fails, shown = [], []
    for chk in spec["checks"]:
        value = _dig(data, chk["key"])
        ok = OPS[chk["op"]](value, chk["value"])
        shown.append(f"{chk['key']}={value} {chk['op']} {chk['value']}")
        if not ok:
            fails.append(shown[-1])
    if fails:
        return ValidationResult("metric_threshold", "failed", f"no se cumple: {fails}")
    return ValidationResult("metric_threshold", "passed", "; ".join(shown))


SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__", "raw", "artifacts", ".ruff_cache"}


@register("regex_absent")
def regex_absent(spec: dict[str, Any], ctx: ValidationContext) -> ValidationResult:
    root = ctx.path(spec.get("root", "."))
    patterns = [re.compile(p) for p in spec["patterns"]]
    hits = []
    for f in root.rglob("*"):
        if not f.is_file() or any(part in SKIP_DIRS for part in f.parts):
            continue
        if f.stat().st_size > 1_000_000:
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pat in patterns:
            if pat.search(text):
                hits.append(f"{f.relative_to(ctx.root)} ~ {pat.pattern[:30]}")
    if hits:
        return ValidationResult("regex_absent", "failed", f"patrones prohibidos: {hits[:5]}")
    return ValidationResult("regex_absent", "passed", f"{len(patterns)} patrones sin coincidencias")


CONVENTIONAL = re.compile(
    r"^(feat|fix|docs|test|refactor|chore|ci|build|perf|style)(\([\w\-/.]+\))?!?: .{3,}"
)


@register("conventional_commits")
def conventional_commits(spec: dict[str, Any], ctx: ValidationContext) -> ValidationResult:
    rng = ctx.fill(spec.get("range", "HEAD~1..HEAD"))
    args = ["git", "log", "--format=%s"] + ([] if rng == "all" else [rng])
    proc = subprocess.run(args,  # noqa: S603
                          cwd=ctx.root, capture_output=True, text=True)
    if proc.returncode != 0:
        return ValidationResult("conventional_commits", "failed", proc.stderr.strip())
    msgs = [m for m in proc.stdout.splitlines() if m and not m.startswith("Merge ")]
    bad = [m for m in msgs if not CONVENTIONAL.match(m)]
    if bad:
        return ValidationResult("conventional_commits", "failed", f"mensajes no válidos: {bad}")
    return ValidationResult("conventional_commits", "passed", f"{len(msgs)} commits válidos")


@register("backlog_schema")
def backlog_schema(spec: dict[str, Any], ctx: ValidationContext) -> ValidationResult:
    from ..backlog import load_backlog

    bl = load_backlog(ctx.path(spec["path"]))
    waves = bl.waves()
    return ValidationResult("backlog_schema", "passed",
                            f"{len(bl.stories)} historias, {len(bl.tasks)} tareas, "
                            f"{len(waves)} oleadas sin ciclos")


# --------------------------------------------------------------------------- con personas o modelos

@register("human_approval")
def human_approval(spec: dict[str, Any], ctx: ValidationContext) -> ValidationResult:
    item = ctx.fill(spec["item"])
    if not ctx.approvals_file or not ctx.approvals_file.exists():
        return ValidationResult("human_approval", "pending", "no hay fichero de aprobaciones")
    data = yaml.safe_load(ctx.approvals_file.read_text(encoding="utf-8")) or {}
    entry = (data.get("items") or {}).get(item) or {}
    who = str(entry.get("approved_by", "")).strip()
    if who and who.lower() != "pendiente":
        return ValidationResult("human_approval", "passed",
                                f"aprobado por {who} ({entry.get('date')})")
    return ValidationResult("human_approval", "pending", f"{item} pendiente de aprobación")


JUDGE_SYSTEM = (
    "Eres un evaluador estricto. Respondes solo con JSON válido. "
    "Para cada criterio devuelves 1 si se cumple claramente en el texto y 0 si no, "
    "con una frase de motivo citando el texto."
)


@register("llm_judge")
def llm_judge(spec: dict[str, Any], ctx: ValidationContext) -> ValidationResult:
    rubric_path = (ctx.config_dir or ctx.root / "config") / spec["rubric"]
    rubric = yaml.safe_load(rubric_path.read_text(encoding="utf-8"))
    doc = ctx.path(spec["path"])
    if not doc.exists():
        return ValidationResult("llm_judge", "failed", f"no existe {ctx.fill(spec['path'])}")
    if ctx.llm is None or ctx.llm.dry_run:
        n = len(rubric["criteria"])
        return ValidationResult("llm_judge", "pending",
                                f"juez LLM no ejecutado en este modo ({n} criterios)")
    crit = "\n".join(f"- {c['id']}: {c['question']}" for c in rubric["criteria"])
    prompt = (f"Criterios:\n{crit}\n\nDocumento:\n<<<\n{doc.read_text(encoding='utf-8')}\n>>>\n"
              'Devuelve {"scores": {"<id>": 0|1}, "reasons": {"<id>": "..."}}')
    tier = spec.get("tier", "medium")
    res = ctx.llm.complete(tier, JUDGE_SYSTEM, prompt, max_tokens=800)
    match = re.search(r"\{.*\}", res.text, re.S)
    if not match:
        return ValidationResult("llm_judge", "failed", "el juez no devolvió JSON")
    parsed = json.loads(match.group(0))
    score = sum(int(v) for v in parsed["scores"].values())
    status = "passed" if score >= spec["min_score"] else "failed"
    return ValidationResult("llm_judge", status,
                            f"{score}/{len(rubric['criteria'])} (mínimo {spec['min_score']})",
                            {"reasons": parsed.get("reasons", {}), "model": res.model})
