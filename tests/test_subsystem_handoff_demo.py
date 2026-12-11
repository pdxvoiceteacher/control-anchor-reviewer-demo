"""Exercise the published entry point with only synthetic inputs."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]


def cli(*args):
    return subprocess.run(
        [sys.executable, "-S", "-B", str(ROOT / "ucc_custody_demo.py"), *args],
        capture_output=True, text=True, check=False, timeout=30,
    )


def fingerprint(value):
    serialized = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256((serialized + "\n").encode("utf-8")).hexdigest()


class HandoffDemoTests(unittest.TestCase):
    def test_exact_source_result_and_review_boundary_across_three_cases(self):
        run = cli("--json")
        self.assertEqual(run.returncode, 0, run.stderr)
        actual = json.loads(run.stdout)
        self.assertIs(actual["provider_invoked"], False)
        self.assertEqual(actual["authority_effect"], "NONE")
        self.assertEqual(actual["handoff"], "DEMO_HARNESS_NOT_NATIVE_INTEGRATION")
        rows = actual["cases"]
        self.assertEqual([r["case"] for r in rows], ["match", "mismatch", "missing"])
        self.assertEqual([r["ucc_rows"][0]["result"] for r in rows], ["PASS", "FAIL", "HOLD"])
        self.assertEqual(len({r["transaction_id"] for r in rows}), 3)
        self.assertEqual(len({r["ucc_rows"][0]["plan_sha256"] for r in rows}), 1)
        for case in rows:
            audit = case["reopen"]
            self.assertEqual(case["ucc_rows"][-1]["result"], "NOT_EXECUTED")
            self.assertEqual(audit["human_decision"], "PENDING")
            self.assertEqual(audit["package_verification"], "NOT_EXECUTED")
            self.assertEqual(audit["custody_chain"], "PASS")
            self.assertIs(audit["store_bytes_unchanged"], True)
            self.assertIs(audit["exact_source_and_receipt_bytes_match"], True)
            self.assertEqual(audit["source_sha256"], fingerprint(case["source"]))
            receipt = {"kind": "SYNTHETIC_UCC_DEMO_RESULT", "authority_effect": "NONE",
                       "rows": case["ucc_rows"]}
            self.assertEqual(audit["ucc_receipt_sha256"], fingerprint(receipt))
        self.assertNotIn("total", rows[2]["source"])
        self.assertEqual(rows[2]["ucc_rows"][0]["input_bindings"]["/source/total"],
                         {"present": False, "sha256": None})

    def test_select_single_case_and_explain_results_in_plain_text(self):
        run = cli("--case", "missing")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("missing  HOLD REQUIRED_INPUT_MISSING", run.stdout)
        self.assertIn("human review PENDING", run.stdout)
        self.assertNotIn("mismatch", run.stdout)
        self.assertIn("Temporary store removed.", run.stdout)

    def test_temporary_store_is_removed_and_unknown_case_refuses(self):
        with TemporaryDirectory() as scratch:
            import os
            bounds = {**os.environ, "TMPDIR": scratch, "TEMP": scratch, "TMP": scratch}
            command = [sys.executable, "-S", "-B", str(ROOT / "ucc_custody_demo.py"), "--case"]
            for case, expected in (("match", 0), ("unsupported", 2)):
                run = subprocess.run(command + [case], env=bounds, capture_output=True,
                                     text=True, check=False, timeout=30)
                self.assertEqual(run.returncode, expected, run.stderr)
                self.assertEqual(list(Path(scratch).iterdir()), [])
                if expected:
                    self.assertIn("invalid choice", run.stderr)
                    self.assertEqual(run.stdout, "")
