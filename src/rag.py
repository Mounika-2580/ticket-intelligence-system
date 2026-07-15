"""
Phase 6 - Retrieval-Augmented Generation (RAG) engine.

Pipeline:  documents -> chunk -> vectorize (embed) -> store
           query -> vectorize -> cosine similarity search -> top-k chunks -> LLM

Embeddings: we use TF-IDF vectors + cosine similarity (fully offline, no API key,
no extra installs). The retriever is swappable: to use semantic embeddings in
production, replace `_fit`/`_embed` with sentence-transformers or an embeddings
API — the rest of the pipeline is unchanged.
"""
import glob
import os
import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DOCS_DIR = os.path.join(os.path.dirname(__file__), "..", "context_package", "product_docs")


def load_and_chunk(docs_dir=DOCS_DIR):
    """Read every doc and split into logical chunks (one per '##' section).
    Each chunk keeps metadata: source area + section heading."""
    chunks = []
    for path in sorted(glob.glob(os.path.join(docs_dir, "*.md"))):
        area = os.path.splitext(os.path.basename(path))[0]
        text = open(path, encoding="utf-8").read()
        # split on level-2 headings, keep the heading with its body
        parts = re.split(r"\n(?=## )", text)
        for part in parts:
            part = part.strip()
            if len(part) < 30:
                continue
            heading = part.splitlines()[0].lstrip("# ").strip()
            chunks.append({"area": area, "section": heading, "text": part})
    return chunks


class KnowledgeBase:
    """In-memory vector store over the product documentation chunks."""

    def __init__(self, docs_dir=DOCS_DIR):
        self.chunks = load_and_chunk(docs_dir)
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform([c["text"] for c in self.chunks])

    def retrieve(self, query: str, top_k: int = 3):
        """Return the top_k most similar chunks with their similarity score."""
        q = self.vectorizer.transform([query])
        sims = cosine_similarity(q, self.matrix)[0]
        idx = np.argsort(sims)[::-1][:top_k]
        return [{**self.chunks[i], "score": float(sims[i])} for i in idx]

    def context_string(self, query: str, top_k: int = 3, max_chars: int = 1500):
        """Retrieve and format chunks into a single context block (token-budgeted)."""
        hits = self.retrieve(query, top_k)
        out, used = [], 0
        for h in hits:
            block = f"[{h['area']} / {h['section']}] (score {h['score']:.2f})\n{h['text']}"
            if used + len(block) > max_chars:
                break
            out.append(block)
            used += len(block)
        return "\n\n---\n\n".join(out), hits


if __name__ == "__main__":
    kb = KnowledgeBase()
    print(f"Indexed {len(kb.chunks)} chunks from product docs.")
    for h in kb.retrieve("I was charged twice on my card", top_k=3):
        print(f"  {h['score']:.2f}  {h['area']} / {h['section']}")
