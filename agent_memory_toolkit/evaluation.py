"""Strict answer metrics, evidence metrics, and paired group bootstrap."""
from collections import Counter, defaultdict
import random
import re
from statistics import mean
import unicodedata
from collections.abc import Iterable

from .records import Case


def _tokens(text):
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold())


def _answer_score(answer, references):
    prediction = _tokens(answer)
    if not prediction:
        return 0.0, False
    ref_tokens = [_tokens(ref) for ref in references]
    overlap = [sum((Counter(prediction) & Counter(ref)).values()) for ref in ref_tokens]
    f1 = max((2 * hits / (len(prediction) + len(ref)) for hits, ref in zip(overlap, ref_tokens)))
    return f1, prediction in ref_tokens


def _metrics(case):
    status = case.finish_reason
    if status == "stop" and not case.answer.strip():
        status = "empty"
    f1, exact = _answer_score(case.answer, case.references) if status == "stop" else (0.0, False)
    row = {
        "id": case.id, "group": case.group, "answer_status": status,
        "token_f1": f1, "exact_match": exact,
        "prompt_tokens": case.prompt_tokens, "output_tokens": case.output_tokens,
        "latency_ms": case.latency_ms, "evidence_recall": None,
        "all_evidence_recall": None, "reciprocal_rank": None,
    }
    if case.evidence_ids:
        evidence = set(case.evidence_ids)
        ranks = [i for i, doc in enumerate(case.retrieved_ids, 1) if doc in evidence]
        row.update(
            evidence_recall=len(ranks) / len(evidence),
            all_evidence_recall=len(ranks) == len(evidence),
            reciprocal_rank=1 / ranks[0] if ranks else 0.0,
        )
    return row


def _index(cases):
    items = {}
    for case in cases:
        if case.id in items:
            raise ValueError("duplicate case id")
        items[case.id] = case
    if not items:
        raise ValueError("at least one case is required")
    return items


def evaluate(cases: Iterable[Case], *, include_cases=False):
    """Return per-run metrics. Unlabeled evidence cases are excluded from evidence means."""
    rows = [_metrics(case) for case in _index(cases).values()]
    fields = ("token_f1", "exact_match", "evidence_recall", "all_evidence_recall",
              "reciprocal_rank", "prompt_tokens", "output_tokens", "latency_ms")
    summary = {"questions": len(rows), "answer_status": dict(Counter(r["answer_status"] for r in rows))}
    for field in fields:
        values = [r[field] for r in rows if r[field] is not None]
        summary[field] = {"mean": mean(values) if values else None, "n": len(values)}
    return {"summary": summary, "cases": rows} if include_cases else {"summary": summary}


def compare(baseline: Iterable[Case], candidate: Iterable[Case], *, resamples=2000, seed=42, include_cases=False):
    """Compare matched cases. The interval resamples groups with a question-weighted mean."""
    if type(resamples) is not int or resamples < 1:
        raise ValueError("resamples must be a positive integer")
    before, after = _index(baseline), _index(candidate)
    if before.keys() != after.keys():
        raise ValueError("baseline and candidate must have the same case IDs")
    groups = defaultdict(list)
    rows = []
    for key, left in before.items():
        right = after[key]
        if (left.group != right.group
            or set(left.references) != set(right.references)
            or (left.evidence_ids is None) != (right.evidence_ids is None)
            or set(left.evidence_ids or ()) != set(right.evidence_ids or ())):
            raise ValueError("paired cases must share groups, references, and evidence labels")
        start, end = _metrics(left), _metrics(right)
        delta = end["token_f1"] - start["token_f1"]
        rows.append({"id":key, "group":left.group, "baseline_f1":start["token_f1"],
                     "candidate_f1":end["token_f1"], "delta_f1":delta})
        groups[left.group].append(delta)
    clusters = [(sum(deltas), len(deltas)) for _, deltas in sorted(groups.items())]
    rng = random.Random(seed)
    interval = None
    if len(clusters) > 1:
        distribution = []
        for _ in range(resamples):
            sample = rng.choices(clusters, k=len(clusters))
            distribution.append(sum(s for s, _ in sample) / sum(n for _, n in sample))
        distribution.sort()
        interval = [distribution[int(r * (resamples - 1))] for r in (.025, .975)]
    changes = Counter("improved" if r["delta_f1"] > 0 else "degraded" if r["delta_f1"] < 0 else "unchanged"
                      for r in rows)
    summary = {
        "questions": len(rows), "groups": len(groups),
        "baseline_token_f1": mean(r["baseline_f1"] for r in rows),
        "candidate_token_f1": mean(r["candidate_f1"] for r in rows),
        "paired_token_f1_delta": mean(r["delta_f1"] for r in rows),
        "paired_bootstrap_ci95": interval, "resamples": resamples, "seed": seed,
        "outcomes": {key: changes[key] for key in ("improved", "degraded", "unchanged")},
    }
    return {"summary": summary, "cases": rows} if include_cases else {"summary": summary}
