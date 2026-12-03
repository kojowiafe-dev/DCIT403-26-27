"""Lab 1 diagnostic: ask the model three questions and record the answers.

Reads three questions from questions.txt, sends each to the model named in
LLM_MODEL through LiteLLM, and writes the answers plus total tokens used to
answers.md (both files sit next to this script).
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
QUESTIONS_FILE = HERE / "questions.txt"
ANSWERS_FILE = HERE / "answers.md"
NUM_QUESTIONS = 3


def read_questions(path: Path) -> list[str]:
    if not path.exists():
        sys.exit(f"Error: {path.name} not found in {path.parent}.")
    questions = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(questions) < NUM_QUESTIONS:
        sys.exit(f"Error: {path.name} must contain {NUM_QUESTIONS} questions, found {len(questions)}.")
    return questions[:NUM_QUESTIONS]


def main() -> None:
    load_dotenv()
    model = os.getenv("LLM_MODEL")
    if not model:
        print(
            "LLM_MODEL is not set.\n"
            "Add a line such as LLM_MODEL=groq/openai/gpt-oss-20b to your .env file "
            "(see .env.example), or export it in your shell, then run this script again."
        )
        sys.exit(1)

    # Imported here so the missing-model message appears without waiting for LiteLLM to load.
    from litellm import completion

    questions = read_questions(QUESTIONS_FILE)
    results = []
    total_tokens = 0

    for i, question in enumerate(questions, start=1):
        print(f"[{i}/{len(questions)}] {question}")
        try:
            resp = completion(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant. Answer concisely."},
                    {"role": "user", "content": question},
                ],
                temperature=0,
            )
        except Exception as exc:  # report the failure for this question and carry on
            print(f"  call failed: {exc}")
            results.append((question, f"_Error: {exc}_", 0))
            continue

        answer = (resp.choices[0].message.content or "").strip()
        tokens = resp.usage.total_tokens if resp.usage else 0
        total_tokens += tokens
        results.append((question, answer, tokens))
        print(f"  {tokens} tokens")

    lines = ["# Lab 1 Diagnostic: Answers", "", f"**Model:** `{model}`", ""]
    for i, (question, answer, tokens) in enumerate(results, start=1):
        lines += [f"## Q{i}. {question}", "", answer, "", f"_Tokens: {tokens}_", ""]
    lines += [f"**Total tokens used:** {total_tokens}", ""]
    ANSWERS_FILE.write_text("\n".join(lines), encoding="utf-8")

    print(f"\nWrote {ANSWERS_FILE.name}. Total tokens used: {total_tokens}")


if __name__ == "__main__":
    main()
