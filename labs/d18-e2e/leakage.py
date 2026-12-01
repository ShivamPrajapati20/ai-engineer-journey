import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 42
NUM_COLS = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]

df = pd.read_csv("../d07-pandas/data/telco.csv")
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
y = (df["Churn"] == "Yes").astype(int)

# Fake leaky column: only filled AFTER a customer leaves
rng = np.random.default_rng(SEED)
reasons = np.array(["Competitor offer", "Price too high", "Moved", "Bad support"])
df["ChurnReason"] = np.where(y == 1, rng.choice(reasons, len(df)), "None")

print("Duplicate customers:", df["customerID"].duplicated().sum())


def val_auc(X):
    cat_cols = [c for c in X.columns if c not in NUM_COLS]
    model = Pipeline([
        ("prep", ColumnTransformer([
            ("num", StandardScaler(), NUM_COLS),
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
        ])),
        ("clf", LogisticRegression(max_iter=2000)),
    ])
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=SEED, stratify=y
    )
    model.fit(X_train, y_train)
    return roc_auc_score(y_val, model.predict_proba(X_val)[:, 1])


X = df.drop(columns=["customerID", "Churn"])
print(f"WITH ChurnReason:    AUC {val_auc(X):.3f}")
print(f"WITHOUT ChurnReason: AUC {val_auc(X.drop(columns=['ChurnReason'])):.3f}")