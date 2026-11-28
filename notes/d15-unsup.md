# Day 15: Unsupervised learning

Focus: clustering + representations set up embeddings.

| Supervised (Days 11 to 14) | Unsupervised (today) |
|---|---|
| Data has the answer (`SalePrice`, `Churn`) | No answer column |
| Model learns to predict the answer | Model finds groups by itself |

## Task 1: Clustering and choosing k

### KMeans (ice-cream stall example)

Place `k` ice-cream stalls in a school:

1. Put `k` stalls at random spots.
2. Every kid walks to the **nearest** stall.
3. Each stall moves to the **middle** of its kids.
4. Repeat 2 and 3 until the stalls stop moving.

Stall = cluster center. `k` = number of stalls.

### Setup

- Data: Telco churn (Day 7), 7043 customers.
- Features: `tenure`, `MonthlyCharges`, `TotalCharges`, scaled with `StandardScaler`. KMeans uses distance, so without scaling `TotalCharges` (0 to 8000) would decide everything.
- `k` = 2 to 8, `n_init=10`, `random_state=42`.

Code: [`labs/d15-unsup/clusters.py`](../labs/d15-unsup/clusters.py)

### Two ways to judge k

| Tool | Measures | Read it |
|---|---|---|
| **Inertia** (elbow) | Total distance from each point to its center | Always drops as k grows (k = every customer → 0), so look for the **elbow**, where the drop slows down |
| **Silhouette** | How cleanly groups are separated (-1 to +1) | Higher is better |

### Results

![k choice](../labs/d15-unsup/k_choice.png)

| k | Inertia | Drop from previous | Silhouette |
|---|---|---|---|
| 2 | 9,712 | | **0.480** (best) |
| 3 | 6,186 | 3,526 | 0.451 |
| 4 | 4,148 | 2,038 | **0.472** (2nd best) |
| 5 | 3,111 | 1,037 | 0.444 |
| 6 | 2,563 | 548 | 0.440 |
| 7 | 2,204 | 359 | 0.450 |
| 8 | 1,863 | 341 | 0.425 |

### Pick: k = 4

- **Elbow:** big drops up to k = 4, then the drop halves (1,037) and keeps shrinking. Extra groups after 4 add little.
- **Silhouette:** 0.472 at k = 4 is almost the same as the best (0.480 at k = 2). Groups are still clean.
- **Business:** k = 2 only says "old vs new customers", which we already knew. k = 4 gives more useful segments to act on.
- k = 2 has the best silhouette but sits high on the elbow (inertia 9,712, groups are loose).

**Rule:** no single plot decides. Take the k where both plots agree well enough, then check that the groups are useful.

## Task 2: Dimensionality reduction (PCA)

### Why

- One-hot encoding the churn data gives **30 columns**. A screen is only 2D.
- Many columns repeat the same fact (`"No internet service"` shows up in 6 columns).
- **PCA** squeezes many columns into a few new ones and keeps as much information as possible.

### Photo example

A 3D car in a 2D photo: from the top you only see the roof; from the side you see the whole shape. PCA finds the best angle by itself: the direction where the data is most spread out.

| Word | Meaning |
|---|---|
| **Component** | A new direction. PC1 = best, PC2 = 2nd best (at a right angle to PC1) |
| **Explained variance** | How much of the information a component keeps |
| **Cumulative** | Running total: PC1 + PC2 + PC3 ... |

Scale first: like KMeans, PCA is driven by spread, so big-number columns would dominate.

Code: [`labs/d15-unsup/pca.py`](../labs/d15-unsup/pca.py)

### Results (all 30 features)

| Components | Cumulative explained variance |
|---|---|
| 2 | 45.2% |
| 5 | 63.1% |
| 10 | 80.4% |
| **15** | **90%** |

**15 components keep 90% of the variance:** half the columns, only 10% of the information lost.

### Clusters in 2D

The 3 clustering features (`tenure`, `MonthlyCharges`, `TotalCharges`) → 2 components keep **98.0%**, so this picture is an honest view of the k = 4 clusters:

![PCA clusters](../labs/d15-unsup/pca_clusters.png)

The 4 groups sit in separate areas with little overlap, which matches the good silhouette score from Task 1.

## Task 3: Name your clusters

KMeans only gives numbers (0, 1, 2, 3). A manager needs names, and every name must be backed by numbers, not guesses.

Code: [`labs/d15-unsup/profile.py`](../labs/d15-unsup/profile.py)

### Profile (k = 4, overall churn rate 0.27)

| Cluster | Customers | Mean tenure (months) | Mean monthly charges | Churn rate |
|---|---|---|---|---|
| 0 | 1,703 | 10.2 | $31.78 | 0.25 |
| 1 | 1,904 | 59.5 | $93.31 | 0.15 |
| 2 | 2,276 | 15.4 | $80.78 | **0.48** |
| 3 | 1,160 | 53.6 | $34.91 | 0.05 |

### Names

| Cluster | Name | Backed by |
|---|---|---|
| 0 | **New budget customers** | new (10 months), cheap plan ($32), average churn (25%) |
| 1 | **Loyal premium customers** | long-time (60 months), expensive plan ($93), low churn (15%) |
| 2 | **New premium, at-risk** 🚨 | new (15 months), expensive plan ($81), churn **48%** (almost 2x overall) |
| 3 | **Loyal budget customers** | long-time (54 months), cheap plan ($35), very low churn (5%) |

### Business action

Only one group gets the retention discount → **cluster 2**:

- Highest churn (48%), the biggest group (2,276), and expensive plans, so losing them costs the most.
- My first answer was cluster 3. Wrong: they already stay (5% churn), so a discount there is wasted money.

**Rule:** spend retention money where the risk of losing customers **and** the cost of losing them are both high, not where customers are already happy.

## Task 4: From KMeans to semantic search

### Embedding

An **embedding** turns a sentence into a list of numbers (a vector, for example 384 numbers). Sentences with the same **meaning** get vectors that are close together, even with no words in common:

| Sentence | Vector | |
|---|---|---|
| "My bill is too high" | [0.21, -0.53, 0.88, ...] | |
| "The charges feel expensive" | [0.19, -0.50, 0.85, ...] | close ✅ |
| "My internet is slow" | [-0.70, 0.12, 0.03, ...] | far ❌ |

### Same operation, different points

| | Today (customers) | Week 6 (sentences) |
|---|---|---|
| One point | A customer | A sentence |
| Vector | 3 numbers: tenure, monthly, total charges | Embedding (hundreds of numbers) |
| "Similar" means | Same **behavior** | Same **meaning** |
| Closeness | Euclidean distance | Usually **cosine** similarity |
| KMeans gives | Customer segments | Topic groups |

### The 5 lines

1. In KMeans each customer was a vector of 3 numbers (tenure, monthly, total charges); with embeddings each sentence is a vector of hundreds of numbers made by a model.
2. "Similar" means close vectors: for customers it means the same behavior (new, expensive plan); for sentences it means the same meaning, even with different words.
3. Running KMeans on sentence embeddings groups them by topic (all bill complaints together, all internet complaints together), the same operation as grouping customers.
4. Semantic search is the ice-cream stall step: embed the question, then return the documents whose vectors are nearest to it, so it matches meaning instead of exact words.
5. So today's ideas (vectors, distance, nearest neighbors, scaling the space) are exactly what a RAG chatbot uses in Week 6 to find the right chunks before the LLM answers.

```
KMeans:          customer  -> nearest center    -> segment
Semantic search: question  -> nearest documents -> answer context (RAG)
```
