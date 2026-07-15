# Demo Video Script — Ticket Intelligence System

App URL: http://127.0.0.1:8501  (start with: `py -3.14 -m streamlit run app/app.py`)

Suggested length: 5–8 minutes. Record page-by-page in the order below.
For each step: what to click, what to type, what to say, and what should appear.

---

## 0. Intro (15 sec)
**Say:** "This is my Enterprise Customer Support Ticket Intelligence System. It
classifies tickets with machine learning, generates grounded responses with an
LLM using RAG, and automatically evaluates every response with a quality harness."

---

## 1. Home page (20 sec)
- Click **Home** in the sidebar.
- **Say:** "The home page shows the pipeline and live metrics — the model's F1 of
  0.85, the knowledge base size, and the harness average of 98.3 out of 100."
- Point to the sidebar caption showing the active LLM backend.

---

## 2. Insights page (30 sec)
- Click **Insights**.
- Scroll slowly through the six EDA charts.
- **Say:** "Here's the exploratory analysis — category and priority distributions,
  correlations, top products and monthly trends — plus the ten business insights,
  and the model's confusion matrix and the RAG architecture."

---

## 3. Upload Dataset (20 sec)
- Click **Upload Dataset** → **Browse** → choose
  `data/cleaned_tickets_enriched.csv`.
- **Say:** "The app can ingest a tickets CSV — here it loads 8,469 rows and shows a
  preview and the category distribution."
- Expected: "Loaded 8469 rows × 18 columns" + table + bar chart.

---

## 4. Prediction — test all 5 categories (60 sec)
Click **Prediction**. Type each, click **Predict category**, show the result, then
clear and try the next.

| Type this into the box | Expected category |
|---|---|
| I was charged twice on my invoice this month, error PAY-409 | Billing inquiry |
| I want to cancel my subscription and stop auto-renewal | Cancellation request |
| The dashboard keeps crashing and shows error DSH-408 | Technical issue |
| I returned my Pro plan last week but still no refund | Refund request |
| Does CloudDesk support exporting reports to Excel and scheduling them | Product inquiry |

**Say:** "The classifier predicts the category with a confidence score. Notice it
gets all five categories correct with high confidence."

---

## 5. Context Viewer — show RAG retrieval (40 sec)
Click **Context Viewer**. For each query, click **Retrieve** and expand a chunk.

| Search query | Should retrieve from area |
|---|---|
| I can't reset my password and my account is locked | authentication |
| why was I charged twice on my card | payments |
| how do I add a new team member to my account | user_management |
| export a report to excel | reports |

**Say:** "This is the retrieval step of RAG. For any question, the system searches
the product documentation and returns the most relevant passages with a similarity
score — this is what grounds the AI's answers."

---

## 6. AI Assistant — generate a grounded response (60 sec)
Click **AI Assistant**. Use this Critical ticket (shows escalation + grounding):

- Product: `CloudDesk`
- Category: `Technical issue`
- Priority: `Critical`
- Message:
  `SSO login keeps looping with AUTH-500 and my whole team is blocked. We have a legal deadline today.`

Click **Generate response** (wait ~10–30 sec).

**Say:** "The assistant retrieves the relevant docs, then generates a four-part
response — issue summary, suggested solution, troubleshooting steps and an
escalation recommendation. Because this is Critical, it correctly recommends
escalation. Expand the 'Retrieved context' box to show the grounding."

*(Keep this response — the Evaluation Dashboard scores it next.)*

---

## 7. Evaluation Dashboard — the harness (60 sec)
Click **Evaluation Dashboard**.

**Tab "Last AI response":**
- **Say:** "The harness scores the response I just generated out of 100 across
  accuracy, completeness, hallucination, policy compliance, readability and
  security. It passes." Point to the score, PASS status, and the breakdown chart.

**Tab "Batch evaluation":**
- **Say:** "It also runs across a graded test set of easy, medium and complex
  tickets — average 98.3 out of 100, 100% pass rate." Show the table and charts.
- (Optional) Click **Re-run batch evaluation live** to show it running (~2–3 min —
  you can cut this in editing).

---

## 8. (Optional but impressive) Show the harness CATCHING an error (40 sec)
This proves the harness actually works, not just rubber-stamps.

- Go back to **AI Assistant**.
- Type a clearly **billing** message but deliberately set the **Category dropdown
  to "Product inquiry"**:
  - Message: `I was double charged on my invoice, please fix the billing error.`
  - Category: `Product inquiry`  (intentional mismatch)
- Generate, then go to **Evaluation Dashboard → Last AI response**.
- **Say:** "If the classification is wrong, the harness catches it — here it scores
  lower, marks it FAIL, and labels the error as 'Incorrect Classification'. That's
  the safety net that stops bad responses from reaching customers."

---

## 9. Wrap-up (20 sec)
**Say:** "Behind the app there's a trained model saved with Joblib, a FastAPI
service for deployment, and a switchable LLM backend — fully local with Ollama, or
a cloud model through OpenRouter — without changing any other code. That completes
the end-to-end Ticket Intelligence System."

---

## Recording tips
- Close other tabs; use full-screen browser.
- Zoom the browser to ~110–125% so text is readable in the video.
- For the AI Assistant, generation takes a few seconds — you can trim the wait in
  editing, or narrate while it runs.
- If a page errors, refresh (F5) and retry.
