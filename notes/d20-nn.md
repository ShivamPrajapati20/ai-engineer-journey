# Day 20: Neural network intuition (focused plan, concepts only)

Under the [focused plan](../docs/focused-plan.md), Days 20 to 29 are compressed into 2 concept days. This is day 1.

## 1. A neuron = logistic regression

```
input → w·x + b → activation → output
```

One neuron is exactly what I built on Day 11. Nothing new.

## 2. A network = neurons in layers

```
Input (tenure, charges, contract) → Hidden (8) → Hidden (8) → Output (churn?)
```

- Hidden layers **build their own features**. On Day 14 I made `QualxSF` (quality × size) by hand; a network learns features like that by itself.
- Like an assembly line: each layer improves on the previous layer's work.

## 3. Why activations (ReLU) matter

- **ReLU:** negative → 0, otherwise keep the value.
- Without an activation, 10 layers collapse into **one straight line** (a linear model), because a linear function of a linear function is still linear. Same lesson as Day 14: adding `a + b` gives nothing new.
- The activation adds a **bend** (non-linearity). Stacking many bends lets the network draw curves and learn interactions like `a × b`. The activation itself doesn't multiply features; the bends make it possible.

## 4. How training works (one loop)

| Step | What happens | Exam example |
|---|---|---|
| 1. Forward pass | Input → output guess | Write the exam |
| 2. Loss | How wrong the guess is | Get the marks |
| 3. Backprop | Each weight's share of the error (chain rule, from output back to input) | Which topics lost marks? |
| 4. Gradient descent | Nudge each weight (Day 13) | Study those topics |

Runs per **batch**; one pass over all data = one **epoch** (Day 14).

## 5. Where deep learning fits

| Data | Best choice |
|---|---|
| Tables (Excel, SQL) | Trees / gradient boosting (Day 16) |
| Text, images, audio | Neural networks |

LLMs are neural networks because text is unstructured.

## Check question

**Q:** Remove ReLU from a 10-layer network. What is it now?
**My answer:** A straight line (a linear model). Adding linear layers gives nothing new, like `a + b` on Day 14.
**Correction:** the activation doesn't compute `a × b` itself. It adds a bend, and many bends together let the network learn curves and interactions like `a × b`.
