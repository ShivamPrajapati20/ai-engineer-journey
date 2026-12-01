# Day 19: ML consolidation (interview answers)

Under the [focused plan](../docs/focused-plan.md) I skipped building the fraud-detection project: my resume already has a classic ML project, and the next resume slots go to LLM / RAG / agent projects. I kept the two interview questions, answered with my churn numbers. The same structure works for any ML project; swap in its numbers.

## Q1: "Why did the model flag this customer?"

Cite the top features, measured with **permutation importance on validation data** (not impurity, which is biased toward high-cardinality columns, Day 16):

| Rank | Feature | AUC drop when shuffled |
|---|---|---|
| 1 | `tenure` | 0.031 |
| 2 | `Contract_Two year` | 0.023 |
| 3 | `InternetService_Fiber optic` | 0.013 |

**Answer:** "This customer is 3 months in, on a month-to-month contract, with fiber internet. Those are the three strongest churn signals in the model: new customers leave, two-year contracts stay, and fiber customers churn more."

## Q2: "How do I know the model is actually good?"

| Evidence | Numbers |
|---|---|
| Baselines on the same split | majority 0.500 → tenure only 0.759 → **logistic regression 0.842** |
| Fancier model compared fairly | HistGradientBoosting 0.835 did **not** beat the baseline, so I kept logistic regression |
| Validation protocol | Stratified 80/20 split, `random_state=42`, two runs give identical metrics |
| Metric choice | AUC + recall, not accuracy (majority gets 73.5% accuracy with 0 recall) |
| Leakage checks | 0 duplicate customers; preprocessing inside the Pipeline; a leaky `ChurnReason` column scored 1.000 and was dropped |

**Answer:** "It beats three baselines on the same stratified split, a more complex model couldn't beat it, I report AUC and recall instead of accuracy, and I checked for leakage: an AUC of 1.0 from a leaky column was caught and removed."
