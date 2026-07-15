"""
Phase 8 - Streamlit Application.

Ties the whole system together:
  Home | Upload Dataset | Prediction | AI Assistant | Context Viewer | Eval Dashboard

Run:  streamlit run app/app.py     (from the project root)
"""
import os
import sys

import joblib
import pandas as pd
import streamlit as st

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(ROOT, "src"))
sys.path.append(os.path.join(ROOT, "harness"))

st.set_page_config(page_title="Ticket Intelligence System", page_icon="🎫", layout="wide")

CATEGORIES = ["Billing inquiry", "Cancellation request", "Product inquiry",
              "Refund request", "Technical issue"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]


# ------------------------------------------------------------ cached loaders
@st.cache_resource
def load_model():
    clf = joblib.load(os.path.join(ROOT, "models", "ticket_classifier.joblib"))
    le = joblib.load(os.path.join(ROOT, "models", "label_encoder.joblib"))
    return clf, le


@st.cache_resource
def load_kb():
    from rag import KnowledgeBase
    return KnowledgeBase()


def predict_category(text):
    clf, le = load_model()
    proba = clf.predict_proba([text])[0]
    idx = proba.argmax()
    return le.classes_[idx], float(proba[idx]), dict(zip(le.classes_, proba))


# ------------------------------------------------------------ sidebar nav
PAGES = ["🏠 Home", "📤 Upload Dataset", "🔮 Prediction", "🤖 AI Assistant",
         "📚 Context Viewer", "📊 Evaluation Dashboard", "📈 Insights"]
page = st.sidebar.radio("Navigate", PAGES)
st.sidebar.markdown("---")
try:
    from llm_client import active_backend, OPENROUTER_MODEL, OLLAMA_MODEL
    _b = active_backend()
    if _b == "openrouter":
        st.sidebar.caption(f"☁️ OpenRouter · {OPENROUTER_MODEL}")
    else:
        st.sidebar.caption(f"💻 Local Ollama · {OLLAMA_MODEL} · no key")
except Exception:
    st.sidebar.caption("LLM backend: (unavailable)")


# ------------------------------------------------------------ Home
if page == PAGES[0]:
    st.title("🎫 Enterprise Ticket Intelligence System")
    st.markdown(
        "An end-to-end AI system that **classifies** support tickets, **generates** "
        "grounded responses (RAG + LLM), and **auto-evaluates** them before delivery.")
    c1, c2, c3 = st.columns(3)
    c1.metric("ML model", "Logistic Regression", "F1 0.847")
    c2.metric("Knowledge base", f"{len(load_kb().chunks)} chunks", "5 areas")
    c3.metric("Harness avg", "98.3 / 100", "100% pass")
    st.subheader("Pipeline")
    st.markdown(
        "1. **Classify** ticket category (ML + TF-IDF)\n"
        "2. **Retrieve** relevant product docs (RAG)\n"
        "3. **Generate** a policy-compliant response (Ollama + business rules)\n"
        "4. **Evaluate** with the harness (9 criteria → 100-pt score)")
    st.info("Use the sidebar to explore each capability.")


# ------------------------------------------------------------ Upload Dataset
elif page == PAGES[1]:
    st.title("📤 Upload Dataset")
    up = st.file_uploader("Upload a tickets CSV", type="csv")
    if up:
        df = pd.read_csv(up)
        st.success(f"Loaded {df.shape[0]} rows × {df.shape[1]} columns")
        st.dataframe(df.head(20), use_container_width=True)
        cat_col = next((c for c in df.columns if "type" in c.lower() or "categ" in c.lower()), None)
        if cat_col:
            st.subheader(f"Distribution of '{cat_col}'")
            st.bar_chart(df[cat_col].value_counts())
    else:
        st.caption("Tip: try data/cleaned_tickets_enriched.csv")


# ------------------------------------------------------------ Prediction
elif page == PAGES[2]:
    st.title("🔮 Ticket Category Prediction")
    text = st.text_area("Ticket description",
                        "I was charged twice on my invoice and see error PAY-409.")
    if st.button("Predict category", type="primary"):
        cat, conf, allp = predict_category(text)
        st.metric("Predicted category", cat, f"{conf*100:.1f}% confidence")
        st.bar_chart(pd.Series(allp).sort_values(ascending=False))


# ------------------------------------------------------------ AI Assistant
elif page == PAGES[3]:
    st.title("🤖 AI Assistant (RAG + LLM)")
    c1, c2, c3 = st.columns(3)
    product = c1.text_input("Product", "CloudDesk")
    category = c2.selectbox("Category", CATEGORIES)
    priority = c3.selectbox("Priority", PRIORITIES, index=2)
    desc = st.text_area("Customer message",
                        "SSO login keeps looping with AUTH-500 and my whole team is blocked.")
    if st.button("Generate response", type="primary"):
        from assistant import answer_ticket
        ticket = {"product": product, "category": category,
                  "priority": priority, "description": desc}
        with st.spinner("Retrieving context and generating (local LLM)…"):
            resp, hits = answer_ticket(ticket)
        st.session_state["last"] = {"ticket": ticket, "response": resp, "hits": hits}
        st.markdown(resp)
        with st.expander("Retrieved context used"):
            for h in hits:
                st.caption(f"{h['score']:.2f} · {h['area']} / {h['section']}")
        st.success("Response generated. See Evaluation Dashboard to score it.")


