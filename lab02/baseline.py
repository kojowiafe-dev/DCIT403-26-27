"""Lab 2 Step 1: ask the model on its own (no tools) and print the answers
so they can be recorded in evidence/baseline.md."""

import os

from dotenv import load_dotenv
from litellm import completion

load_dotenv()
MODEL = os.getenv("LLM_MODEL")

BUDGET = ("I have GHS 1,200. I want 4 bags of rice at GHS 185 each and 3 gallons of oil "
          "at GHS 95 each. How much will I have left?")
FACTUAL = ["What is the capital of the Bono East Region?",
           "What is the capital of the Savannah Region of Ghana?"]

for i, q in enumerate([BUDGET] * 3 + FACTUAL, 1):
    r = completion(model=MODEL, messages=[{"role": "user", "content": q}], temperature=1)
    print(f"=== {i}. {q}\n{r.choices[0].message.content.strip()}\n")
