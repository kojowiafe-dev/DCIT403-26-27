"""Lab 2: a ReAct agent from scratch (no framework).

The model only writes text naming a tool. This code parses that text, runs
the tool, and feeds the result back as an Observation.

Usage:
    python react_agent.py                 # run all lab questions, save traces
    python react_agent.py "your question" # run one question, save next trace
"""

import json
import os
import re
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

from tools import TOOLS

EVIDENCE = Path(__file__).resolve().parent / "evidence"

SYSTEM_PROMPT = """You are a helpful assistant for a trader at Makola Market. You answer questions by reasoning step by step. You have NO function-calling ability: you choose an action by writing it as plain text, and a program reads your text and runs it.

Actions you can write:
- calculator: evaluates an arithmetic expression using + - * / and brackets, e.g. 4*185 + 3*95. Use it for ALL arithmetic; never compute in your head.
- wiki_lookup: returns the summary of the English Wikipedia page with the given title, e.g. Bono East Region.
- finish: gives the final answer to the user.

On every step reply in plain text with exactly these three lines and nothing else:
Thought: <your reasoning>
Action: calculator | wiki_lookup | finish
Action Input: <input for the action, or the final answer if finish>

After each calculator or wiki_lookup action you will receive a line starting with "Observation:". Never write an Observation yourself. Write exactly one Action per reply.

Example (each block is a separate reply; the Observation lines come from the program):
Question: I have GHS 500. I buy 2 tins of milk at GHS 30 each. How much is left?
Thought: I need the total cost first: 2 x 30.
Action: calculator
Action Input: 2*30
Observation: 60
Thought: Now subtract the cost from the budget.
Action: calculator
Action Input: 500 - 60
Observation: 440
Thought: I have the answer.
Action: finish
Action Input: You will have GHS 440 left."""

ACTION_RE = re.compile(r"Action:\s*(\w+)\s*\nAction Input:\s*(.*)", re.DOTALL)

FORMAT_HELP = ("Your reply could not be parsed. Reply with exactly three lines:\n"
               "Thought: <your reasoning>\n"
               "Action: calculator | wiki_lookup | finish\n"
               "Action Input: <input>")

# Part B questions: the budget question (Step 4) and five more (Step 5).
LAB_QUESTIONS = [
    "I have GHS 1,200. I want 4 bags of rice at GHS 185 each and 3 gallons of oil "
    "at GHS 95 each. How much will I have left?",
    # needs both tools
    "In what year was Kwame Nkrumah born, and how many years before 2026 was that?",
    # needs both tools
    "According to Wikipedia, what is Ghana's area in square kilometres, and what is "
    "the average area of each of its 16 regions?",
    # needs both tools
    "What is the surface area of Lake Volta in square kilometres according to "
    "Wikipedia, and what is half of that area?",
    # Wikipedia page that does not exist
    "What does Wikipedia say about the Makola Flying Yam Festival of 1823?",
    # needs no tool
    "Say a friendly one-sentence greeting to a customer at my shop.",
    # deliberately badly worded
    "rice 4 185 oil 3 95 got 1200 how much left??",
]


def parse(text):
    m = ACTION_RE.search(text)
    if not m:
        return None, None
    return m.group(1).strip(), m.group(2).strip()


def recover_native_call(error_text):
    """Some models (e.g. gpt-oss on Groq) sometimes emit a native function call
    instead of plain text, which Groq rejects with tool_use_failed. The rejected
    output is in failed_generation; recover the intended action from it.
    Returns (action, input) or (None, None)."""
    m = re.search(r'(\{"error":.*\})', error_text, re.DOTALL)
    if not m:
        return None, None
    try:
        gen = json.loads(m.group(1))["error"].get("failed_generation", "")
    except (ValueError, KeyError, AttributeError):
        return None, None
    try:
        call = json.loads(gen)
        name, args = call.get("name"), call.get("arguments", {})
        if isinstance(args, dict) and "Action" in args:      # Thought/Action packed as arguments
            return args["Action"], str(args.get("Action Input", ""))
        if isinstance(args, dict) and args:                   # e.g. {"expression": "4*185"}
            return name, str(next(iter(args.values())))
    except (ValueError, AttributeError):
        pass
    action, action_input = parse(gen)                         # plain ReAct text inside the call
    if action_input:
        action_input = action_input.rstrip('}" \n')           # drop the call's closing brace
    return action, action_input


