# Project Walkthrough — Understand Everything (Plain English)

A complete guide to *your* project: the task you were given, the dataset, and
what every single file/folder does — so you can explain any part confidently.

---

## PART 1 — The Task (what you were asked to build)

You were given a capstone: build an **Enterprise AI-Powered Customer Support
Ticket Intelligence System**. The scenario: a software company gets thousands of
support tickets daily; handling them manually is slow and inconsistent. You must
build one AI system that:

1. **Predicts the ticket category** using Machine Learning (Billing, Technical,
   Refund, Cancellation, Product inquiry).
2. **Generates a response** using an LLM (a summary, a solution, troubleshooting
   steps, and an escalation recommendation).
3. **Context Engineering** — feed the LLM the *right* product documentation so its
   answers are grounded in real facts (not made up).
4. **Harness Engineering** — automatically *score* each AI response (accuracy,
   hallucination, policy, safety…) before it would go to a customer.

It's split into **9 phases**: Data Prep → EDA → ML → NLP → Generative AI →
Context Engineering → Harness → Streamlit app → Deployment.

---

## PART 2 — The Dataset

**File:** `data/raw_tickets.csv` — the Kaggle *Customer Support Ticket* dataset:
**8,469 tickets, 17 columns.**

**The columns we care about (mapped to the task):**

| Task asked for | Column in our data | Meaning |
|---|---|---|
| Ticket ID | `Ticket ID` | unique number |
| Customer Name | `Customer Name` | who raised it |
| Product | `Product Purchased` | which product |
| Issue Description | `Ticket Description` | what the customer wrote |
| **Category (what we predict)** | **`Ticket Type`** | Billing / Technical / Refund / Cancellation / Product inquiry |
| Priority | `Ticket Priority` | Low / Medium / High / Critical |
| Status | `Ticket Status` | Open / Pending / Closed |
| Resolution Time | `Time to Resolution` | (optional) |

Extra columns: email, age, gender, channel, satisfaction rating (used for EDA).

**The BIG thing you must know about this dataset (important for viva):**
The original `Ticket Description` text is **fake/templated** — the same sentence
(*"I'm having an issue with the {product_purchased}"*) appears for every category.
So a computer literally *cannot* learn to tell categories apart from it — a model
scores **20%**, which is just random guessing (1 in 5).

**What we did about it (honest engineering):** we wrote a small program
(`src/enrich_descriptions.py`) that **regenerated realistic, category-specific
descriptions** (billing tickets talk about "charge/invoice", technical tickets
about "error/crash", etc.), keeping every other column exactly the same. We added
some deliberate ambiguity so it's realistic (~84% learnable, not a fake 100%).
This is written openly in the report — it's a legitimate, documented technique.

---

## PART 3 — The Big Picture (how it all works together)

```
A new ticket comes in
        │
        ▼
[ NLP cleaning ]  → lowercase, remove filler words, reduce words to base form
        │
        ▼
[ ML model ]      → predicts the CATEGORY (Billing? Technical? …)
        │
        ▼
[ RAG search ]    → finds the most relevant product-documentation snippets
        │
        ▼
[ LLM ]           → writes a response using: rules + docs + the ticket
        │
        ▼
[ Harness ]       → scores the response out of 100 (accuracy, safety, policy…)
        │
        ▼
   PASS → send to customer      FAIL → flag / send to a human
```

All of this is clickable in the **Streamlit web app**, and also callable through a
**FastAPI** web service.

---

## PART 4 — Every Folder & File Explained

### 📁 data/ — the datasets
| File | What it is |
|---|---|
| `raw_tickets.csv` | The original Kaggle data you provided (8,469 rows). |
| `cleaned_tickets.csv` | After Phase 1 cleaning (fixed missing values, types, outliers). Used for EDA. |
| `cleaned_tickets_enriched.csv` | Cleaned + realistic descriptions (from `enrich_descriptions.py`). Used to train the ML model. |
| `model_ready.csv` | Fully numeric version (encoded + scaled) — shows the encoding/scaling step. |

