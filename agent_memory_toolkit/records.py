"""Input records and validation for the public JSONL schema."""
from dataclasses import dataclass
import json
import math
from pathlib import Path

FINISH_REASONS = {"stop", "length", "error", "incomplete"}


def string(value, field, *, allow_empty=False):
    if not isinstance(value, str) or (not allow_empty and not value.strip()):
        raise ValueError(f"{field} must be a {'string' if allow_empty else 'non-empty string'}")
    return value


def identifiers(value, field):
    if not isinstance(value, list):
        raise ValueError(f"{field} must be a list")
    items = tuple(string(item, field) for item in value)
    if len(set(items)) != len(items):
        raise ValueError(f"{field} contains duplicates")
    return items


def measurement(value, field, *, integer=False):
    if value is None:
        return None
    expected = (int,) if integer else (int, float)
    if type(value) not in expected or value < 0:
        raise ValueError(f"{field} must be a non-negative {'integer' if integer else 'number'}")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{field} must be finite")
    return value


@dataclass(frozen=True)
class Case:
    id: str
    group: str
    answer: str
    references: tuple[str, ...]
    finish_reason: str
    evidence_ids: tuple[str, ...] | None
    retrieved_ids: tuple[str, ...] | None
    prompt_tokens: int | None
    output_tokens: int | None
    latency_ms: float | None

    @classmethod
    def from_record(cls, row):
        if not isinstance(row, dict):
            raise ValueError("a record must be an object")
        case_id = string(row.get("id"), "id")
        refs = row.get("references")
        if not isinstance(refs, list) or not refs:
            raise ValueError("references must be a non-empty array")
        reason = string(row.get("finish_reason", "stop"), "finish_reason")
        if reason not in FINISH_REASONS:
            raise ValueError("unknown finish_reason")
        if ("evidence_ids" in row) != ("retrieved_ids" in row):
            raise ValueError("provide both evidence_ids and retrieved_ids")
        return cls(
            id=case_id,
            group=string(row.get("group", case_id), "group"),
            answer=string(row.get("answer"), "answer", allow_empty=True),
            references=tuple(string(ref, "reference") for ref in refs),
            finish_reason=reason,
            evidence_ids=identifiers(row["evidence_ids"], "evidence_ids") if "evidence_ids" in row else None,
            retrieved_ids=identifiers(row["retrieved_ids"], "retrieved_ids") if "retrieved_ids" in row else None,
            prompt_tokens=measurement(row.get("prompt_tokens"), "prompt_tokens", integer=True),
            output_tokens=measurement(row.get("output_tokens"), "output_tokens", integer=True),
            latency_ms=measurement(row.get("latency_ms"), "latency_ms"),
        )


def read_cases(path: Path):
    cases = []
    seen = set()
    with path.open(encoding="utf-8-sig") as file:
        for number, line in enumerate(file, 1):
            if not line.strip():
                continue
            try:
                case = Case.from_record(json.loads(line))
                if case.id in seen:
                    raise ValueError("duplicate id")
            except ValueError as exc:
                raise ValueError(f"line {number}: {exc}") from exc
            seen.add(case.id)
            cases.append(case)
    if not cases:
        raise ValueError("the JSONL file has no records")
    return cases
