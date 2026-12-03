# Lab 1 Diagnostic: Answers

**Model:** `groq/openai/gpt-oss-20b`

## Q1. What is an intelligent agent?

An **intelligent agent** is a system that perceives its environment through sensors, processes that information (often using reasoning, learning, or planning), and takes actions via actuators to achieve goals or maximize some notion of success. It combines perception, decision‑making, and action in a way that adapts to changing conditions.

_Tokens: 215_

## Q2. What does PEAS stand for, and why is it useful when designing an agent?

**PEAS** is an acronym used to describe the key components of an agent’s design:

| P | E | A | S |
|---|---|---|---|
| **Performance measure** – the criteria that define success (e.g., speed, accuracy, cost). |
| **Environment** – the external world the agent operates in (e.g., a game board, a robot’s surroundings). |
| **Actuators** – the means by which the agent affects the environment (e.g., motors, API calls). |
| **Sensors** – the means by which the agent perceives the environment (e.g., cameras, microphones, sensors). |

### Why it’s useful

1. **Clarifies the problem** – By explicitly listing these four elements, designers can see what the agent must achieve, where it operates, and how it interacts with the world.
2. **Guides architecture** – Knowing the sensors and actuators informs the choice of perception and action modules; the performance measure drives the choice of algorithms.
3. **Facilitates evaluation** – A clear performance metric lets you test and compare different agent designs objectively.
4. **Promotes modularity** – Separating environment, perception, action, and evaluation encourages reusable components and easier debugging.

In short, PEAS provides a structured framework that turns an abstract “agent” idea into a concrete, testable design.

_Tokens: 482_

## Q3. What is the difference between a fully observable and a partially observable environment?

**Fully observable**: At every time step the agent can see the entire state of the environment (e.g., the exact positions of all objects).  
**Partially observable**: The agent only receives incomplete or noisy observations; it must infer or maintain a belief about the true state.

_Tokens: 214_

**Total tokens used:** 911