### 📁 notebooks/ — step-by-step runnable code (open in VS Code, "Run Cell")
| File | Phase | What it does |
|---|---|---|
| `phase1_data_prep.py` | 1 | Cleans the raw data: missing values, duplicates, outliers, encoding, scaling → saves clean CSVs. |
| `phase2_eda.py` | 2 | Makes the 6 charts + prints the stats behind the 10 business insights. |
| `phase3_ml_model.py` | 3 | Trains 3 models (LogReg, Random Forest, SVM), compares them, tunes the best, saves it. |
| `phase5_genai.py` | 5 | Shows the 3 prompt styles (zero-shot, few-shot, role) generating a response. |
| `phase6_rag.py` | 6 | Demonstrates RAG: search the docs, then generate a grounded answer. |
| `phase7_harness.py` | 7 | Runs the evaluation harness over the test tickets and shows scores. |
| *(Phase 4 is a module, not a notebook — see `src/nlp_pipeline.py`)* | | |

### 📁 src/ — the reusable "engine" code (imported by notebooks + app + API)
| File | What it does |
|---|---|
| `nlp_pipeline.py` | **Phase 4.** The text-cleaning function: lowercase → tokenize → remove stopwords → lemmatize. Used everywhere text is processed. |
| `enrich_descriptions.py` | Regenerates realistic ticket descriptions (the data-augmentation step from Part 2). |
| `llm_client.py` | Talks to the LLM. **Switchable backend**: local Ollama (llama3.2, no key) OR cloud OpenRouter (Nemotron). Also loads the `.env` file and strips reasoning-model "thinking". |
| `prompts.py` | The 3 prompt styles (zero-shot / few-shot / role) that ask the LLM for the 4 sections. |
| `rag.py` | **The RAG engine.** Splits docs into chunks, turns them into vectors (TF-IDF), and finds the most similar chunks to a question (cosine similarity). |
| `assistant.py` | Ties it together: takes a ticket → gets RAG context → builds the prompt (rules + docs) → calls the LLM → returns the response. This is the "production" response generator. |
| `api.py` | **Phase 9.** A FastAPI web service with `/predict` and `/assist` endpoints (JSON in, JSON out). |
| `draw_architecture.py` | Draws the RAG architecture diagram picture. |
| `make_docx.py` | Converts the report Markdown into the Word (.docx) file. |

### 📁 models/ — the saved trained model
| File | What it is |
|---|---|
| `ticket_classifier.joblib` | The trained Logistic Regression model (saved with Joblib). Loads instantly to predict categories. |
| `label_encoder.joblib` | Converts the model's number outputs (0–4) back to category names. |

