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
