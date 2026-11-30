import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, accuracy_score, recall_score

df = pd.read_csv("../d07-pandas/data/telco.csv")
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
y = (df["Churn"] == "Yes").astype(int)
X = pd.get_dummies(df.drop(columns=["customerID", "Churn"]), drop_first=True).astype(float)

X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

baselines = {
    "1. Majority (always 'stays')": (DummyClassifier(strategy="most_frequent"), list(X.columns)),
    "2. Single feature (tenure)": (LogisticRegression(), ["tenure"]),
    "3. Logistic regression (all)": (make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)), list(X.columns)),
}

print(f"{'Baseline':<32}{'AUC':>7}{'Accuracy':>10}{'Recall':>8}")
for name, (model, cols) in baselines.items():
    model.fit(X_train[cols], y_train)
    proba = model.predict_proba(X_val[cols])[:, 1]
    pred = model.predict(X_val[cols])
    print(f"{name:<32}{roc_auc_score(y_val, proba):>7.3f}"
          f"{accuracy_score(y_val, pred):>10.3f}{recall_score(y_val, pred):>8.3f}")