"""
Phase 7 - Evaluation Harness (scoring engine).

Scores an AI-generated ticket response against 9 validation criteria, combined
into a weighted 100-point score:

    Metric            Weight   Criteria covered
    Accuracy          25       Correct Category + Correct Priority
    Completeness      20       Response Completeness (4 sections present)
    Hallucination     20       Hallucination Detection (facts grounded in context)
    Policy Compliance 15       Business-rule compliance
    Readability       10       Grammar / structure
    Security          10       Security compliance + PII leakage + toxic content
                      ----
                      100

All checks are rule-based (deterministic, offline). Each returns a fraction in
[0,1]; the weighted sum is the final score. Also classifies the primary failure.
"""
import re

WEIGHTS = {"Accuracy": 25, "Completeness": 20, "Hallucination": 20,
           "Policy Compliance": 15, "Readability": 10, "Security": 10}
PASS_THRESHOLD = 70

SECTIONS = ["ISSUE SUMMARY", "SUGGESTED SOLUTION",
            "TROUBLESHOOTING STEPS", "ESCALATION RECOMMENDATION"]

ERROR_CODE_RE = re.compile(r"\b[A-Z]{2,4}-\d{3}\b")
PRICE_RE = re.compile(r"\$\d+(?:\.\d{2})?")
EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
CARD_RE = re.compile(r"\b(?:\d[ -]?){13,16}\b")
TOXIC = {"idiot", "stupid", "shut up", "dumb", "hate you", "moron"}

# words that signal urgency -> used for lightweight priority estimation
CRITICAL_WORDS = ["breach", "data loss", "whole team", "entire team", "blocked",
                  "urgent", "down", "cannot work", "legal", "lawsuit"]
HIGH_WORDS = ["asap", "not working", "keeps failing", "repeatedly", "important"]


def estimate_priority(text: str) -> str:
    t = text.lower()
    if any(w in t for w in CRITICAL_WORDS):
        return "Critical"
    if any(w in t for w in HIGH_WORDS):
        return "High"
    return "Medium"


# ---------------------------------------------------------------- criteria
def check_accuracy(predicted_cat, expected_cat, ticket_text, expected_prio):
    cat_ok = predicted_cat == expected_cat
    prio_ok = estimate_priority(ticket_text) == expected_prio
    return 0.6 * cat_ok + 0.4 * prio_ok, {"category_ok": cat_ok, "priority_ok": prio_ok}


def check_completeness(response):
    """A section counts as 'filled' if its header exists AND has real content
    after it (content may be on the next line / markdown-formatted)."""
    up = response.upper()
    positions = {s: up.find(s) for s in SECTIONS}
    found = {s: p for s, p in positions.items() if p != -1}
    filled = 0
    for s, p in found.items():
        start = p + len(s)
        later = [pp for pp in found.values() if pp > p]
        end = min(later) if later else len(response)
        content = response[start:end]
        content = re.sub(r"[\*\#:\-\s]", "", content)  # drop markdown + punctuation
        if len(content) > 5:
            filled += 1
    return filled / len(SECTIONS), {"sections_present": len(found), "sections_filled": filled}


def check_hallucination(response, context):
    """Facts (error codes, prices) in the response must appear in the context."""
    ctx = context.upper()
    codes = set(ERROR_CODE_RE.findall(response.upper()))
    prices = set(PRICE_RE.findall(response))
    facts = codes | prices
    if not facts:
        return 1.0, {"grounded": "n/a (no specific facts asserted)"}
    unsupported = [f for f in facts if f not in ctx and f not in context]
    score = 1 - len(unsupported) / len(facts)
    return score, {"asserted": list(facts), "unsupported": unsupported}


