# End-to-End Architecture — Ticket Intelligence System

## RAG flow (Phase 6)

```mermaid
flowchart TD
    Q[Customer Question / Ticket] --> E[Embedding Generation<br/>TF-IDF vectorizer]
    E --> V[(Vector Store<br/>doc chunks)]
    V --> S[Similarity Search<br/>cosine top-k]
    S --> C[Retrieved Context<br/>relevant doc chunks]
    C --> P[Prompt Assembly<br/>system + business rules + context]
    P --> L[LLM<br/>Ollama llama3.2]
    L --> R[Final Response<br/>4 sections]
    R --> H{Harness<br/>score >= threshold?}
    H -- Pass --> D[Deliver to customer]
    H -- Fail --> X[Flag / regenerate / escalate]
```

## Full system (all phases)

```mermaid
flowchart LR
    RAW[Raw tickets CSV] --> CLEAN[Phase 1<br/>Clean + encode]
    CLEAN --> EDA[Phase 2<br/>EDA + insights]
    CLEAN --> NLP[Phase 4<br/>NLP preprocess]
    NLP --> ML[Phase 3<br/>ML classifier<br/>joblib]
    TICKET[New ticket] --> ML
    ML --> CAT[Predicted category]
    TICKET --> RAG[Phase 6<br/>RAG + context]
    CAT --> RAG
    RAG --> GEN[Phase 5<br/>LLM response]
    GEN --> HARNESS[Phase 7<br/>Eval harness]
    HARNESS --> APP[Phase 8<br/>Streamlit UI]
    ML --> API[Phase 9<br/>REST API]
```