### 📁 context_package/ — Phase 6 "Context Engineering" materials
| File | What it is |
|---|---|
| `system_instructions.md` | The AI's persona + hard rules (never invent features, never leak data, always ground facts, escalate critical). |
| `business_rules.md` | 8 company rules the AI must follow (e.g. billing can't promise refunds; escalate Critical). |
| `prompt_templates.md` | Reusable prompt templates (classify, summarize, root-cause, respond). |
| `context_compression.md` | Explains how to shrink big docs before sending to the LLM. |
| `product_docs/` | The knowledge base — 7 documents (Authentication, Payments, Reports, Dashboard, User Management, API, User Manual). Each has Features, FAQs, Known Issues, Error Codes. RAG searches these. |

### 📁 harness/ — Phase 7 "Harness Engineering" (automatic quality checking)
| File | What it is |
|---|---|
| `evaluator.py` | The scoring engine: checks 9 things (correct category, priority, hallucination, policy, completeness, readability, security, PII, toxicity) → a score out of 100. Also classifies the error type. |
| `eval_dataset.json` | 9 test tickets (3 easy, 3 medium, 3 complex) with the correct answers. |
| `run_harness.py` | Runs the whole test: generate responses → score them → compare prompt versions → regression test. |
| `golden_outputs.json` | The "baseline" scores, saved so we can detect if a change makes things worse (regression testing). |

### 📁 app/ — Phase 8 Streamlit web application
| File | What it is |
|---|---|
| `app.py` | The 7-page web app: Home, Upload Dataset, Prediction, AI Assistant, Context Viewer, Evaluation Dashboard, Insights. |

### 📁 reports/ — all outputs & deliverables
| File | What it is |
|---|---|
| `figures/01–10 .png` | All charts (EDA, confusion matrix, model comparison, RAG architecture, harness scores). |
| `eda_insights.md` | The 10 business insights written out. |
| `model_metrics.csv` | The model comparison numbers. |
| `harness_results.json` | Detailed scores for each test ticket. |
| `prompt_comparison.json` | v1 vs v2 vs v3 prompt scores. |
| `architecture_diagram.md` | The system diagrams (Mermaid). |
| `PROJECT_REPORT.md` / `.docx` | The final 15-page report (Word version for submission). |
| `PROJECT_WALKTHROUGH.md` | **This file.** |

### Other files
| File | What it is |
|---|---|
| `requirements.txt` | The list of Python libraries the project needs. |
| `.env` | Your LLM settings + OpenRouter API key (keep private!). |
| `__pycache__/` | Auto-generated Python cache — ignore it. |

---

## PART 5 — Phase-by-Phase Recap (one line each)

1. **Data Prep** — cleaned the messy CSV (missing values, duplicates, outliers, encoding, scaling).
2. **EDA** — 6 charts + 10 business insights about the tickets.
3. **ML Model** — trained & compared 3 models; Logistic Regression won (F1 0.85, ROC-AUC 0.97); saved it.
4. **NLP Pipeline** — the reusable text-cleaning steps (lowercase/tokenize/stopwords/lemmatize/TF-IDF).
5. **Generative AI** — 3 prompt styles that make the LLM produce the 4 response sections.
6. **Context Engineering + RAG** — the knowledge base + retrieval so answers are grounded in real docs.
7. **Harness** — automatic scoring (9 checks / 100 points), regression tests, error classification (98.3/100 avg).
8. **Streamlit App** — the clickable web dashboard tying it all together.
9. **Deployment** — a FastAPI web service + saving/loading the model.

---

## PART 6 — How to Run Everything

**Install libraries (once):**
```
py -3.14 -m pip install -r requirements.txt
```

**Run a notebook (any phase):** open it in VS Code → "Run Cell" top to bottom.

**Run the web app:**
```
py -3.14 -m streamlit run app/app.py
```
Then open http://127.0.0.1:8501

**Run the API:**
```
py -3.14 -m uvicorn src.api:app --app-dir .
```

**Switch LLM** in `.env`: `TIS_LLM_BACKEND=ollama` (local) or `openrouter` (cloud).

---

## PART 7 — Key Things to Say in a Viva / Demo

- "The ML model predicts the ticket **category** from the text using **TF-IDF +
  Logistic Regression**, chosen after comparing 3 algorithms on 5 metrics."
- "I found the raw dataset's text had **no learnable signal** (20% = random), so I
  used **documented data augmentation** to make it realistic — I'm transparent
  about this."
- "The AI responses are **grounded** using **RAG**: I retrieve relevant docs and
  put them in the prompt, so the LLM doesn't hallucinate."
- "Before any response is 'delivered', my **harness** scores it on 9 criteria out
  of 100 — accuracy, hallucination, policy compliance, PII, toxicity — and only
  passes if it scores 70+."
- "The system is **safe by design**: business rules (no direct refunds, escalate
  critical issues, no PII) are enforced in the prompt and checked by the harness."
- "The LLM backend is **switchable** — fully local (Ollama, private, no key) or
  cloud (OpenRouter Nemotron) — without changing any other code."

---

*You now understand every part of your project. Read PART 4 before your demo.*
