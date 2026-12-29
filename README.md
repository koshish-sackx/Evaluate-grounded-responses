# Task 03 — Evaluate Grounded Responses

## Project information
**Organisation:** Swynex Technologies  
**Internship:** Artificial Intelligence Internship  
**Task:** Curriculum V2 / Task 03 — Evaluate Grounded Responses  
**Project type:** Fictional synthetic support-assistant evaluation

## Objective
Evaluate the Task 02 support knowledge assistant by running held-out questions, including unknown requests, and scoring whether the assistant's observed response matches the expected action, response, status, and evidence.

## Project files
- `baseline_assistant.py` — copy of the Task 02 assistant being evaluated.
- `inputs/practice-data.csv` — supplied practice dataset (24 records, five fields).
- `inputs/data-dictionary.csv` — supplied field definitions.
- `inputs/mock-input.json` — supplied JSON representation.
- `evaluation/evaluation-table.csv` — main required evaluation table.
- `evaluation/evaluation-summary.json` — score summary.
- `evaluation/run_evaluation.py` — reproducible evaluation runner.
- `evaluation/held-out-questions.csv` — synthetic held-out test questions and expected outcomes.
- `reports/README.md` — this report.

## Baseline and evaluation method
The baseline is the assistant developed for Task 02. The evaluator loads the supplied CSV knowledge base and sends five held-out questions to the baseline. These held-out questions are synthetic and are not copied as rows from the practice data. They cover:
1. Password-reset paraphrase.
2. Billing/invoice paraphrase.
3. Privacy-related request for another user's information.
4. An unrelated unsupported question.
5. Empty input.

For each test, the observed result is compared with the documented expected status, action, response text, and evidence record ID. A test is marked PASS only if all four match. A failure is retained and reported rather than being silently corrected.

## Results
- Knowledge-base records: 24
- Held-out tests: 5
- Passed: 5
- Failed: 0
- Strict exact-match rate: 100.0%

See `evaluation/evaluation-table.csv` for case-level expected and observed results and `evaluation/evaluation-summary.json` for the totals.

## How to reproduce
Requires Python 3. No third-party packages are needed.

From the project root, run:

```bash
python3 evaluation/run_evaluation.py
```

The script writes/updates `evaluation/evaluation-table.csv` and `evaluation/evaluation-summary.json`.

## Data fields
The original field names are preserved: `case_id`, `intent`, `question`, `reference_answer`, and `expected_action`. The data dictionary states that `case_id` is a synthetic identifier and must be preserved as text. No missing values in the supplied inputs are silently replaced.

## Assumptions
- The supplied records are synthetic practice data, not real customer or student records.
- The Task 02 assistant is the system under evaluation.
- Held-out questions and expected outcomes were authored as clearly labelled synthetic evaluation cases.
- Expected answers are limited to information supported by the supplied knowledge base.
- Repeated records are duplicates of the same three example patterns, not independent policy coverage.

## Limitations
- The baseline is a deterministic Python retrieval prototype, not a trained or hosted language model.
- Retrieval uses intent matching and simple lexical overlap; it is not semantic retrieval.
- Five held-out cases provide a small demonstration, not a statistically representative benchmark.
- The dataset covers only password reset, billing question, and unknown request examples. It cannot validate broader support topics.
- Passing a test demonstrates agreement with this synthetic test's expected outcome, not production readiness.

## Safety and submission hygiene
Only the supplied synthetic practice data and labelled synthetic held-out questions are used. No credentials, API keys, personal information, real accounts, or production systems are accessed.
