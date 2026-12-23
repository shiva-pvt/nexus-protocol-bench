"""End-to-end tests compiling Java MicroBench, running it, and checking Python regression gate."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))

from regression_gate import evaluate_regression, evaluate_suite, format_markdown_report


class TestNexusProtocolBench(unittest.TestCase):
    def test_java_harness_compiles_runs_and_passes_regression_gate(self) -> None:
        root = Path(__file__).resolve().parent.parent
        java_src = root / "src" / "dev" / "shiva" / "nexus" / "MicroBench.java"

        with tempfile.TemporaryDirectory() as tmpdir:
            subprocess.run(["javac", "-d", tmpdir, str(java_src)], check=True)
            out = subprocess.check_output(
                ["java", "-cp", tmpdir, "dev.shiva.nexus.MicroBench"],
                text=True,
            ).strip()

        gate_ok = evaluate_regression(out, out, max_p99_regression_pct=10.0)
        self.assertTrue(gate_ok["passed"])
        self.assertEqual(gate_ok["deltaPct"], 0.0)

        regressed = '{"name":"fnv1a-64-hash-4kb","p99Ns":2000}'
        baseline = '{"name":"fnv1a-64-hash-4kb","p99Ns":1000}'
        gate_fail = evaluate_regression(baseline, regressed, max_p99_regression_pct=15.0)
        self.assertFalse(gate_fail["passed"])

    def test_evaluate_suite_detects_single_regression_and_missing_bench(self) -> None:
        base = [
            '{"name":"encode","p99Ns":1000}',
            '{"name":"decode","p99Ns":1000}',
        ]
        cand_ok = [
            '{"name":"encode","p99Ns":1050}',
            '{"name":"decode","p99Ns":1100}',
        ]
        self.assertTrue(evaluate_suite(base, cand_ok, max_p99_regression_pct=15.0)["passed"])

        cand_reg = [
            '{"name":"encode","p99Ns":1050}',
            '{"name":"decode","p99Ns":1500}',
        ]
        self.assertFalse(evaluate_suite(base, cand_reg, max_p99_regression_pct=15.0)["passed"])

        with self.assertRaises(KeyError):
            evaluate_suite(base, ['{"name":"encode","p99Ns":1000}'])

    def test_format_markdown_report(self) -> None:
        suite = evaluate_suite(
            ['{"name":"encode","p99Ns":1000}'],
            ['{"name":"encode","p99Ns":1050}'],
        )
        md = format_markdown_report(suite)
        self.assertIn("| encode | 1000 | 1050 | 5.0% | PASS |", md)


if __name__ == "__main__":
    unittest.main()
