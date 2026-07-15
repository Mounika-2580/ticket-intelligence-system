"""
Phase 4 - NLP preprocessing pipeline.

A single reusable `preprocess(text)` function that performs:
  1. Lowercasing
  2. Tokenization
  3. Stopword removal
  4. Lemmatization
The cleaned string is then fed to TF-IDF (done by the sklearn Pipeline).

This lives in its own module (not a notebook) so the SAME preprocessing is used
for training (Phase 3) AND at inference time in the Streamlit app (Phase 8).
It is a module-level function -> safe to pickle inside a joblib model.
"""
import os
import re
import zipfile

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer


def _ensure_nltk():
    """Make sure the corpora we need exist (download + unzip if missing)."""
    needed = {"corpora/stopwords": "stopwords",
              "corpora/wordnet": "wordnet",
              "corpora/omw-1.4": "omw-1.4"}
    for path, pkg in needed.items():
        try:
            nltk.data.find(path)
        except LookupError:
            nltk.download(pkg, quiet=True)
            # NLTK on Windows sometimes downloads the .zip but doesn't extract it
            for base in nltk.data.path:
                z = os.path.join(base, "corpora", pkg + ".zip")
                if os.path.exists(z):
                    with zipfile.ZipFile(z) as f:
                        f.extractall(os.path.join(base, "corpora"))


_ensure_nltk()
_STOP = set(stopwords.words("english"))
_LEMM = WordNetLemmatizer()
_TOKEN_RE = re.compile(r"[a-z]+")


def preprocess(text: str) -> str:
    """Lowercase -> tokenize -> remove stopwords -> lemmatize -> re-join."""
    text = str(text).lower()                       # 1. lowercase
    tokens = _TOKEN_RE.findall(text)               # 2. tokenize (letters only)
    tokens = [t for t in tokens if t not in _STOP and len(t) > 2]  # 3. stopwords
    tokens = [_LEMM.lemmatize(t) for t in tokens]  # 4. lemmatize
    return " ".join(tokens)


if __name__ == "__main__":
    demo = "I'm having an ISSUE: my device keeps CRASHING and won't restart!!"
    print("raw :", demo)
    print("clean:", preprocess(demo))
