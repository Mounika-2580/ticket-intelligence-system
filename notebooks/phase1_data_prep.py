# %% [markdown]
# # Phase 1 — Data Preparation
# **Goal:** turn the raw Kaggle ticket dump into a clean, typed, model-ready dataset.
#
# Steps (each is one cell below):
# 1. Import dataset with Pandas
# 2. Handle missing values
# 3. Remove duplicate records
# 4. Detect & remove outliers
# 5. Datatype conversion
# 6. Feature engineering (derive resolution-time hours)
# 7. Encode categorical variables
# 8. Scale numerical features
# 9. Save cleaned dataset
#
# We keep the *text* columns raw (they get cleaned later in Phase 4 – NLP).

# %%
import numpy as np
import pandas as pd

pd.set_option("display.max_columns", None)

RAW_PATH = "../data/raw_tickets.csv"
CLEAN_PATH = "../data/cleaned_tickets.csv"          # human-readable cleaned data
MODELREADY_PATH = "../data/model_ready.csv"         # encoded + scaled (for ML)

# %% [markdown]
# ## Step 1 — Import dataset

# %%
df = pd.read_csv(RAW_PATH)
print("Raw shape:", df.shape)
df.head(3)

# %% [markdown]
# ## Step 2 — Handle missing values
# The 4 columns with missing data are missing *for a reason*, not by mistake:
# a ticket that isn't Closed has no Resolution / Resolution-Time / Satisfaction yet.
# So instead of dropping rows (we'd lose 67% of the data!) we fill meaningfully.

# %%
print("Missing before:\n", df.isna().sum()[df.isna().sum() > 0], "\n")

# Verify our hypothesis: are Resolution NaNs almost all non-Closed tickets?
print("Status of rows with missing Resolution:")
print(df[df["Resolution"].isna()]["Ticket Status"].value_counts(), "\n")

# Text column -> explicit placeholder (keeps the row, states the fact)
df["Resolution"] = df["Resolution"].fillna("Not Resolved")

# Satisfaction rating: numeric, only present for Closed tickets.
# -1 flags "no rating yet" so the model can tell it apart from a real low score.
df["Customer Satisfaction Rating"] = df["Customer Satisfaction Rating"].fillna(-1)

# The two timestamp columns are handled in Step 5/6 (converted, then derived).
print("Missing after (excluding timestamps):")
print(df.drop(columns=["First Response Time", "Time to Resolution"]).isna().sum().sum(), "remaining")

# %% [markdown]
# ## Step 3 — Remove duplicate records
# Two checks: fully-identical rows, and repeated Ticket IDs (IDs must be unique).

# %%
before = len(df)
df = df.drop_duplicates()                                   # identical rows
df = df.drop_duplicates(subset=["Ticket ID"], keep="first") # duplicate IDs
print(f"Removed {before - len(df)} duplicate rows. Now: {len(df)}")

# %% [markdown]
# ## Step 5 (first) — Datatype conversion
# We do type conversion *before* outlier detection so the date maths works.

# %%
# Dates -> real datetimes (errors='coerce' turns any bad string into NaT)
for col in ["Date of Purchase", "First Response Time", "Time to Resolution"]:
    df[col] = pd.to_datetime(df[col], errors="coerce")

# Categoricals -> pandas 'category' dtype (smaller, faster, clearer intent)
for col in ["Customer Gender", "Ticket Type", "Ticket Status",
            "Ticket Priority", "Ticket Channel", "Product Purchased"]:
    df[col] = df[col].astype("category")

print(df.dtypes)

# %% [markdown]
# ## Step 6 — Feature engineering: resolution time in hours
# Raw timestamps are hard for a model. We derive a single numeric feature:
# how many hours between first response and resolution. Only Closed tickets have it.

# %%
df["resolution_hours"] = (
    (df["Time to Resolution"] - df["First Response Time"]).dt.total_seconds() / 3600
)
print(df["resolution_hours"].describe())

# %% [markdown]
# ## Step 4 — Detect & remove outliers (IQR method)
# We only outlier-check genuinely numeric measurements: Age and resolution_hours.
# IQR rule: anything below Q1-1.5*IQR or above Q3+1.5*IQR is an outlier.

# %%
def iqr_bounds(series):
    q1, q3 = series.quantile(0.25), series.quantile(0.75)
    iqr = q3 - q1
    return q1 - 1.5 * iqr, q3 + 1.5 * iqr

# Age
lo, hi = iqr_bounds(df["Customer Age"])
age_out = df[(df["Customer Age"] < lo) | (df["Customer Age"] > hi)]
print(f"Age outliers: {len(age_out)} (bounds {lo:.0f}-{hi:.0f})")

# resolution_hours (ignore NaNs = open tickets)
rh = df["resolution_hours"].dropna()
lo, hi = iqr_bounds(rh)
rh_out = df[(df["resolution_hours"] < lo) | (df["resolution_hours"] > hi)]
print(f"resolution_hours outliers: {len(rh_out)} (bounds {lo:.1f}-{hi:.1f}h)")

# Cap (winsorize) resolution_hours instead of deleting rows -> keeps the ticket,
# removes the distorting extreme value.
df["resolution_hours"] = df["resolution_hours"].clip(lower=lo, upper=hi)
print("resolution_hours capped to IQR bounds.")

# %% [markdown]
# ## Step 9a — Save the CLEANED (human-readable) dataset
# This version keeps text + real category labels — used for EDA (Phase 2) and NLP (Phase 4).

# %%
df.to_csv(CLEAN_PATH, index=False)
print(f"Saved cleaned dataset -> {CLEAN_PATH}  shape={df.shape}")

# %% [markdown]
# ## Steps 7 & 8 — Encode + Scale (build a separate model-ready file)
# The ML model can't read text labels or raw magnitudes, so we make a numeric copy.
# - **Priority** is *ordinal* (Low<Medium<High<Critical) -> ordered integer map.
# - Other categoricals -> one-hot columns.
# - Numeric features -> StandardScaler (mean 0, std 1).
# We keep `Ticket Type` as the plain target label (the model predicts it).

# %%
from sklearn.preprocessing import StandardScaler

mr = df.copy()

# Ordinal encode Priority
priority_order = {"Low": 0, "Medium": 1, "High": 2, "Critical": 3}
mr["Priority_encoded"] = mr["Ticket Priority"].map(priority_order).astype(int)

# One-hot encode the nominal categoricals
mr = pd.get_dummies(mr, columns=["Customer Gender", "Ticket Status", "Ticket Channel"],
                    prefix=["gender", "status", "channel"])

# Scale numeric features
num_cols = ["Customer Age", "Customer Satisfaction Rating", "resolution_hours", "Priority_encoded"]
mr["resolution_hours"] = mr["resolution_hours"].fillna(0)   # open tickets -> 0h so far
scaler = StandardScaler()
mr[num_cols] = scaler.fit_transform(mr[num_cols])

# Drop columns not useful as-is for the tabular model (text/handled elsewhere)
drop_cols = ["Customer Name", "Customer Email", "Date of Purchase", "Ticket Priority",
             "First Response Time", "Time to Resolution"]
mr = mr.drop(columns=[c for c in drop_cols if c in mr.columns])

mr.to_csv(MODELREADY_PATH, index=False)
print(f"Saved model-ready dataset -> {MODELREADY_PATH}  shape={mr.shape}")
print("\nModel-ready columns:", list(mr.columns))
