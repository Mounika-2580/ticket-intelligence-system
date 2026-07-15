# %% [markdown]
# # Phase 2 — Exploratory Data Analysis (EDA)
# We *look* at the cleaned data with charts, then write down business insights.
# All 6 required charts are saved to ../reports/figures/ as PNGs.

# %%
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid")

# NOTE (this machine only): the project lives inside a OneDrive-synced folder.
# OneDrive locks each new PNG for a few seconds to upload it, and matplotlib's
# save then collides with that lock -> PermissionError. Fix: render charts to a
# fast LOCAL temp folder (not synced), then copy them into the project once at
# the end. On a normal machine you could just save straight to ../reports/figures.
import os
import shutil
import tempfile
import time

FINAL_DIR = "../reports/figures"
# Unique per-run staging folder (pid) -> we NEVER overwrite a file the scanner
# may still be holding, which is what caused the intermittent PermissionError.
STAGE = os.path.join(tempfile.gettempdir(), "tis_figs", str(os.getpid()))
os.makedirs(STAGE, exist_ok=True)

def _retry(fn):
    for _ in range(12):
        try:
            return fn()
        except PermissionError:
            time.sleep(1.5)
    return fn()  # final attempt; raise if still locked

def save(name):
    _retry(lambda: plt.savefig(os.path.join(STAGE, name), dpi=120, bbox_inches="tight"))

def publish_figures():
    """Copy staged PNGs into the project, retrying past scanner locks."""
    os.makedirs(FINAL_DIR, exist_ok=True)
    for f in sorted(os.listdir(STAGE)):
        src, dst = os.path.join(STAGE, f), os.path.join(FINAL_DIR, f)
        _retry(lambda: shutil.copyfile(src, dst))
    print("Published", len(os.listdir(STAGE)), "figures ->", FINAL_DIR)

df = pd.read_csv("../data/cleaned_tickets.csv",
                 parse_dates=["Date of Purchase", "First Response Time", "Time to Resolution"])
print("Loaded:", df.shape)

# %% [markdown]
# ## Chart 1 — Ticket Category distribution
# (This is our ML target — we want to see it's balanced.)

# %%
plt.figure(figsize=(8, 4))
order = df["Ticket Type"].value_counts().index
sns.countplot(data=df, y="Ticket Type", order=order, hue="Ticket Type", palette="viridis", legend=False)
plt.title("Ticket Category Distribution")
plt.xlabel("Number of tickets"); plt.tight_layout()
save("01_category_distribution.png"); plt.show()
print(df["Ticket Type"].value_counts())

# %% [markdown]
# ## Chart 2 — Priority distribution

# %%
plt.figure(figsize=(6, 4))
p_order = ["Low", "Medium", "High", "Critical"]
sns.countplot(data=df, x="Ticket Priority", order=p_order, hue="Ticket Priority", palette="rocket", legend=False)
plt.title("Ticket Priority Distribution"); plt.tight_layout()
save("02_priority_distribution.png"); plt.show()
print(df["Ticket Priority"].value_counts())

# %% [markdown]
# ## Chart 3 — Correlation heatmap (numeric features)

# %%
num = df[["Customer Age", "Customer Satisfaction Rating", "resolution_hours"]].copy()
plt.figure(figsize=(5, 4))
sns.heatmap(num.corr(), annot=True, cmap="coolwarm", center=0, fmt=".2f")
plt.title("Correlation Heatmap"); plt.tight_layout()
save("03_correlation_heatmap.png"); plt.show()

# %% [markdown]
# ## Chart 4 — Resolution time distribution
# (Only Closed tickets have a resolution time. NOTE: timestamps in this dataset
#  are randomly generated, so this is shown for completeness, not deep meaning.)

# %%
closed = df[df["Ticket Status"] == "Closed"]
plt.figure(figsize=(7, 4))
sns.histplot(closed["resolution_hours"], bins=40, kde=True, color="teal")
plt.title("Resolution Time Distribution (Closed tickets)")
plt.xlabel("Hours to resolution"); plt.tight_layout()
save("04_resolution_time_distribution.png"); plt.show()

# %% [markdown]
# ## Chart 5 — Top 10 products with highest complaints

# %%
top_products = df["Product Purchased"].value_counts().head(10)
plt.figure(figsize=(8, 5))
sns.barplot(x=top_products.values, y=top_products.index, hue=top_products.index, palette="mako", legend=False)
plt.title("Top 10 Products by Ticket Volume")
plt.xlabel("Number of tickets"); plt.tight_layout()
save("05_top_products.png"); plt.show()
print(top_products)

# %% [markdown]
# ## Chart 6 — Monthly ticket trends
# Uses Date of Purchase (the only reliable date column, spans 2020-2021).

# %%
monthly = df.set_index("Date of Purchase").resample("ME").size()
plt.figure(figsize=(10, 4))
monthly.plot(marker="o", color="darkorange")
plt.title("Monthly Ticket Trend (by purchase date)")
plt.ylabel("Tickets"); plt.xlabel("Month"); plt.tight_layout()
save("06_monthly_trends.png"); plt.show()

# %% [markdown]
# ## Extra cross-tabs used for the business insights

# %%
print("Priority x Category (share %):")
print(pd.crosstab(df["Ticket Type"], df["Ticket Priority"], normalize="index").round(2), "\n")

rated = df[df["Customer Satisfaction Rating"] > 0]
print("Avg satisfaction by category:")
print(rated.groupby("Ticket Type", observed=True)["Customer Satisfaction Rating"].mean().round(2), "\n")
print("Channel share:")
print((df["Ticket Channel"].value_counts(normalize=True) * 100).round(1))

# %% [markdown]
# ## Publish charts into the project (../reports/figures)

# %%
publish_figures()
