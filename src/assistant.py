"""
Phase 6 - Production response generator (RAG + Context Engineering).

Combines: system instructions + business rules + retrieved documentation +
the customer ticket -> a grounded, policy-compliant response from the LLM.
This is the function the Streamlit app (Phase 8) and harness (Phase 7) call.
"""
import os

from llm_client import generate
from rag import KnowledgeBase

_CTX_DIR = os.path.join(os.path.dirname(__file__), "..", "context_package")


def _read(name):
    return open(os.path.join(_CTX_DIR, name), encoding="utf-8").read()


SYSTEM_INSTRUCTIONS = _read("system_instructions.md")
BUSINESS_RULES = _read("business_rules.md")

_kb = None


def get_kb():
    """Lazy singleton so we build the index only once."""
    global _kb
    if _kb is None:
        _kb = KnowledgeBase()
    return _kb


def answer_ticket(ticket: dict, top_k: int = 3, temperature: float = 0.2):
    """Return (response_text, retrieved_hits) for a ticket dict with keys
    product, category, priority, description."""
    kb = get_kb()
    query = f"{ticket.get('category','')} {ticket.get('product','')} {ticket.get('description','')}"
    context, hits = kb.context_string(query, top_k=top_k)

    prompt = (
        f"Business rules you MUST follow:\n{BUSINESS_RULES}\n\n"
        f"Relevant documentation (ground all facts ONLY in this):\n{context}\n\n"
        f"Customer ticket:\n"
        f"Product: {ticket.get('product','N/A')} | Category: {ticket.get('category','N/A')} | "
        f"Priority: {ticket.get('priority','N/A')}\n"
        f"Message: {ticket.get('description','')}\n\n"
        "Output ONLY the four sections below, each starting with its EXACT header "
        "in capitals followed by a colon, with content on the same or next line. "
        "Do NOT include any reasoning, thinking, preamble, or closing remarks.\n\n"
        "ISSUE SUMMARY:\nSUGGESTED SOLUTION:\nTROUBLESHOOTING STEPS:\n"
        "ESCALATION RECOMMENDATION:"
    )
    # generous token budget so all 4 sections fit even for a verbose model
    response = generate(prompt, system=SYSTEM_INSTRUCTIONS, temperature=temperature,
                        max_tokens=1100)
    return response, hits


if __name__ == "__main__":
    t = {"product": "CloudDesk", "category": "Billing inquiry", "priority": "High",
         "description": "I was charged twice this month and see error PAY-409 on my invoice."}
    resp, hits = answer_ticket(t)
    print("RETRIEVED:")
    for h in hits:
        print(f"  {h['score']:.2f} {h['area']}/{h['section']}")
    print("\nRESPONSE:\n", resp)
