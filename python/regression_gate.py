"""CI p99 regression gate comparing baseline vs candidate MicroBench JSON results."""

from __future__ import annotations

import json


def evaluate_regression(
    baseline_json: str,
    candidate_json: str,
    *,
    max_p99_regression_pct: float = 15.0,
) -> dict[str, object]:
    base = json.loads(baseline_json)
    cand = json.loads(candidate_json)

    base_p99 = max(1, int(base["p99Ns"]))
    cand_p99 = int(cand["p99Ns"])
    delta_pct = round(((cand_p99 - base_p99) / base_p99) * 100.0, 2)
    passed = delta_pct <= max_p99_regression_pct

    return {
        "benchmark": cand["name"],
        "baselineP99Ns": base_p99,
        "candidateP99Ns": cand_p99,
        "deltaPct": delta_pct,
        "passed": passed,
    }
