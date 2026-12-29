#!/usr/bin/env python3
"""Re-run held-out evaluation against the Task 02 baseline."""
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import baseline_assistant

kb = baseline_assistant.load_knowledge_base(ROOT / "inputs" / "practice-data.csv")
test_path = ROOT / "evaluation" / "held-out-questions.csv"
results = []

with open(test_path, newline="", encoding="utf-8") as f:
    for test in csv.DictReader(f):
        observed = baseline_assistant.answer(test["question"], test["intent"] or None, kb)
        evidence = ";".join(observed.get("evidence", []))
        passed = (
            observed.get("status") == test["expected_status"]
            and observed.get("action") == test["expected_action"]
            and observed.get("response") == test["expected_response"]
            and evidence == test["expected_evidence"]
        )
        results.append({
            "test_id": test["test_id"],
            "scenario": test["scenario"],
            "held_out_question": test["question"] or "[EMPTY]",
            "expected_action": test["expected_action"],
            "observed_action": observed.get("action", ""),
            "expected_response": test["expected_response"],
            "observed_response": observed.get("response", ""),
            "expected_evidence": test["expected_evidence"] or "None",
            "observed_evidence": evidence or "None",
            "result": "PASS" if passed else "FAIL",
            "notes": test["purpose"] + (" All checks matched." if passed else " One or more expected/observed fields differed.")
        })

out = ROOT / "evaluation" / "evaluation-table.csv"
with open(out, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
    writer.writeheader()
    writer.writerows(results)

passed = sum(r["result"] == "PASS" for r in results)
summary = {
    "baseline": "Task 02 baseline_assistant.py",
    "held_out_tests": len(results),
    "passed": passed,
    "failed": len(results) - passed,
    "strict_match_rate_percent": round(passed / len(results) * 100, 1),
    "scoring_rule": "PASS requires matching status, action, response text, and evidence ID."
}
(ROOT / "evaluation" / "evaluation-summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
for r in results:
    print(r["test_id"], r["result"], "-", r["scenario"])
