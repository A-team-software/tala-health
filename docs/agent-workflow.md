# The agents' workflow

Agents of [Claude Code](https://code.claude.com/docs/en/sub-agents) that take a requirement to a finished version. The product manager decides; the
agents prepare, do and check.

| Step | Agent | What it does | Ready |
|---|---|---|---|
| 1 | [`scrum`](../.claude/agents/scrum.md) | Opens and follows the ticket, calls each agent, reports to the product manager | Yes |
| 2 | [`agile`](../.claude/agents/agile.md) | Makes the problem clear: points 1 to 4 | Yes |
| 3 | [`task-planner`](../.claude/agents/task-planner.md) | Chooses the solution: points 5 to 8, the plan and its subtasks | Yes |
| | **Product manager** | **Approves the plan** | |
| 4 | Coding | Writes the code and its tests, one subtask at a time | #72 |
| 5 | Code review | Looks for bugs and broken rules | #73 |
| 6 | UML | Makes the diagrams match the code | #74 |
| 7 | Design patterns | Checks that the structure is simple and follows the project's design | #75 |
| 8 | Deployment | Prepares the version and its notes | #76 |
| | **Product manager** | **Approves each merge, version and signature** | |

Code review and Design patterns can send the work back to Coding; new code is then reviewed again. After two returns, Scrum asks the product manager.

## Use it

In Claude Code: "Ask the scrum agent to start on: ...", "... to continue #43", or "... what is waiting?". Each agent can also be called alone.
Agents are read when a session starts: open a new one after they change.

## How agents work together

- **The thinking base**: every agent thinks from the same eight points ([`thinking-base`](../.claude/skills/thinking-base/SKILL.md)).
- **The ticket is their only shared memory.** Each agent reads it, does its step and leaves a report in a comment
  ([`project-report`](../.claude/skills/project-report/SKILL.md)). Scrum finds the reports ([`check-reports`](../.claude/skills/check-reports/SKILL.md)),
  answers them and calls the next agent.
- **An agent does only its step.** What it finds outside goes in its report.

## The form of a ticket

The title says the result, not the activity: "Send each hospital a monthly report". The text:

```markdown
**When:** before what, or after which ticket

One or two sentences for someone who does not know the subject.

## In short
Not completed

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

## Plan
Not completed

## Subtasks
Not completed

**Done when**
- [ ] A result that can be checked
```

"In short" is what the product manager reads to decide: the solution, the subtasks and the questions. Long parts are folded, with an empty line after
the `summary`:

```markdown
<details><summary>Points 5 to 8 and the plan</summary>

...

</details>
```

A **subtask** is a ticket attached to another one (a GitHub sub-issue). It is short, as its thinking is in the parent: the result, the steps of the plan
that it covers, what it depends on, and its "Done when".

## Add an agent

1. `.claude/agents/<name>.md`, with `thinking-base` and `project-report` under `skills`, and only the tools it needs.
2. What it receives, what it must leave on the ticket, and when it sends the work back.
3. Its line in the table above. The other agents do not change.
