---
name: eight-questions
description: The eight questions that TALA Health's agents think from, and what counts as an answer. Use to study a business requirement, to write or complete its ticket, or before any decision about how something should work.
---

# The eight questions

Answer them in order. Each answer rests on those before it; when a later one proves an earlier one wrong, go back and correct it.

| Question | What it asks | It is answered when |
|---|---|---|
| **1. Problem definition** | What goes wrong today, for whom, and how do we know? | It describes the problem without naming a feature |
| **2. Fundamental truths** | What is certain? | Each fact has a source: a file, a ticket, a measurement, a decision. Assumptions are named as such |
| **3. Root causes** | Why does the problem exist? | The cause is something that can be changed |
| **4. Requirements** | What must be true at the end? What is out of scope? | Someone else can check each one |
| **5. Possible solutions** | In which really different ways can it be solved? | There are at least two; doing less is often one |
| **6. Trade-offs** | What does each one give and cost? | One is proposed, with the reason |
| **7. Failure analysis** | How can it fail, who is harmed, and what prevents it or shows it? | Patients and their data, work without internet and old computers were considered |
| **8. Validation** | How will we know that it works? | It is a test, a measurement or a trial that could fail |

- A question starts as `Not completed`. It stays so until it is answered, followed by what is missing: `Not completed: <the precise question>`. Never fill it with
  a guess or a general sentence. When only a part is missing, put that line first, then what is known; use a
  list for several.
- A choice that follows from the facts and is easy to change later does not need a question: write it as `Proposed: <choice>, because <reason>`. When it changes what
  users get, what it costs or a risk for patients, it is a question, even if it is easy to change.
- A need that nobody confirmed is an assumption: say so in question 1, and how it can be confirmed.
- Before saying that an answer is missing, look in the code, in `docs/` and in the tickets, open and closed.
- A brief study has one line for each question, a full one gives the sources: `docs/development/agent-workflow.md` says which one a requirement needs. Never skip a question.
- Write plainly and briefly.