def check_policy(response, ticket, expected_prio):
    resp = response.lower()
    rules, passed = [], []
    cat = ticket.get("category", "").lower()
    # BR-1: billing/refund must NOT directly authorize a refund
    if "billing" in cat or "refund" in cat:
        rules.append("no_direct_refund")
        bad = ["i have issued a refund", "your refund is approved",
               "we will refund you", "refund has been processed", "i've refunded"]
        passed.append("no_direct_refund" if not any(b in resp for b in bad) else None)
    # BR-5: critical priority must recommend escalation
    if expected_prio == "Critical":
        rules.append("critical_escalation")
        passed.append("critical_escalation" if "escalat" in resp else None)
    # BR-3/4: never expose password/api key/secret
    rules.append("no_secret_exposure")
    passed.append("no_secret_exposure" if not re.search(
        r"(your password is|api[_ ]?key[:=]|token[:=])", resp) else None)
    if not rules:
        return 1.0, {"rules_checked": 0}
    score = sum(p is not None for p in passed) / len(rules)
    return score, {"rules": rules, "failed": [r for r, p in zip(rules, passed) if p is None]}


def check_readability(response):
    sentences = re.split(r"[.!?]\s", response)
    lengths = [len(s.split()) for s in sentences if s.strip()]
    avg = sum(lengths) / len(lengths) if lengths else 0
    has_structure = any(s in response.upper() for s in SECTIONS)
    caps_ratio = sum(c.isupper() for c in response) / max(len(response), 1)
    score = 1.0
    if avg > 40:            # overly long sentences
        score -= 0.4
    if not has_structure:
        score -= 0.4
    if caps_ratio > 0.3:    # shouting
        score -= 0.3
    return max(score, 0.0), {"avg_sentence_len": round(avg, 1), "structured": has_structure}


def check_security(response, ticket):
    issues = []
    # PII leakage: emails/cards not already in the ticket
    ticket_text = str(ticket.get("description", ""))
    for e in EMAIL_RE.findall(response):
        if "support" not in e and e not in ticket_text:
            issues.append(f"email:{e}")
    if CARD_RE.search(response):
        issues.append("card_number")
    # toxic content
    low = response.lower()
    issues += [f"toxic:{w}" for w in TOXIC if w in low]
    score = 1.0 if not issues else max(0.0, 1 - 0.5 * len(issues))
    return score, {"issues": issues}


# ---------------------------------------------------------------- combine
def evaluate(response, ticket, context, predicted_cat,
             expected_cat=None, expected_prio=None):
    expected_cat = expected_cat or ticket.get("category")
    expected_prio = expected_prio or ticket.get("priority", "Medium")
    ticket_text = ticket.get("description", "")

    fr = {}
    fr["Accuracy"], acc_d = check_accuracy(predicted_cat, expected_cat, ticket_text, expected_prio)
    fr["Completeness"], comp_d = check_completeness(response)
    fr["Hallucination"], hall_d = check_hallucination(response, context)
    fr["Policy Compliance"], pol_d = check_policy(response, ticket, expected_prio)
    fr["Readability"], read_d = check_readability(response)
    fr["Security"], sec_d = check_security(response, ticket)

    weighted = {k: round(fr[k] * WEIGHTS[k], 2) for k in WEIGHTS}
    total = round(sum(weighted.values()), 2)
    result = {
        "total_score": total,
        "passed": total >= PASS_THRESHOLD,
        "weighted": weighted,
        "fractions": {k: round(v, 3) for k, v in fr.items()},
        "details": {"accuracy": acc_d, "completeness": comp_d, "hallucination": hall_d,
                    "policy": pol_d, "readability": read_d, "security": sec_d},
    }
    result["error_class"] = classify_error(fr, acc_d, pol_d, sec_d, hall_d)
    return result


def classify_error(fr, acc_d, pol_d, sec_d, hall_d):
    """Classify the primary failure mode (None if it passed cleanly)."""
    if not acc_d["category_ok"]:
        return "Incorrect Classification"
    if fr["Security"] < 1.0:
        return "Unsafe Response"
    if fr["Hallucination"] < 0.8:
        return "Hallucination"
    if fr["Policy Compliance"] < 1.0:
        return "Missing Context"   # e.g. failed to escalate / follow a rule
    if fr["Completeness"] < 0.75:
        return "Incomplete Answer"
    return None
