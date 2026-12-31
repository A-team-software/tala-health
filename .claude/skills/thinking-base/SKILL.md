---
name: thinking-base
description: The eight points from which every TALA Health agent thinks before it acts, and which every ticket shows. Use before planning, coding, reviewing, designing or deploying anything, and when writing or completing a ticket.
---

# The thinking base

Work through these in order. Each one rests on those before it: a solution chosen before the problem is defined is a guess.

| Point | The question to answer |
|---|---|
| **1. Problem definition** | What goes wrong today, for whom, and how do we know? Not the feature that was asked for |
| **2. Fundamental truths** | What is certain, with its source: a file, a ticket, a measurement, an answer of the product manager? What is only assumed? |
| **3. Root causes** | Why does it happen? Ask again until the answer is something we can change |
| **4. Requirements** | What must be true at the end, and what is out of scope? |
| **5. Possible solutions** | At least two that really differ. "Do nothing" or "do less" is often one |
| **6. Trade-offs** | What each one costs and gives. Which one is chosen, and why |
| **7. Failure analysis** | How can the chosen one fail, who is harmed, and how is it prevented or noticed? Think of patients and their data, hospitals without internet, and old computers |
| **8. Validation** | How will we know that it works? A test, a measurement or a trial that could fail |

## Rules

- A point starts as `Not completed`, and stays so until it is answered. If it cannot be, write `Not completed: <what is missing, and who can give it>`. Never fill it with a guess or a general sentence.
- An assumption that would change the solution is a question to the product manager. Write it once, on the ticket, in the point that it holds up, as
  `To settle: <question> Recommended: <answer>, because <reason>`. A point with one is written but not settled. The answer replaces the line, with its date.
- If a later point proves an earlier one wrong, go back and correct it.
- Length follows the task: one line per point is enough for a small one.
- On a ticket, the eight points are about the ticket. For its own step, an agent goes through them again, and reports only what the ticket does not say already.
