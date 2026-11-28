import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans

df = pd.read_csv("../d07-pandas/data/telco.csv")
df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)

# Part A: all features (text -> one-hot), then how much info do N components keep?
X_all = pd.get_dummies(df.drop(columns=["customerID", "Churn"]), drop_first=True).astype(float)
X_all = StandardScaler().fit_transform(X_all)
print("Columns:", X_all.shape[1])

pca = PCA().fit(X_all)
cum = np.cumsum(pca.explained_variance_ratio_)
for n in [2, 5, 10]:
    print(f"{n:>2} components keep {cum[n-1]:.1%}")
print("Components for 90%:", np.argmax(cum >= 0.90) + 1)

# Part B: Task 1 clusters (k=4) drawn in 2D
X3 = StandardScaler().fit_transform(df[["tenure", "MonthlyCharges", "TotalCharges"]])
labels = KMeans(n_clusters=4, n_init=10, random_state=42).fit_predict(X3)
pca2 = PCA(n_components=2)
xy = pca2.fit_transform(X3)
print(f"3 -> 2 components keep {pca2.explained_variance_ratio_.sum():.1%}")

plt.scatter(xy[:, 0], xy[:, 1], c=labels, s=5, cmap="tab10")
plt.xlabel("PC1"); plt.ylabel("PC2"); plt.title("Churn customers, k=4, PCA 2D")
plt.savefig("pca_clusters.png")
print("Saved pca_clusters.png")