def next_trace_path() -> Path:
    EVIDENCE.mkdir(exist_ok=True)
    n = 1
    while (EVIDENCE / f"trace_{n}.txt").exists():
        n += 1
    return EVIDENCE / f"trace_{n}.txt"


def run_agent(question, max_steps=6, model=None, save=True):
    import litellm
    from litellm import completion

    litellm.drop_params = True  # the Gemini backup model rejects some params (e.g. temperature)
    model = model or os.getenv("LLM_MODEL")
    messages = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Question: {question}"}]
    trace = [f"Model: {model}", f"Question: {question}", ""]
    total_tokens = 0
    answer = None

    def log(line=""):
        print(line)
        trace.append(line)

    def call_model():
        """One model call. Returns (reply_text, tokens) or raises. Waits and
        retries (up to 3 times) when the free tier's rate limit is hit."""
        for attempt in range(4):
            try:
                resp = completion(model=model, messages=messages,
                                  stop=["Observation:"], temperature=0)
                # Calls the provider rejects (e.g. tool_use_failed) report no usage,
                # so the total undercounts when such repairs happen.
                tokens = resp.usage.total_tokens if resp.usage else 0
                return (resp.choices[0].message.content or "").strip(), tokens
            except Exception as e:
                if "rate_limit" not in str(e).lower() or attempt == 3:
                    raise
                m = re.search(r"try again in ([\d.]+)s", str(e))
                wait = min(float(m.group(1)) + 1 if m else 10, 60)
                log(f"[agent] Rate limit hit; waiting {wait:.0f}s and retrying.")
                time.sleep(wait)

    print("\n".join(trace))
    previous = None
    for step in range(1, max_steps + 1):
        log(f"--- step {step} ---")
        try:
            reply, tokens = call_model()
            total_tokens += tokens
            action, action_input = parse(reply)
        except Exception as e:
            err = str(e)
            if "tool_use_failed" in err:
                # Reactive repair: the model emitted a native function call.
                action, action_input = recover_native_call(err)
                if action is not None:
                    log("[agent] Model emitted a native function call; recovered it as:")
                    reply = f"Action: {action}\nAction Input: {action_input}"
                else:
                    log("[agent] Model emitted a native function call that could not be recovered.")
                    reply = ""
            elif "output_parse_failed" in err:
                log("[agent] Provider could not parse the model's output.")
                action, action_input, reply = None, None, ""
            else:
                log(f"[agent] Model call failed: {err}")
                answer = f"(stopped: model call failed: {err.splitlines()[0]})"
                break

        messages.append({"role": "assistant", "content": reply or "(no valid reply)"})
        if reply:
            log(reply)

        if action is None:
            observation = ("Your reply was empty. " if not reply else "") + FORMAT_HELP
        elif action == "finish":
            answer = action_input
            break
        elif action not in TOOLS:
            observation = (f"Unknown action '{action}'. "
                           f"Use one of: {', '.join(TOOLS)}, finish.")
        else:
            # Tool inputs are one line; ignore anything the model added after it.
            tool_input = action_input.splitlines()[0].strip() if action_input else ""
            if (action, tool_input) == previous:
                observation = ("You already ran this exact action; its result is above. "
                               "Use that result, or choose a different action.")
            else:
                try:
                    observation = TOOLS[action](tool_input)
                except Exception as e:
                    observation = f"Error: tool {action} failed ({e})."
            previous = (action, tool_input)

        log(f"Observation: {observation}")
        messages.append({"role": "user", "content": f"Observation: {observation}"})
    else:
        log(f"[agent] Reached max_steps={max_steps} without finishing.")
        answer = "(stopped: reached the step limit without an answer)"

    log("")
    log(f"Final answer: {answer}")
    log(f"Total tokens: {total_tokens}")

    if save:
        path = next_trace_path()
        path.write_text("\n".join(trace) + "\n", encoding="utf-8")
        print(f"[saved {path.relative_to(EVIDENCE.parent)}]")
    return answer


def main():
    load_dotenv()
    if not os.getenv("LLM_MODEL"):
        sys.exit("LLM_MODEL is not set. Add it to your .env file (see .env.example).")
    questions = [" ".join(sys.argv[1:])] if len(sys.argv) > 1 else LAB_QUESTIONS
    for q in questions:
        run_agent(q)
        print()


if __name__ == "__main__":
    main()
