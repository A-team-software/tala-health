# The agents' workflow

How a request becomes a reviewed pull request, with three [Claude Code agents](https://code.claude.com/docs/en/sub-agents). You talk to Claude Code as usual: the main session coordinates, with the [`deliver`](../../.claude/skills/deliver/SKILL.md) skill. The user is the product manager.

## The product goal

**The first pilot hospital uses TALA Health safely.**

Set by the product manager on 31 December 2026; only they change it. The work is ordered by what brings this goal closer.

## The two paths

```mermaid
flowchart LR
    ASK[Request] --> PATH{Which path?}
    PATH -->|full| PLAN[planner: study and plan]
    PLAN -->|risky plan| READ[reviewer reads the plan]
    READ --> OK{You approve the plan}
    PLAN -->|other plans| OK
    OK --> CODE[coder: change, tests, commit]
    PATH -->|short| CODE
    CODE --> REVIEW[reviewer judges the commit]
    REVIEW -->|refused| CODE
    REVIEW -->|passed| PR[coder opens the pull request]
    PR --> MERGE{You decide the merge}
```

| | Short | Full |
|---|---|---|
| **For** | The rest: a wording, a page of documentation, a test, a small fault, a small change of a screen | Anything that touches **a patient, their data, the model or its results, security, a licence, the database, an update or data at a hospital**, or something given outside the team. Also a need that is not clear. In doubt, this one |
| **You decide** | The merge | The plan, then the merge |
| **Ticket** | Only if there is one already | Always: it holds the study, the plan and your decision |

A **risky plan** concerns a patient, their data, the model, the database, security or an update at a hospital, or changes how parts work together. `reviewer` reads it before you do.

| Agent | What it does | What it never does |
|---|---|---|
| [`planner`](../../.claude/agents/planner.md) | Answers [the eight questions](../../.claude/skills/eight-questions/SKILL.md), then writes one plan | Code, or approve |
| [`coder`](../../.claude/agents/coder.md) | Makes the change in `.claude/worktrees/`, tests it, commits it, and opens the pull request once it passed | Push before the review, or merge |
| [`reviewer`](../../.claude/agents/reviewer.md) | Judges the exact commit, and runs the checks again | Correct what it judges |

A commit is never pushed before it passed, and a new commit is judged again. The third refusal stops the work, and you get both views. These are instructions, not a lock: the agents use your GitHub account.

Start a new session after an agent was changed. Then ask, for example: "Correct this sentence on the login screen", "Plan #117", "What is waiting for me?", "Update the diagrams".

## The ticket of the full path

Its title is the result wanted. What is not known stays `Not completed: <the precise question>`.

```markdown
One or two sentences: who needs what.

## The eight questions
1. **Problem definition:** ...
2. **Fundamental truths:** each fact with its source
3. **Root causes:** ...
4. **Requirements:** each one can be checked
5. **Possible solutions:** at least two
6. **Trade-offs:** the one proposed, and why
7. **Failure analysis:** patients and their data first
8. **Validation:** a check that could fail

## Plan
**Draft:** waits for the product manager

**Plan 1**, <date>, made from commit `<commit>`

**Result:** what will exist at the end
**Choices made:** <choice>, because <reason>
**Steps:** what changes, where. *Check:* one that could fail
**Parts:** one pull request | part 1: steps 1 to 3; part 2: ...
**Risks:** each one, and the step or the check that covers it
**Needed from a person:** ...
**Not in this plan:** ...
```

The decision takes the place of the "Draft" line: `**Approved:** Plan 1, <date>, by the product manager`, or `**Refused:** Plan 1, <date>: <reason>`. Only the main session writes it, after the product manager's own words. An approval is for one number, and the last line counts.

## The report of an agent

```markdown
### Report from <agent>

**Status:** done | question | blocked | sent back
**Verdict:** passed | refused (a commit), sound | to change (a plan): `reviewer` only
**Commit:** <full number>, <branch>, <folder>
**Result:** what exists now, with links
**Checked:** each check: passed, failed, or not run and why
**Remarks:** serious | minor, file:line, what goes wrong, and the instruction that should have prevented it
**Question:** what was looked at, the possible answers, the one recommended
**Outside this task:** what was noticed and not touched
```

Leave out the lines that would be empty. Anyone can read the repository: no patient, hospital, secret or [private finding](../../.claude/skills/private-finding/SKILL.md) on GitHub.

## The rules

What a change must respect, whoever writes it. `coder` reads them before starting, and `reviewer` checks them. In a separate folder they may not load by themselves: read them there.

| When the change touches | Read |
|---|---|
| Models, migrations, the history of exams, backups, TALA Central's collections | [`database.md`](../../.claude/rules/database.md) (DB) |
| The queue, Redis, the programs that the desktop app starts | [`cache.md`](../../.claude/rules/cache.md) (RD) |
| Python code, TALA Central's API, libraries | [`backend-api.md`](../../.claude/rules/backend-api.md) (API) |
| A screen or a text, in the app or TALA Central | [`ui-ux.md`](../../.claude/rules/ui-ux.md) (UI) |
| Workflows, `Makefile`, `scripts/` | [`ci-cd.md`](../../.claude/rules/ci-cd.md) (CI) |
| A diagram | [`UML_DESIGN_RULES.md`](../../.claude/rules/UML_DESIGN_RULES.md), named by its section |
| Anything, before its pull request; installers and versions | [`deployment.md`](../../.claude/rules/deployment.md) (DEP) |

- **A remark names the number of the rule**, such as DB-4, with the file, the line and what goes wrong. A number is never given to another rule.
- **Only the product manager accepts an exception**, for one pull request, which says why.
- **They apply to what a change adds or modifies.** Older code that breaks one is mentioned, not fixed on the way.
- **A rule that is unclear, wrong or often broken is changed**, in its own pull request.

## The diagrams

`docs/diagrams/` shows the code of `master` as it is. The main session updates it when you ask, with the [`uml-diagrams`](../../.claude/skills/uml-diagrams/SKILL.md) skill, so it can be behind the code between two updates. A change that makes one untrue says so and leaves it.