# ------------------------------------------------------------ Context Viewer
elif page == PAGES[4]:
    st.title("📚 Context Viewer (RAG retrieval)")
    q = st.text_input("Query the knowledge base",
                      "I can't reset my password and my account is locked")
    k = st.slider("Top-k chunks", 1, 6, 3)
    if st.button("Retrieve", type="primary"):
        for h in load_kb().retrieve(q, top_k=k):
            with st.expander(f"{h['score']:.2f} · {h['area']} / {h['section']}"):
                st.text(h["text"])


# ------------------------------------------------------------ Eval Dashboard
elif page == PAGES[5]:
    st.title("📊 Evaluation Dashboard (Harness)")
    tab_single, tab_batch = st.tabs(["Last AI response", "Batch evaluation"])

    # --- Tab 1: score the last generated response ---
    with tab_single:
        if "last" not in st.session_state:
            st.warning("Generate a response on the 🤖 AI Assistant page first.")
        else:
            import evaluator as ev
            last = st.session_state["last"]
            ticket, resp, hits = last["ticket"], last["response"], last["hits"]
            context = "\n".join(h["text"] for h in hits)
            pred, _, _ = predict_category(ticket["description"])
            result = ev.evaluate(resp, ticket, context, pred,
                                 expected_cat=ticket["category"], expected_prio=ticket["priority"])
            c1, c2, c3 = st.columns(3)
            c1.metric("Harness score", f"{result['total_score']}/100")
            c2.metric("Status", "✅ PASS" if result["passed"] else "❌ FAIL")
            c3.metric("Error class", result["error_class"] or "None")
            st.subheader("Weighted metric breakdown")
            st.bar_chart(pd.Series(result["weighted"]))
            st.subheader("AI response evaluated")
            st.markdown(resp)

    # --- Tab 2: batch evaluation over the whole eval dataset ---
    with tab_batch:
        st.caption("Runs the harness across the easy/medium/complex eval dataset.")
        results_path = os.path.join(ROOT, "reports", "harness_results.json")

        def show_batch(R):
            df = pd.DataFrame([{"id": r["id"], "difficulty": r["difficulty"],
                                "score": r["total_score"], "pass": r["passed"],
                                "error_class": r["error_class"] or "-",
                                "predicted": r["predicted_category"]} for r in R])
            c1, c2, c3 = st.columns(3)
            c1.metric("Average score", f"{df['score'].mean():.1f}/100")
            c2.metric("Pass rate", f"{df['pass'].mean()*100:.0f}%")
            c3.metric("Tickets", len(df))
            st.dataframe(df, use_container_width=True)
            st.subheader("Score per ticket")
            st.bar_chart(df.set_index("id")["score"])
            st.subheader("Avg weighted metric breakdown")
            keys = list(R[0]["weighted"].keys())
            st.bar_chart(pd.Series({k: sum(r["weighted"][k] for r in R) / len(R) for k in keys}))

        import json as _json
        if os.path.exists(results_path):
            st.info("Showing saved batch results. Use the button to re-run live.")
            show_batch(_json.load(open(results_path, encoding="utf-8")))
        else:
            st.warning("No saved results yet — run live below.")

        if st.button("🔄 Re-run batch evaluation live (~2-3 min)"):
            import run_harness as H
            with st.spinner("Generating + scoring all eval tickets via local LLM…"):
                R = H.run_all("v3")
                _json.dump(R, open(results_path, "w"), indent=2)
            st.success("Done!")
            show_batch(R)


# ------------------------------------------------------------ Insights
elif page == PAGES[6]:
    st.title("📈 Insights (EDA + Model + Harness)")
    fig_dir = os.path.join(ROOT, "reports", "figures")

    st.header("Exploratory Data Analysis")
    eda = [("01_category_distribution.png", "Ticket category distribution"),
           ("02_priority_distribution.png", "Priority distribution"),
           ("03_correlation_heatmap.png", "Correlation heatmap"),
           ("04_resolution_time_distribution.png", "Resolution time distribution"),
           ("05_top_products.png", "Top products by ticket volume"),
           ("06_monthly_trends.png", "Monthly ticket trend")]
    cols = st.columns(2)
    for i, (fname, cap) in enumerate(eda):
        p = os.path.join(fig_dir, fname)
        if os.path.exists(p):
            cols[i % 2].image(p, caption=cap, use_container_width=True)

    insights_path = os.path.join(ROOT, "reports", "eda_insights.md")
    if os.path.exists(insights_path):
        st.header("Business Insights")
        st.markdown(open(insights_path, encoding="utf-8").read())

    st.header("Model & Harness")
    for fname, cap in [("08_model_comparison.png", "Model comparison"),
                       ("07_confusion_matrix.png", "Confusion matrix (best model)"),
                       ("09_rag_architecture.png", "RAG architecture"),
                       ("10_harness_scores.png", "Harness scores")]:
        p = os.path.join(fig_dir, fname)
        if os.path.exists(p):
            st.image(p, caption=cap, use_container_width=True)
