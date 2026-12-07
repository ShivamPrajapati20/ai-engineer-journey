# Day 33: Few-shot prompting

Code: [`labs/d33-cot/fewshot.py`](../labs/d33-cot/fewshot.py) · misses: [`fewshot_results.json`](../labs/d33-cot/fewshot_results.json)

**Task:** classify 20 ledger lines into Office Supplies, Software, Travel, Meals, Utilities or Professional Services, with structured output (`Literal` labels, Day 32). Our books have **house rules a model can't guess**: cloud hosting is booked as **Utilities**, an Uber ride is Travel but **Uber Eats is Meals**.

## Task 3: Zero-shot vs few-shot (same 20 items)

| Prompt | Accuracy | Misses |
|---|---|---|
| Zero-shot | 15/20 | all 5 cloud-hosting bills → Software |
| Few-shot, 3 easy examples (Staples, Delta, Microsoft 365) | 15/20 | the same 5 |
| **Few-shot, 3 edge-case examples (AWS → Utilities, Uber → Travel, Uber Eats → Meals)** | **17/20** | Azure, Vercel, Heroku → Software |

## Task 4: Which example set won, and why

**The edge-case set won (17/20 vs 15/20).**

My theory:
- **Easy examples teach what the model already knows.** Staples = Office Supplies adds zero information, so the easy set scored the same as zero-shot, with the same misses.
- **Edge cases teach the house rules.** One `AWS → Utilities` example moved Google Cloud and DigitalOcean to Utilities too: the model generalized the rule to similar providers.
- **One example isn't enough to teach a rule fully.** Azure, Vercel and Heroku still went to Software; they look less like "a cloud bill" than AWS does.
- Uber vs Uber Eats was already right zero-shot, so those two examples added little here.

**Takeaways:**
1. Spend example slots on the **cases the model gets wrong**, not on obvious ones.
2. For a hard rule, **state it in words too** ("cloud hosting = Utilities") and show 2 to 3 varied examples of it.
3. Measure on the same items every time, or you can't tell a better prompt from luck.
