import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance

df = pd.read_csv("../d07-pandas/data/telco.csv")
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
y = (df["Churn"] == "Yes").astype(int)
X = pd.get_dummies(df.drop(columns=["customerID", "Churn"]), drop_first=True).astype(float)

X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
rf = RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1).fit(X_train, y_train)

# Way 1: impurity (built-in, from training)
impurity = pd.Series(rf.feature_importances_, index=X.columns)

# Way 2: permutation (shuffle each column on VALIDATION, measure AUC drop)
perm = permutation_importance(rf, X_val, y_val, scoring="roc_auc",
                              n_repeats=10, random_state=42, n_jobs=-1)
permutation = pd.Series(perm.importances_mean, index=X.columns)

table = pd.DataFrame({"impurity": impurity, "permutation": permutation})
table["impurity_rank"] = table["impurity"].rank(ascending=False).astype(int)
table["perm_rank"] = table["permutation"].rank(ascending=False).astype(int)
print(table.sort_values("impurity", ascending=False).round(4).head(10))

# Plot top 10 of each, side by side
fig, (a, b) = plt.subplots(1, 2, figsize=(12, 5))
impurity.nlargest(10).sort_values().plot.barh(ax=a, title="Impurity (training)")
permutation.nlargest(10).sort_values().plot.barh(ax=b, title="Permutation (validation)")
plt.tight_layout()
plt.savefig("importance.png")
print("Saved importance.png")