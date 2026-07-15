# %% [markdown]
# # Phase 5 - Generative AI Integration (local Ollama / llama3.2)
# We generate 4 things for a ticket - summary, solution, troubleshooting steps,
# escalation - using THREE prompt styles (zero-shot, few-shot, role) and compare.

# %%
import os
import sys

sys.path.append(os.path.abspath("../src"))
from llm_client import generate, is_available
from prompts import STYLES

print("Ollama available:", is_available())

# %% [markdown]
# ## A sample ticket to analyse

# %%
ticket = {
    "product": "Nest Thermostat",
    "category": "Technical issue",
    "priority": "High",
    "description": ("My Nest Thermostat keeps disconnecting from wifi every few "
                    "hours and the app shows 'offline'. I've rebooted it twice."),
}
for k, v in ticket.items():
    print(f"{k:12s}: {v}")

# %% [markdown]
# ## Run all three prompt styles and compare

# %%
outputs = {}
for name, builder in STYLES.items():
    system, prompt = builder(ticket)
    print(f"\n{'='*70}\n STYLE: {name.upper()}\n{'='*70}")
    out = generate(prompt, system=system, temperature=0.2)
    outputs[name] = out
    print(out)

# %% [markdown]
# ## Quick comparison summary
# (length + whether all 4 required sections are present)

# %%
sections = ["ISSUE SUMMARY", "SUGGESTED SOLUTION", "TROUBLESHOOTING STEPS",
            "ESCALATION RECOMMENDATION"]
print(f"{'style':12s} {'chars':>6s}  sections_found")
for name, out in outputs.items():
    found = sum(s in out.upper() for s in sections)
    print(f"{name:12s} {len(out):6d}  {found}/4")

print("\nObservation: role/few-shot usually follow the 4-section format most "
      "reliably; zero-shot is shortest but can skip sections. We use the ROLE "
      "style (with business rules) as the production prompt in Phase 6.")
