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


def evaluate_suite(
    baseline_results: list[str],
    candidate_results: list[str],
    *,
    max_p99_regression_pct: float = 15.0,
) -> dict[str, object]:
    """Evaluates a suite of named benchmarks, failing if any benchmark regresses."""
    cand_by_name = {json.loads(raw)["name"]: raw for raw in candidate_results}
    results: list[dict[str, object]] = []
    for base_raw in baseline_results:
        name = json.loads(base_raw)["name"]
        if name not in cand_by_name:
            raise KeyError(f"Missing candidate benchmark '{name}'")
        results.append(
            evaluate_regression(
                base_raw,
                cand_by_name[name],
                max_p99_regression_pct=max_p99_regression_pct,
            )
        )
    return {
        "passed": all(bool(r["passed"]) for r in results),
        "results": results,
    }


def format_markdown_report(suite_result: dict[str, object]) -> str:
    """Formats a suite regression result as a Markdown summary table."""
    lines = [
        "| Benchmark | Baseline p99 (ns) | Candidate p99 (ns) | Delta | Status |",
        "| :--- | ---: | ---: | ---: | :--- |",
    ]
    for r in suite_result["results"]:
        status = "PASS" if r["passed"] else "FAIL"
        lines.append(
            f"| {r['benchmark']} | {r['baselineP99Ns']} | {r['candidateP99Ns']} | {r['deltaPct']}% | {status} |"
        )
    return "\n".join(lines)
