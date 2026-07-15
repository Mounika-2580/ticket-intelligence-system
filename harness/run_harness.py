"""
Phase 7 - Harness runner.

Ties together: eval dataset -> generate AI response (3 prompt versions) ->
score with evaluator -> regression test vs golden -> prompt-version comparison ->
error classification.

Run via:  python -c "exec(open('run_harness.py').read())"   (from harness/)
or import its functions from the Phase 7 notebook.
"""
import json
import os
import sys

import joblib

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.append(os.path.join(ROOT, "src"))
sys.path.append(os.path.join(ROOT, "harness"))

from llm_client import generate
from rag import KnowledgeBase
import evaluator as ev

# ---- load ML classifier (Phase 3) for the "Correct Category" criterion ----
_clf = joblib.load(os.path.join(ROOT, "models", "ticket_classifier.joblib"))
_le = joblib.load(os.path.join(ROOT, "models", "label_encoder.joblib"))
_kb = KnowledgeBase()


def predict_category(text):
    return _le.classes_[_clf.predict([text])[0]]


def get_context(ticket, top_k=3):
    q = f"{ticket.get('category','')} {ticket.get('product','')} {ticket['description']}"
    return _kb.context_string(q, top_k=top_k)[0]


# ---------- 3 prompt versions (to demonstrate prompt improvement) ----------
BUSINESS_RULES = open(os.path.join(ROOT, "context_package", "business_rules.md"),
                      encoding="utf-8").read()
SYS = open(os.path.join(ROOT, "context_package", "system_instructions.md"),
           encoding="utf-8").read()
SECT = "Respond in 4 sections: ISSUE SUMMARY, SUGGESTED SOLUTION, TROUBLESHOOTING STEPS, ESCALATION RECOMMENDATION."


def build(version, ticket, context):
    t = (f"Product: {ticket['product']} | Category: {ticket['category']} | "
         f"Priority: {ticket['priority']}\nMessage: {ticket['description']}")
    if version == "v1":  # zero-shot baseline: no context, no rules
        return None, f"Answer this support ticket. {SECT}\n\n{t}"
    if version == "v2":  # + retrieved context, no explicit rules
        return None, f"Use this documentation:\n{context}\n\nTicket:\n{t}\n\n{SECT}"
    # v3 production: role system + business rules + context
    return SYS, (f"Business rules you MUST follow:\n{BUSINESS_RULES}\n\n"
                 f"Documentation (ground facts only in this):\n{context}\n\nTicket:\n{t}\n\n{SECT}")


def evaluate_ticket(ticket, version="v3"):
    context = get_context(ticket)
    system, prompt = build(version, ticket, context)
    response = generate(prompt, system=system, temperature=0.2)
    pred = predict_category(ticket["description"])
    result = ev.evaluate(response, ticket, context, pred,
                         expected_cat=ticket["category"], expected_prio=ticket["priority"])
    result.update({"id": ticket["id"], "difficulty": ticket["difficulty"],
                   "version": version, "predicted_category": pred, "response": response})
    return result


def run_all(version="v3", dataset=None):
    dataset = dataset or json.load(open(os.path.join(ROOT, "harness", "eval_dataset.json"),
                                        encoding="utf-8"))
    return [evaluate_ticket(t, version) for t in dataset]


# ------------------------------- reporting --------------------------------
def scoreboard(results):
    print(f"{'ID':4s}{'diff':9s}{'score':>6s}  {'pass':5s} {'err_class':24s} pred_cat")
    for r in results:
        print(f"{r['id']:4s}{r['difficulty']:9s}{r['total_score']:6.1f}  "
              f"{'PASS' if r['passed'] else 'FAIL':5s} "
              f"{str(r['error_class'] or '-'):24s} {r['predicted_category']}")
    avg = sum(r["total_score"] for r in results) / len(results)
    pr = sum(r["passed"] for r in results) / len(results) * 100
    print(f"\nAverage score: {avg:.1f}/100   Pass rate: {pr:.0f}%")
    return avg


def regression_test(results, golden_path):
    """Compare current scores to saved golden scores; flag regressions."""
    if not os.path.exists(golden_path):
        json.dump({r["id"]: r["total_score"] for r in results},
                  open(golden_path, "w"), indent=2)
        print("No golden file -> saved current run as golden baseline.")
        return
    golden = json.load(open(golden_path))
    print(f"{'ID':4s}{'golden':>8s}{'now':>8s}{'delta':>8s}  status")
    for r in results:
        g = golden.get(r["id"])
        if g is None:
            continue
        d = r["total_score"] - g
        status = "OK" if d >= -5 else "REGRESSION"
        print(f"{r['id']:4s}{g:8.1f}{r['total_score']:8.1f}{d:+8.1f}  {status}")
