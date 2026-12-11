"""First subsystem handoff demo: a synthetic UCC result enters local custody."""
from __future__ import annotations

import argparse
from base64 import b64decode
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from demo import FIXTURES, checked, file_digests, new_store, sha
from reviewer_output import scratch_parent
from triadicbrain.assurance.canonical import canonical_bytes
from triadicbrain.assurance.custody import verify_events
from triadicbrain.assurance.ucc_plan import execute_plan

PLAN = {
    "schema_id": "control-anchor.ucc-plan.v1",
    "plan_id": "PUBLIC-RECONCILIATION-DEMO",
    "version": 1,
    "steps": [
        {"id": "TOTAL", "title": "Match supplied component costs to supplied total",
         "kind": "executable", "phase": "result", "operation": "compare_total",
         "arguments": {"terms": ["/source/labor", "/source/materials"],
                       "right": "/source/total", "tolerance": "0.00"}},
        {"id": "REVIEW", "title": "Human review of underlying source",
         "kind": "human_procedure", "phase": "result", "operation": None,
         "arguments": {"procedure": "Check the original records before deciding."}},
    ],
}
TOTALS = {"match": "40.00", "mismatch": "40.01", "missing": None}


def _capture_case(root: Path, store: Path, case: str) -> dict:
    source = {"labor": "25.00", "materials": "15.00"}
    if TOTALS[case] is not None:
        source["total"] = TOTALS[case]
    source_bytes = canonical_bytes(source)
    rows = execute_plan(PLAN, {"source": source}, phase="result")
    # THIS harness bridges two public subsystems. The UCC output is captured
    # content, not a platform-authored observation or a human authority.
    receipt = {"kind": "SYNTHETIC_UCC_DEMO_RESULT",
               "authority_effect": "NONE", "rows": rows}
    receipt_bytes = canonical_bytes(receipt)
    source_path = root / f"{case}-source.json"
    receipt_path = root / f"{case}-receipt.json"
    source_path.write_bytes(source_bytes)
    receipt_path.write_bytes(receipt_bytes)
    prompt_path = root / "synthetic-task.txt"
    if not prompt_path.exists():
        prompt_path.write_bytes(b"Compare the supplied costs. Keep the result separate from approval.\n")
    transaction_id = f"TX-SYNTHETIC-UCC-{case.upper()}"
    checked("register", "--store", store, "--transaction-id", transaction_id,
            "--period-id", "SYNTHETIC-HANDOFF", "--use-case-id", "UCC-CUSTODY",
            "--system-id", "SYNTHETIC-OFFLINE", "--source-media-type", "application/json",
            "--model-identity", "SYNTHETIC-DETERMINISTIC-UCC-NO-MODEL",
            "--source-file", source_path, "--candidate-file", receipt_path,
            "--prompt-file", prompt_path, "--settings-file", FIXTURES / "settings.json",
            "--logical-time", "2026-12-11T00:00:01Z")
    before = file_digests(store)
    report = json.loads(checked("report", "--store", store, "--view", "transaction",
                                "--transaction-id", transaction_id))
    exact = report["raw_evidence"]
    for role, raw in (("original_source", source_bytes), ("candidate", receipt_bytes)):
        if (exact[role]["sha256"] != sha(raw) or
                b64decode(exact[role]["base64"], validate=True) != raw):
            raise RuntimeError("Handoff bytes did not match the reopened local record")
    custody = verify_events(report["audit_log"])
    creation = report["audit_log"][0]
    if (custody["transaction_id"] != transaction_id or creation["operation"] != "TRANSACTION_CREATED"
            or creation["output_digests"]["quarantine/source.bin"] != sha(source_bytes)
            or creation["output_digests"]["quarantine/candidate.bin"] != sha(receipt_bytes)):
        raise RuntimeError("The custody creation event did not bind the handoff")
    if file_digests(store) != before:
        raise RuntimeError("Read-only report altered the store")
    decision = report["human_decision"]["decision"]
    if (decision != "PENDING" or report["data_and_model_details"]["provider_invoked"] is not False
            or report["authority_effect"] != "NONE" or report["package_manifest"] is not None
            or report["verification"]["result"] != "NOT_EXECUTED"):
        raise RuntimeError("Unexpected review, provider or package outcome")
    return {
        "case": case, "transaction_id": transaction_id, "source": source,
        "ucc_rows": rows,
        "reopen": {
            "exact_source_and_receipt_bytes_match": True,
            "custody_chain": custody["result"],
            "source_sha256": exact["original_source"]["sha256"],
            "ucc_receipt_sha256": exact["candidate"]["sha256"],
            "human_decision": decision,
            "package_verification": report["verification"]["result"],
            "store_bytes_unchanged": True,
        },
    }


def demonstration(case: str = "all") -> dict:
    cases = tuple(TOTALS) if case == "all" else (case,)
    with TemporaryDirectory(dir=scratch_parent(), prefix="ucc-custody-demo-") as temp:
        root = Path(temp).resolve()
        store = root / "store"
        new_store(store)
        results = [_capture_case(root, store, item) for item in cases]
    return {
        "kind": "SYNTHETIC_SUBSYSTEM_HANDOFF",
        "handoff": "DEMO_HARNESS_NOT_NATIVE_INTEGRATION",
        "provider_invoked": False, "authority_effect": "NONE",
        "working_files": "TEMPORARY_STORE_REMOVED",
        "cases": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("all", *TOTALS), default="all")
    parser.add_argument("--json", action="store_true", help="include exact digests and UCC input bindings")
    args = parser.parse_args(argv)
    result = demonstration(args.case)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Demo 01: UCC check -> local custody -> read-only review")
        print("Synthetic inputs, no model, no decision. The demo itself connects the components.")
        for case in result["cases"]:
            lead = case["ucc_rows"][0]
            print(f"  {case['case']:<8} {lead['result']:<4} {lead['observation']}"
                  f" | exact receipt reopened | human review {case['reopen']['human_decision']}")
        print("Temporary store removed. No package was finalized or verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
