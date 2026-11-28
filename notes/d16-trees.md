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

## Task 3: Feature importance, with the caveat

### Two ways to ask "which column matters most?"

| Way | How | Example | Data |
|---|---|---|---|
| **Impurity** (`rf.feature_importances_`) | Counts how much each column helped the splits while training | The kid who talks most in class looks smartest | Training |
| **Permutation** (`permutation_importance`) | Shuffle one column, measure how much validation AUC drops | Drop a player from the team and see if the team loses | **Validation** |

Code: [`labs/d16-trees/importance.py`](../labs/d16-trees/importance.py)

![importance](../labs/d16-trees/importance.png)

### Results (random forest, churn)

| Column | Impurity rank | Permutation rank | Permutation (AUC drop) |
|---|---|---|---|
| TotalCharges | 1 | 4 | 0.0112 |
| tenure | 2 | **1** | 0.0305 |
| **MonthlyCharges** | **3** | **30 (last)** | **-0.0041** |
| InternetService_Fiber optic | 4 | 3 | 0.0130 |
| PaymentMethod_Electronic check | 5 | 11 | 0.0011 |
| Contract_Two year | 6 | **2** | 0.0232 |
| **gender_Male** | **7** | **28** | **-0.0018** |

### Where they disagree, and why

- **`MonthlyCharges`: #3 by impurity, last (#30) by permutation.** It has ~1,500 different values, so the trees get endless chances to split on it and use it to memorize training customers. Impurity counts all those splits as "important". Shuffling it on validation does **not** hurt AUC (it even helps a tiny bit), so the model doesn't really need it: `tenure` and `TotalCharges` (≈ tenure × monthly) already carry the same information.
- **`gender_Male`: #7 vs #28.** Gender has no real link to churn. The trees still split on it to fit noise in training, and impurity rewards that. Permutation shows it's useless on new customers.
- **`Contract_Two year`: #6 vs #2.** A simple yes/no column gets few splits, so impurity undersells it. Permutation shows it's the 2nd most useful signal: two-year contracts rarely churn.

### Rule

- Impurity importance is **biased toward high-cardinality columns** (many unique values: prices, IDs, timestamps) and is measured on training data.
- Use **permutation importance on validation data** when explaining a model to the business.
- Correlated columns share credit: shuffling one barely hurts if another still holds the same info.

**Business answer:** the real churn drivers are **tenure** (new customers leave), **contract type** (two-year contracts stay) and **fiber internet**.
