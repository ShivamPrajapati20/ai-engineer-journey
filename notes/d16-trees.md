# Day 16: Trees, ensembles & tabular ML

Focus: still the workhorse for tabular problems.

## Task 1: Trees and ensembles

### Three models

| Model | How it works | Example |
|---|---|---|
| **Decision tree** | A chain of yes/no questions ("month-to-month contract?" → "tenure < 12?") ending in an answer | One doctor asking questions |
| **Random forest** | Hundreds of trees, each on a random part of the rows and columns, then a **vote** | 300 doctors voting |
| **Gradient boosting** | Trees built **one after another**, each one fixing the mistakes of the ones before | A student who studies only their mistakes after each test |

Trees need no scaling: they only ask "is this value above a threshold?"

### Setup

- Telco churn, 30 one-hot features, target `Churn == "Yes"`.
- One 80/20 split for all three models, `random_state=42`, `stratify=y` (same 27% churn in both parts).
- Metric: **ROC AUC** (data is imbalanced, so not accuracy). Needs probabilities: `predict_proba(X)[:, 1]`.

Code: [`labs/d16-trees/compare.py`](../labs/d16-trees/compare.py)

### Results

| Model | Train AUC | Validation AUC |
|---|---|---|
| DecisionTree | 1.000 | 0.647 |
| RandomForest (300 trees) | 1.000 | 0.827 |
| HistGradientBoosting | 0.950 | **0.835** |

### What it means

- **Single tree overfits badly:** perfect on train (1.000), weak on new customers (0.647). With no depth limit it keeps asking questions until every training customer has their own leaf, so it memorized the data.
- **Random forest also scores 1.000 on train**, but 0.827 on validation. Each tree memorizes, but each memorizes **different** noise, so the vote cancels most of it out.
- **Gradient boosting wins (0.835)** with the smallest gap: it adds small trees step by step, so it learns the pattern without fully memorizing.
- An ensemble beats one tree by **+0.19 AUC** with no tuning at all.

## Task 2: Why trees usually win on tabular data

### 3 reasons

| # | Trees get it for free | A linear model needs | Day 14 proof |
|---|---|---|---|
| 1 | **Non-linearity and interactions:** a split like "quality high **and** size big" is just two questions in a row | Hand-made features like `OverallQual × GrLivArea` | We built `QualxSF` by hand to drop RMSE |
| 2 | **Mixed types and messy data:** splits work on any column; `HistGradientBoosting` handles blanks itself | Imputer, one-hot, scaling, all wired into a Pipeline | We needed `SimpleImputer` + `ColumnTransformer` |
| 3 | **Monotone transforms don't matter:** `x`, `log(x)` or `x²` give the same splits (order is the same), so no scaling, no log | Scaling for gradient descent, logs for skewed columns | Day 13 scaling experiment |

### Test 1: house prices (Day 14 data)

| Model | Features | Validation RMSE |
|---|---|---|
| LinearRegression | Raw numeric columns | $36,840 |
| LinearRegression | + `QualxSF` + one-hot `Neighborhood` (all of Day 14's work) | $31,862 |
| **HistGradientBoosting** | **Raw numeric columns, no imputer, no new features** | **$30,076** |

Zero feature work and the tree model still beat all of Day 14's hand engineering.

### Test 2: churn (honest result)

| Model | Validation AUC |
|---|---|
| **LogisticRegression** (scaled) | **0.842** |
| HistGradientBoosting | 0.835 |

Here the linear model wins slightly. Churn is driven by a few simple, mostly one-direction signals (short tenure, month-to-month contract, high monthly charges), so a straight line is already enough.

### Rule

- Trees **usually** win on tabular data because they handle interactions, mixed types, blanks and skewed columns without hand work.
- They do **not always** win. Always train a simple linear baseline and compare on the same split. If they tie, pick the linear model: faster, smaller and easier to explain.
