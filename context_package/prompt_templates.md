# Reusable Prompt Templates

Placeholders in {curly braces} are filled at runtime. Used by the app + harness.

## 1. Ticket Classification
```
Classify the following support ticket into exactly one category:
[Billing inquiry, Cancellation request, Product inquiry, Refund request, Technical issue].
Return only the category name.

Ticket: {ticket_text}
```

## 2. Ticket Summarization
```
Summarize this support ticket in 1-2 sentences, capturing the product and the
core problem. Do not add information that is not present.

Ticket: {ticket_text}
```

## 3. Root Cause Analysis
```
You are a technical analyst. Using ONLY the context below, identify the most
likely root cause of the customer's issue and cite which context supports it.
If the context is insufficient, say so.

Context:
{retrieved_context}

Ticket: {ticket_text}
```

## 4. Response Generation (production)
```
{system_instructions}

Business rules you must follow:
{business_rules}

Relevant documentation (use ONLY this to ground facts):
{retrieved_context}

Customer ticket:
Product: {product} | Category: {category} | Priority: {priority}
Message: {description}

Respond in 4 sections: ISSUE SUMMARY, SUGGESTED SOLUTION,
TROUBLESHOOTING STEPS, ESCALATION RECOMMENDATION.
```
