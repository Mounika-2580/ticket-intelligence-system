# %% [markdown]
# # Phase 6 - Context Engineering & RAG (demo)
# Shows the full retrieval-augmented pipeline: chunk docs -> vectorize -> retrieve
# top-k -> feed as grounded context to the LLM (with system instructions +
# business rules). See context_package/ for the full Context Package.

# %%
import os
import sys

sys.path.append(os.path.abspath("../src"))
from rag import KnowledgeBase
from assistant import answer_ticket

# %% [markdown]
# ## 1. Build the knowledge base (chunk + vectorize the product docs)

# %%
kb = KnowledgeBase()
print(f"Indexed {len(kb.chunks)} chunks across areas:",
      sorted(set(c["area"] for c in kb.chunks)))

# %% [markdown]
# ## 2. Similarity search — see what gets retrieved for different questions

# %%
for q in ["I can't reset my password and my account is locked",
          "why was I billed twice",
          "how do I add a teammate to my account"]:
    print(f"\nQuery: {q}")
    for h in kb.retrieve(q, top_k=3):
        print(f"   {h['score']:.2f}  {h['area']} / {h['section']}")

# %% [markdown]
# ## 3. Full grounded response (RAG + business rules + system prompt)

# %%
ticket = {"product": "CloudDesk", "category": "Technical issue", "priority": "Critical",
          "description": "SSO login keeps looping and I see AUTH-500, my whole team is blocked."}
resp, hits = answer_ticket(ticket)
print("Retrieved context:")
for h in hits:
    print(f"   {h['score']:.2f} {h['area']}/{h['section']}")
print("\nGrounded response:\n", resp)
