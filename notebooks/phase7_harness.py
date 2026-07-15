# %% [markdown]
# # Phase 7 - Harness Engineering (automated evaluation)
# Runs the eval dataset through the AI, scores each response on the weighted
# 100-point framework, does regression testing, compares prompt versions, and
# classifies errors. Engine = harness/evaluator.py, runner = harness/run_harness.py.

# %%
import json
import os
import sys

sys.path.append(os.path.abspath("../src"))
sys.path.append(os.path.abspath("../harness"))
import run_harness as H

# %% [markdown]
# ## 1. Run the full evaluation (9 tickets: easy/medium/complex)  [~2-3 min]

# %%
results = H.run_all("v3")
H.scoreboard(results)

# %% [markdown]
# ## 2. Weighted metric breakdown (avg across tickets)

# %%
for k in results[0]["weighted"]:
    print(f"  {k:20s} {sum(r['weighted'][k] for r in results)/len(results):.1f} / "
          f"{H.ev.WEIGHTS[k]}")

# %% [markdown]
# ## 3. Regression test vs golden baseline

# %%
H.regression_test(results, "../harness/golden_outputs.json")

# %% [markdown]
# ## 4. Error classification summary

# %%
from collections import Counter
errs = Counter(r["error_class"] or "PASS (no error)" for r in results)
for k, v in errs.items():
    print(f"  {v}x  {k}")

# %% [markdown]
# ## 5. Prompt-version comparison (v1 baseline vs v2 +context vs v3 production)
# Run on the complex tickets, where prompt engineering matters most.

# %%
ds = json.load(open("../harness/eval_dataset.json", encoding="utf-8"))
complex_t = [t for t in ds if t["difficulty"] == "complex"]
for v in ["v1", "v2", "v3"]:
    res = [H.evaluate_ticket(t, v) for t in complex_t]
    avg = sum(r["total_score"] for r in res) / len(res)
    print(f"  {v}: avg {avg:.1f}/100")
print("\nProduction uses v3 (role + business rules + retrieved context).")
