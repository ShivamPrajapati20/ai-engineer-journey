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
