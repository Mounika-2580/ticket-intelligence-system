"""Render the RAG architecture as a PNG for the report (Phase 6 deliverable)."""
import os
import shutil
import tempfile
import time

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

STEPS = [
    ("Customer\nQuestion", "#4C78A8"),
    ("Embedding\nGeneration", "#5B8FF9"),
    ("Vector\nDatabase", "#72B7B2"),
    ("Similarity\nSearch", "#54A24B"),
    ("Retrieved\nContext", "#EECA3B"),
    ("LLM\n(llama3.2)", "#E45756"),
    ("Final\nResponse", "#B279A2"),
]


def draw(out_path):
    fig, ax = plt.subplots(figsize=(12, 2.6))
    ax.set_xlim(0, len(STEPS) * 2)
    ax.set_ylim(0, 2)
    ax.axis("off")
    w, h, y = 1.5, 1.1, 0.45
    centers = []
    for i, (label, color) in enumerate(STEPS):
        x = i * 2 + 0.25
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04",
                             fc=color, ec="black", alpha=0.9)
        ax.add_patch(box)
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
                fontsize=10, weight="bold", color="white")
        centers.append((x + w, y + h / 2))
        if i < len(STEPS) - 1:
            nx = (i + 1) * 2 + 0.25
            ax.add_patch(FancyArrowPatch((x + w, y + h / 2), (nx, y + h / 2),
                         arrowstyle="-|>", mutation_scale=18, lw=2, color="#333"))
    ax.set_title("RAG Architecture — Ticket Intelligence System", fontsize=13, weight="bold")

    stage = os.path.join(tempfile.gettempdir(), "tis_arch", str(os.getpid()))
    os.makedirs(stage, exist_ok=True)
    tmp = os.path.join(stage, "rag.png")
    plt.savefig(tmp, dpi=130, bbox_inches="tight")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    for _ in range(10):
        try:
            shutil.copyfile(tmp, out_path); break
        except PermissionError:
            time.sleep(1.0)
    print("Saved ->", out_path)


if __name__ == "__main__":
    draw(os.path.join(os.path.dirname(__file__), "..", "reports", "figures",
                      "09_rag_architecture.png"))
