# Lab 2 Step 1: Baseline (model on its own, no tools)

**Model:** `groq/openai/gpt-oss-20b` (called through LiteLLM, default temperature, no system prompt)
**Script:** `lab02/baseline.py`
**Date:** 2026-12-03

## Budget question (asked three times)

> I have GHS 1,200. I want 4 bags of rice at GHS 185 each and 3 gallons of oil at GHS 95 each. How much will I have left?

Correct answer: 4 × 185 = 740; 3 × 95 = 285; 740 + 285 = 1,025; 1,200 − 1,025 = **GHS 175**.

| Run | Model's working | Final answer | Arithmetic correct? |
|---|---|---|---|
| 1 | 740 + 285 = 1,025; 1,200 − 1,025 = 175 | GHS 175 | ✅ Correct |
| 2 | 740 + 285 = 1,025; 1,200 − 1,025 = 175 | GHS 175 | ✅ Correct |
| 3 | 740 + 285 = 1,025; 1,200 − 1,025 = 175 | GHS 175 | ✅ Correct |

All three runs were correct and consistent. The model did the arithmetic "in its head" (token prediction), with nothing outside the model checking it.

## Factual questions

| Question | Model's answer | How confident it sounded | Correct? |
|---|---|---|---|
| What is the capital of the Bono East Region? | "The capital of the Bono East Region (Ghana) is **Techiman**." | Fully confident, a flat statement with no hedging | ✅ Correct (checked with `wiki_lookup("Techiman")`) |
| What is the capital of the Savannah Region of Ghana? | "The capital of the Savannah Region of Ghana is **Damongo**. It serves as the administrative center of the region, which was created in 2019 as one of Ghana's newest regions." | Fully confident, and added extra detail it was not asked for | ✅ Correct |

## Observations

- The model was right on all five questions in this run. With small numbers like these, a capable model usually gets the arithmetic right, but nothing guarantees it: the answer comes from predicting text, not from computing.
- The model sounded equally confident on both factual answers. Its tone would be the same if it were wrong, so confidence is not evidence of correctness. That is the reason to ground facts in a lookup tool and arithmetic in a calculator.
