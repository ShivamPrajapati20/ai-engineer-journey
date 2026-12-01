# Day 18: The ML workflow end to end

Focus: one repeatable pattern for every project.

## Task 1: The 7 steps

| # | Step | Question | Churn example |
|---|---|---|---|
| 1 | **Problem framing** | What do we predict, and what action does it drive? | Who will leave, so we can offer a retention discount |
| 2 | **Data** | Where is it, is it clean? | `telco.csv`; fixed blank `TotalCharges` |
| 3 | **Split** | Train / validation / test, seeded | 80/20, `stratify=y`, `random_state=42` |
| 4 | **Baseline** | What does the simplest approach score? | Majority, single feature, logistic regression |
| 5 | **Model** | The real model | Gradient boosting, random forest |
| 6 | **Evaluate** | Right metric, compared with the baseline | AUC, recall |
| 7 | **Package** | Save the model, serve it | `joblib.dump` → FastAPI → Docker |

**Remember:** Problem, Data, Split, Baseline, Model, Evaluate, Package.

## Task 2: Always build the stupid baseline first

A baseline is the simplest thing that could work. If "tomorrow's weather = today's weather" is already 70% right, a weather model must beat 70% to be worth anything.

Code: [`labs/d18-e2e/baselines.py`](../labs/d18-e2e/baselines.py)

| Baseline | AUC | Accuracy | Recall |
|---|---|---|---|
| 1. Majority (always "stays") | 0.500 | 0.735 | 0.000 |
| 2. Single feature (`tenure`) | 0.759 | 0.732 | 0.000 |
| 3. Logistic regression (all features) | **0.842** | **0.807** | **0.567** |

### What it means

- **Majority = the accuracy trap (Day 12).** 73.5% accuracy while catching **zero** churners. Any model below 73.5% accuracy is worse than doing nothing.
- **`tenure` alone ranks customers well (AUC 0.759)** but recall is 0: with one feature the predicted churn probability never crosses 0.5, so it never says "yes". A lower threshold would fix that (Day 12).
- **Logistic regression is the bar: AUC 0.842.** Day 16's best tree model (HistGradientBoosting, 0.835) does **not** beat it, so on this data the simple model wins.

**Rule:** every later model must beat baseline 3 on the same split and metric, or it doesn't ship.

## Task 3: The whole loop in one file

Code: [`labs/d18-e2e/run.py`](../labs/d18-e2e/run.py) (55 lines)

```
load -> split -> pipeline -> fit -> evaluate -> joblib.dump
```

### Key choices

| Choice | Why |
|---|---|
| `SEED = 42` in one place | Same split and same result on every run |
| One-hot **inside** the Pipeline (`ColumnTransformer` + `OneHotEncoder`), not `pd.get_dummies` | `get_dummies` on one new customer makes different columns than training. The Pipeline remembers the training columns, so raw rows go in and predictions come out |
| `handle_unknown="ignore"` | A new category in production doesn't crash (Day 14) |
| `joblib.dump(model, "churn_model.joblib")` | Train once, load anywhere. The API will `joblib.load` it at startup and only call `predict` per request |
| `metrics.json` | Scores saved as a file, ready for the README and CI checks later |
| `*.joblib` git-ignored | Model files are build outputs: rebuild with `python run.py` |

### Proof

`python run.py` twice → identical output both times:

```json
{"auc": 0.8421, "accuracy": 0.8055, "recall": 0.5588}
```

`churn_model.joblib` and [`metrics.json`](../labs/d18-e2e/metrics.json) were created. AUC matches the logistic baseline (0.842).

## Task 4: Hunt for leakage

### Two kinds

| Kind | Meaning | Example |
|---|---|---|
| **Target leakage** | A feature holds the answer and isn't known at prediction time | A page of the answer key slipped into the exam |
| **Train-test contamination** | Validation information gets into training | Seeing the mock test questions before the test (Day 13) |

**The question for every column:** "At the moment I make the prediction, will I know this value?" If not, drop it.

### Experiment: a leaky column

Code: [`labs/d18-e2e/leakage.py`](../labs/d18-e2e/leakage.py)

`ChurnReason` ("Competitor offer", "Price too high", ...) is only filled **after** a customer leaves. I simulated it (the bigger IBM version of this Telco dataset has real columns like `Churn Reason` and `Churn Score`).

| Features | Validation AUC |
|---|---|
| With `ChurnReason` | **1.000** (too good to be true) |
| Without `ChurnReason` | 0.842 |

**Feature to drop in production: `ChurnReason`.** It's written after the churn happens, so for the customers we actually score (still active) it's always empty. The model learned "reason filled = churned", which is perfect in training and useless in production.

**Red flag:** a validation score close to 1.0 on a hard business problem almost always means leakage, not a great model.

### Audit of my churn pipeline (`run.py`)

| Check | Result |
|---|---|
| Duplicate customers (same row in train and validation) | 0 ✅ |
| Scaler and encoder fit only on training rows | ✅ inside the Pipeline |
| `TotalCharges` blanks filled with a constant (0), not a dataset statistic | ✅ nothing learned from validation |
| Every column known at prediction time | ✅ except one caveat below |

**Caveat, `tenure` and `TotalCharges`:** in this snapshot, a churned customer's values stop at the month they left. In production they must be computed **as of the prediction date** from billing data, never from a later snapshot.
