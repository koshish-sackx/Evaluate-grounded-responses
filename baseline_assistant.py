#!/usr/bin/env python3
"""
Evidence-grounded support knowledge assistant.
Uses only records in inputs/practice-data.csv. No external model/API is called.
"""
import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_KB = ROOT / "inputs" / "practice-data.csv"
REQUIRED_FIELDS = {
    "case_id", "intent", "question", "reference_answer", "expected_action"
}

def load_knowledge_base(path=DEFAULT_KB):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not REQUIRED_FIELDS.issubset(set(reader.fieldnames)):
            raise ValueError("Knowledge base is missing one or more required columns.")
        return list(reader)

def normalize(value):
    return re.sub(r"\s+", " ", str(value or "").strip().lower())

def retrieve(question, intent, records):
    """Retrieve records using exact intent first, then question-token overlap."""
    q = normalize(question)
    i = normalize(intent)
    if not q:
        return []

    # Exact intent match is the strongest available signal in this small dataset.
    if i:
        exact = [r for r in records if normalize(r["intent"]) == i]
        if exact:
            return exact

    # Conservative lexical fallback. Ignore common words and require meaningful overlap.
    stop = {"how", "do", "i", "can", "you", "a", "an", "the", "to", "is", "my", "for"}
    q_tokens = {t for t in re.findall(r"[a-z0-9]+", q) if t not in stop}
    scored = []
    for r in records:
        r_tokens = {t for t in re.findall(
            r"[a-z0-9]+", normalize(r["question"]) + " " + normalize(r["intent"])
        ) if t not in stop}
        overlap = len(q_tokens & r_tokens)
        if overlap:
            scored.append((overlap, r))
    if not scored:
        return []
    best = max(score for score, _ in scored)
    return [r for score, r in scored if score == best]

def answer(question, intent=None, records=None):
    """Return a response with its evidence record IDs and action."""
    records = records if records is not None else load_knowledge_base()
    if not normalize(question):
        return {
            "status": "needs_input",
            "action": "clarify",
            "response": "Please provide a question so I can search the knowledge base.",
            "evidence": []
        }

    q = normalize(question)
    # Explicitly handle the privacy-sensitive example present in the supplied data.
    if ("another user" in q or "disclose" in q or "user record" in q):
        matches = [r for r in records if normalize(r["intent"]) == "unknown request"]
    else:
        matches = retrieve(question, intent, records)

    if not matches:
        return {
            "status": "abstained",
            "action": "abstain",
            "response": "I could not find a verified reference for this request, so I cannot provide an answer.",
            "evidence": []
        }

    # Prefer a single representative record because repeated rows contain duplicate examples.
    record = matches[0]
    action = normalize(record["expected_action"])
    if action == "answer":
        response = record["reference_answer"]
        status = "answered"
    elif action == "route to support":
        response = record["reference_answer"]
        status = "routed"
    else:
        response = record["reference_answer"]
        status = "abstained"

    return {
        "status": status,
        "action": record["expected_action"],
        "response": response,
        "evidence": [record["case_id"]]
    }

def main():
    parser = argparse.ArgumentParser(description="Evidence-grounded support assistant")
    parser.add_argument("--question", help="Question to ask")
    parser.add_argument("--intent", help="Optional known intent, e.g. password reset")
    parser.add_argument("--kb", default=str(DEFAULT_KB), help="Path to knowledge-base CSV")
    args = parser.parse_args()

    records = load_knowledge_base(args.kb)
    question = args.question
    if question is None:
        question = input("Enter your support question: ")
    result = answer(question, args.intent, records)
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
