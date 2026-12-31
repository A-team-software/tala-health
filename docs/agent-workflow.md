# The agents' workflow

[Claude Code agents](https://code.claude.com/docs/en/sub-agents) that take a business requirement to a delivered version. The product manager decides at each gate.

```mermaid
flowchart TD
    BR[Business requirement] --> SA[Scrum & Agile: the eight questions]
    SA -->|a question has no answer| ASK[Product manager tagged on the board]
    ASK -->|answer| SA
    SA --> TC[Technical challenges, in the backlog]
    TC --> PM{Product manager chooses the task}
    PM --> TP[Task planner: full plan and subtasks]
    TP --> OK{Product manager approves the plan}
    OK --> NEXT[Coding, Code review, UML, Design patterns, Deployment]
    NEXT -->|reports, blockers and questions| SA
```

| Layer | What it does | Agent |
|---|---|---|
| Scrum & Agile | Turns requirements into technical challenges, and manages the project | [`scrum-agile`](../.claude/agents/scrum-agile.md) |
| Task planner | Plans the chosen task and cuts it into subtasks | Not yet: #82 |
| Coding | Writes the code and its tests | Not yet: #72 |
| Code review | Looks for bugs and broken rules | Not yet: #73 |
| UML | Makes the diagrams match the code | Not yet: #74 |
| Design patterns | Checks the structure of the code | Not yet: #75 |
| Deployment | Prepares the version | Not yet: #76 |

## Use it

In Claude Code, in a session started after the agents were last changed:

- "Ask the scrum-agile agent to study this requirement: ..."
- "Ask the scrum-agile agent what is waiting for me."

## How the layers work together

- Every agent thinks from [the eight questions](../.claude/skills/eight-questions/SKILL.md). What is not known stays `Not completed`.
- The ticket is their shared memory. Each layer ends with [a report](../.claude/skills/agent-report/SKILL.md) to Scrum & Agile.
- Only Scrum & Agile tags the product manager, on [the board](../.claude/skills/project-board/SKILL.md). The other layers bring it their questions.

## The ticket of a business requirement

Its title is the result wanted. The text:

```markdown
**When:** before what, or after which ticket

One or two sentences: who needs what.

## 1. Problem definition
Not completed

## 2. Fundamental truths
Not completed

## 3. Root causes
Not completed

## 4. Requirements
Not completed

## 5. Possible solutions
Not completed

## 6. Trade-offs
Not completed

## 7. Failure analysis
Not completed

## 8. Validation
Not completed

**Done when**
- [ ] A result that can be checked
```

## The ticket of a technical challenge

Its title is the difficulty to overcome. It is attached to its requirement, which holds the eight answers:

```markdown
**Requirement:** #<number>

**Challenge:** what is technically difficult, and why
**Part of the system:** folders and programs concerned
**Value:** what becomes possible once it is solved
**Risks:** what can go wrong, from question 7
**Depends on:** other challenges, tickets or decisions
**Validation:** how we will know that it is solved, from question 8

## Plan
Not completed

## Subtasks
Not completed
```

The task planner completes the last two, once the product manager has chosen the challenge.

## Add a layer

1. Its agent in `.claude/agents/`, with `eight-questions` and `agent-report` under `skills`, and only the tools it needs.
2. What it receives, what it leaves on the ticket, and when it sends the work back.
3. Its line in the table above.
