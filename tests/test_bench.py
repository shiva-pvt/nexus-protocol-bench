"""End-to-end tests compiling Java MicroBench, running it, and checking Python regression gate."""

from pathlib import Path
import subprocess
import tempfile
import unittest

from regression_gate import evaluate_regression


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


if __name__ == "__main__":
    unittest.main()
