"""Churn: load -> split -> pipeline -> fit -> evaluate -> save, in one file."""
import json
import sys

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 42
NUM_COLS = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]

# 1. Load
df = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "../d07-pandas/data/telco.csv")
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
y = (df["Churn"] == "Yes").astype(int)
X = df.drop(columns=["customerID", "Churn"])
CAT_COLS = [c for c in X.columns if c not in NUM_COLS]

# 2. Split
X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, random_state=SEED, stratify=y
)

# 3. Pipeline: raw columns in, prediction out
model = Pipeline([
    ("prep", ColumnTransformer([
        ("num", StandardScaler(), NUM_COLS),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_COLS),
    ])),
    ("clf", LogisticRegression(max_iter=2000)),
])

# 4. Fit
model.fit(X_train, y_train)

# 5. Evaluate
proba = model.predict_proba(X_val)[:, 1]
pred = (proba >= 0.5).astype(int)
metrics = {
    "auc": round(roc_auc_score(y_val, proba), 4),
    "accuracy": round(accuracy_score(y_val, pred), 4),
    "recall": round(recall_score(y_val, pred), 4),
}
print(json.dumps(metrics))

# 6. Save
joblib.dump(model, "churn_model.joblib")
with open("metrics.json", "w") as f:
    json.dump(metrics, f, indent=2)
print("Saved churn_model.joblib and metrics.json")