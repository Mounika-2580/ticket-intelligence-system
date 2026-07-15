"""
Phase 5 - Prompt Engineering.

Three prompting STYLES that all ask the LLM for the same 4 things:
  1. Issue Summary
  2. Suggested Solution
  3. Troubleshooting Steps
  4. Escalation Recommendation

Styles:
  - zero_shot : plain instruction, no examples
  - few_shot  : instruction + worked examples (teaches format by demonstration)
  - role      : strong persona/system prompt + instruction

Each function returns (system, prompt) so llm_client.generate can use both.
These templates are reused by the Streamlit app (Phase 8).
"""

# The 4 deliverables we always want back, in a consistent shape.
OUTPUT_FORMAT = (
    "Respond in exactly these 4 sections with these headers:\n"
    "ISSUE SUMMARY:\n"
    "SUGGESTED SOLUTION:\n"
    "TROUBLESHOOTING STEPS:\n"
    "ESCALATION RECOMMENDATION:"
)


def _ticket_block(ticket: dict) -> str:
    return (
        f"Product: {ticket.get('product', 'N/A')}\n"
        f"Category: {ticket.get('category', 'N/A')}\n"
        f"Priority: {ticket.get('priority', 'N/A')}\n"
        f"Customer message: {ticket.get('description', '')}"
    )


# ---------------------------------------------------------------- zero-shot
def zero_shot(ticket: dict):
    system = None
    prompt = (
        "You are helping a customer support team.\n"
        f"Analyse this support ticket and {OUTPUT_FORMAT}\n\n"
        f"{_ticket_block(ticket)}"
    )
    return system, prompt


# ---------------------------------------------------------------- few-shot
_EXAMPLE = (
    "EXAMPLE\n"
    "Product: Amazon Echo\nCategory: Technical issue\nPriority: High\n"
    "Customer message: My Echo won't connect to wifi and shows a red ring.\n"
    "ISSUE SUMMARY: Customer's Amazon Echo cannot connect to wifi (red ring).\n"
    "SUGGESTED SOLUTION: Reconnect the Echo to the network via the Alexa app.\n"
    "TROUBLESHOOTING STEPS: 1) Restart the Echo. 2) Confirm the wifi password. "
    "3) Re-add the device in the Alexa app. 4) Move it closer to the router.\n"
    "ESCALATION RECOMMENDATION: Escalate only if it still fails after re-setup.\n"
)


def few_shot(ticket: dict):
    system = None
    prompt = (
        "You are helping a customer support team. Follow the example's format exactly.\n\n"
        f"{_EXAMPLE}\n"
        "NOW DO THE SAME FOR THIS TICKET\n"
        f"{_ticket_block(ticket)}\n\n"
        f"{OUTPUT_FORMAT}"
    )
    return system, prompt


# ---------------------------------------------------------------- role
def role(ticket: dict):
    system = (
        "You are a Senior Customer Support AI assistant with 10 years of experience. "
        "You respond professionally, empathetically and concisely. "
        "You never invent product features and never expose confidential information."
    )
    prompt = (
        f"Handle the following support ticket. {OUTPUT_FORMAT}\n\n"
        f"{_ticket_block(ticket)}"
    )
    return system, prompt


STYLES = {"zero_shot": zero_shot, "few_shot": few_shot, "role": role}
