# %% [markdown]
# # Phase 3 - Machine Learning Model (predict Ticket Category)
# Pipeline = NLP preprocessing (Phase 4) -> TF-IDF -> classifier.
# We train 3 algorithms, cross-validate, tune the best, compare 5 metrics,
# and save the winning pipeline with joblib.

# %%
import os
import sys

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, label_binarize
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC

sys.path.append(os.path.abspath("../src"))
from nlp_pipeline import preprocess  # our Phase 4 module

RANDOM_STATE = 42

# %% [markdown]
# ## Load enriched data and build features/target

# %%
df = pd.read_csv("../data/cleaned_tickets_enriched.csv")
X_text = df["Ticket Description"].astype(str)

le = LabelEncoder()
y = le.fit_transform(df["Ticket Type"])   # 5 classes -> 0..4
print("Classes:", list(le.classes_))
print("Samples:", len(y))

X_train, X_test, y_train, y_test = train_test_split(
    X_text, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y)
print("Train/Test:", len(X_train), len(X_test))

# %% [markdown]
# ## Define 3 pipelines (each: preprocess -> TF-IDF -> classifier)
# LinearSVC is wrapped in CalibratedClassifierCV so it can output probabilities
# (needed for ROC-AUC), keeping all three models comparable.

# %%
def make_pipe(clf):
    return Pipeline([
        ("tfidf", TfidfVectorizer(preprocessor=preprocess, ngram_range=(1, 2),
                                  max_features=5000)),
        ("clf", clf),
    ])

models = {
    "Logistic Regression": make_pipe(LogisticRegression(max_iter=1000)),
    "Random Forest": make_pipe(RandomForestClassifier(n_estimators=200,
                                                      random_state=RANDOM_STATE, n_jobs=-1)),
    "SVM (LinearSVC)": make_pipe(CalibratedClassifierCV(LinearSVC())),
}

# %% [markdown]
# ## Cross-validation on the training set (5-fold accuracy)

# %%
for name, pipe in models.items():
    scores = cross_val_score(pipe, X_train, y_train, cv=5, scoring="accuracy", n_jobs=-1)
    print(f"{name:22s} CV acc: {scores.mean():.3f} (+/- {scores.std():.3f})")

# %% [markdown]
# ## Train on full training set + evaluate all 5 metrics on the test set

# %%
y_test_bin = label_binarize(y_test, classes=range(len(le.classes_)))
results = {}
for name, pipe in models.items():
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    proba = pipe.predict_proba(X_test)
    results[name] = {
        "Accuracy": accuracy_score(y_test, pred),
        "Precision": precision_score(y_test, pred, average="macro"),
        "Recall": recall_score(y_test, pred, average="macro"),
        "F1": f1_score(y_test, pred, average="macro"),
        "ROC-AUC": roc_auc_score(y_test_bin, proba, average="macro", multi_class="ovr"),
    }

metrics_df = pd.DataFrame(results).T.round(3)
print(metrics_df)

# %% [markdown]
# ## Pick the best model (by F1) and tune its hyperparameters

# %%
best_name = metrics_df["F1"].idxmax()
print("Best base model:", best_name)

# Tune whichever family won. We grid-search a few sensible knobs.
param_grids = {
    "Logistic Regression": {"clf__C": [0.5, 1.0, 2.0, 5.0]},
    "Random Forest": {"clf__n_estimators": [200, 400], "clf__max_depth": [None, 40]},
    "SVM (LinearSVC)": {"clf__estimator__C": [0.5, 1.0, 2.0]},
}
grid = GridSearchCV(models[best_name], param_grids[best_name],
                    cv=3, scoring="f1_macro", n_jobs=-1)
grid.fit(X_train, y_train)
print("Best params:", grid.best_params_)
print("Best CV f1_macro:", round(grid.best_score_, 3))

best_model = grid.best_estimator_

# %% [markdown]
# ## Final evaluation of the tuned best model

# %%
pred = best_model.predict(X_test)
print(classification_report(y_test, pred, target_names=le.classes_))

# %% [markdown]
# ## Confusion matrix + model comparison charts

# %%
import tempfile, shutil, time
FINAL_DIR = "../reports/figures"
STAGE = os.path.join(tempfile.gettempdir(), "tis_ml", str(os.getpid()))
os.makedirs(STAGE, exist_ok=True)

def _save(name):
    plt.savefig(os.path.join(STAGE, name), dpi=120, bbox_inches="tight")

cm = confusion_matrix(y_test, pred)
plt.figure(figsize=(7, 5))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=le.classes_, yticklabels=le.classes_)
plt.title(f"Confusion Matrix - {best_name} (tuned)")
plt.ylabel("True"); plt.xlabel("Predicted"); plt.xticks(rotation=30, ha="right")
_save("07_confusion_matrix.png"); plt.show()

plt.figure(figsize=(8, 4))
metrics_df.plot(kind="bar", ax=plt.gca())
plt.title("Model Comparison (test set)"); plt.ylabel("Score"); plt.ylim(0, 1)
plt.xticks(rotation=15, ha="right"); plt.legend(loc="lower right", fontsize=8)
plt.tight_layout(); _save("08_model_comparison.png"); plt.show()

os.makedirs(FINAL_DIR, exist_ok=True)
for f in os.listdir(STAGE):
    for _ in range(10):
        try:
            shutil.copyfile(os.path.join(STAGE, f), os.path.join(FINAL_DIR, f)); break
        except PermissionError:
            time.sleep(1.0)
print("Saved ML figures ->", FINAL_DIR)

# %% [markdown]
# ## Save the trained model + label encoder with joblib (Phase 3 + 9 deliverable)

# %%
os.makedirs("../models", exist_ok=True)
joblib.dump(best_model, "../models/ticket_classifier.joblib")
joblib.dump(le, "../models/label_encoder.joblib")
metrics_df.to_csv("../reports/model_metrics.csv")
print("Saved -> models/ticket_classifier.joblib, models/label_encoder.joblib")
print("Best model:", best_name, "| Test F1:", round(f1_score(y_test, pred, average='macro'), 3))
