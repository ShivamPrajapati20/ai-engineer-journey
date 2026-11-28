import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

df = pd.read_csv("../d07-pandas/data/telco.csv")
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
df["churned"] = (df["Churn"] == "Yes").astype(int)

# Same clusters as Task 1
X = StandardScaler().fit_transform(df[["tenure", "MonthlyCharges", "TotalCharges"]])
df["cluster"] = KMeans(n_clusters=4, n_init=10, random_state=42).fit_predict(X)

# Profile: 3 numbers per cluster
profile = df.groupby("cluster").agg(
    customers=("tenure", "size"),
    tenure=("tenure", "mean"),
    monthly=("MonthlyCharges", "mean"),
    churn_rate=("churned", "mean"),
).round(2)

print(profile)
print(f"\nOverall churn rate: {df['churned'].mean():.2f}")