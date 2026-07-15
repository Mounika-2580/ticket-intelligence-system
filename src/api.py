"""
Phase 9 - Deployment: REST API structure (FastAPI).

Demonstrates model loading + JSON request/response for the two core operations:
  POST /predict  -> ML category prediction
  POST /assist   -> RAG + LLM grounded response + harness score

Run:  uvicorn src.api:app --app-dir . --reload   (from project root)
Docs: http://127.0.0.1:8000/docs

If FastAPI isn't installed, this file still documents the exact API contract
(see the JSON examples at the bottom) for the conceptual deliverable.
"""
import os
import sys

import joblib

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(ROOT, "src"))
sys.path.append(os.path.join(ROOT, "harness"))

try:
    from fastapi import FastAPI
    from pydantic import BaseModel
    _HAS_FASTAPI = True
except ImportError:               # keep the module importable without fastapi
    _HAS_FASTAPI = False

# ------- load the trained model once at startup (Phase 3 / 9 deliverable) -----
_clf = joblib.load(os.path.join(ROOT, "models", "ticket_classifier.joblib"))
_le = joblib.load(os.path.join(ROOT, "models", "label_encoder.joblib"))


def predict(description: str):
    proba = _clf.predict_proba([description])[0]
    idx = int(proba.argmax())
    return {"category": _le.classes_[idx], "confidence": round(float(proba[idx]), 4)}


if _HAS_FASTAPI:
    app = FastAPI(title="Ticket Intelligence API", version="1.0")

    class PredictRequest(BaseModel):
        description: str

    class AssistRequest(BaseModel):
        product: str = "CloudDesk"
        category: str = "Technical issue"
        priority: str = "Medium"
        description: str

    @app.get("/health")
    def health():
        return {"status": "ok", "model": "logreg", "classes": list(_le.classes_)}

    @app.post("/predict")
    def predict_endpoint(req: PredictRequest):
        return predict(req.description)

    @app.post("/assist")
    def assist_endpoint(req: AssistRequest):
        from assistant import answer_ticket
        import evaluator as ev
        ticket = req.model_dump()
        response, hits = answer_ticket(ticket)
        context = "\n".join(h["text"] for h in hits)
        pred = predict(ticket["description"])
        score = ev.evaluate(response, ticket, context, pred["category"],
                            expected_cat=ticket["category"], expected_prio=ticket["priority"])
        return {"predicted_category": pred, "response": response,
                "harness_score": score["total_score"], "passed": score["passed"]}


# --------------------------- API CONTRACT (conceptual) -----------------------
API_EXAMPLES = {
    "POST /predict": {
        "request": {"description": "I was charged twice, error PAY-409."},
        "response": {"category": "Billing inquiry", "confidence": 0.95},
    },
    "POST /assist": {
        "request": {"product": "CloudDesk", "category": "Technical issue",
                    "priority": "Critical", "description": "SSO loops with AUTH-500."},
        "response": {"predicted_category": {"category": "Technical issue", "confidence": 0.88},
                     "response": "ISSUE SUMMARY: ...", "harness_score": 100.0, "passed": True},
    },
}

if __name__ == "__main__":
    import json
    print("Model loaded. Demo prediction:")
    print(predict("I want to cancel my subscription and stop billing"))
    print("\nAPI contract:")
    print(json.dumps(API_EXAMPLES, indent=2))
