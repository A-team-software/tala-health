# The agents' workflow

[Claude Code agents](https://code.claude.com/docs/en/sub-agents) that take a business requirement to a delivered version. The product manager decides at each gate.

## The product goal

**The first pilot hospital uses TALA Health safely.**

Set by the product manager on 31 December 2026; only they change it. The work is ordered by what brings this goal closer.

## The layers

```mermaid
flowchart TD
    BR[Business requirement] --> SCRUM
    subgraph SA [Scrum & Agile layer]
        SCRUM[Scrum: manages the project] -->|requirement, remarks, answers| AGILE[Agile: the eight questions]
        AGILE -->|challenges, questions| SCRUM
    end
    SCRUM -->|a question has no answer| ASK[Product manager tagged on the board]
    ASK -->|answer| SCRUM
    SA --> TC[Technical challenges, in the backlog]
    TC --> PM{Product manager chooses the task}
    PM --> TP[Task planner: full plan and subtasks]
    TP -->|the plan changes how parts work together| SK[UML sketches it, Design patterns judges it]
    TP -->|other plans| OK{Product manager approves the plan}
    SK -->|must change| TP
    SK -->|sound| OK
    OK --> NEXT[Coding, Code review, Deployment]
    NEXT -->|after a merge| UP[UML updates the diagrams, Design patterns reviews them]
    NEXT -->|reports, blockers and questions| SCRUM
    UP -->|weak design, wishes, questions| SCRUM
```

| Layer | What it does | Agent |
|---|---|---|
| Scrum & Agile | Manages the project, the board and the questions to the product manager | [`scrum`](../../.claude/agents/scrum.md) |
| | Turns requirements into technical challenges | [`agile`](../../.claude/agents/agile.md) |
| Task planner | Plans the chosen task and cuts it into subtasks | [`planner`](../../.claude/agents/planner.md) |
| Coding | Changes the code, tests it and builds it, for one approved subtask | [`coder`](../../.claude/agents/coder.md) |
| Code review | Judges each commit of `coder` before its pull request, with the eight questions | [`reviewer`](../../.claude/agents/reviewer.md) |
| UML | Maps the codebase in class diagrams, keeps every diagram true to the code, and keeps the words shared with the product manager | [`uml`](../../.claude/agents/uml.md) |
| Design patterns | Judges how the parts work together, from the diagrams and the code | [`design-patterns`](../../.claude/agents/design-patterns.md) |
| Deployment | Prepares the version | Not yet: #76 |

## Use it

In Claude Code, in a session started after the agents were last changed:

- "Ask the scrum agent to start on this requirement: ..."
- "Ask the scrum agent what is waiting for me."
- "Ask the scrum agent to prepare the next sprint", or "... to review this sprint".

Start with `scrum`: it calls `agile` and the others. Two can also be asked directly:

- "Ask the uml agent how an analysis goes from the app to the result."
- "I changed this diagram: ask the uml agent what it means for the code."
- "Ask the design-patterns agent whether the queue is the right answer."

## How Scrum and Agile work together

| Step | Agile | Scrum |
|---|---|---|
| 1. Start | | Calls `agile` with the requirement |
| 2. Study | Answers the eight questions and writes the challenges | |
| 3. Check | Corrects, or explains with a source | Checks the facts, the solution and each challenge; accepts, or sends back with remarks |
| 4. Questions | Says what is missing and proposes answers | Answers from past decisions, or tags the product manager |
| 5. Backlog | Creates the tickets of the accepted challenges | Presents the choice to the product manager |
| 6. Later | Answers what the other agents ask about the requirement | Follows their work |

Agile knows why the work is done; Scrum knows where it is. Neither corrects the other's work: they send it back. If they still disagree after two returns, the
product manager gets both views.

## Sprints

A sprint lasts one or two weeks and has one goal, which is a step towards the product goal. On GitHub it is a milestone: "Sprint 1", with its goal, its last day and
its tickets.

1. **Prepare**: Scrum proposes a goal and a few tickets. The product manager chooses them, and the length.
2. **Work**: at most **two tasks at the same time**, counting the cards in "In progress" and "In review". A ticket and its subtasks count as one. Something new waits for the
   next sprint, unless a patient, their data or a hospital's work is at risk.
3. **Review**: Scrum shows what works now and how to see it, then what was not finished and why. What is not finished goes back to the backlog, to be chosen again.

## How much study

Every requirement goes through the eight questions, in one of two ways. In doubt, the full one.

| | Full | Brief |
|---|---|---|
| **For** | Anything that touches a patient, their data, the model or its results, an update or data at a hospital, a licence, or something given outside the team | The rest: a wording, a page of documentation, a small defect without these effects |
| **Agile** | Each question answered with its sources | One line for each question; one challenge can be enough |
| **Scrum** | Opens the sources, and sends back what does not hold | Checks that it is really a brief one, and that the result can be checked |

## How the layers work together

- Every agent thinks from [the eight questions](../../.claude/skills/eight-questions/SKILL.md). What is not known stays `Not completed`.
- The ticket is their shared memory. Each layer ends with [a report](../../.claude/skills/agent-report/SKILL.md) to Scrum.
- Only Scrum tags the product manager, on [the board](../../.claude/skills/project-board/SKILL.md). The other layers bring it their questions.

## The skills

| When | Skill | Who |
|---|---|---|
| A fault is suspected | [`reproduce-fault`](../../.claude/skills/reproduce-fault/SKILL.md) | Who finds it, before any ticket |
| It must not be public | [`private-finding`](../../.claude/skills/private-finding/SKILL.md) | Scrum records and follows it; the others only tell it |
| A model or a migration changes | [`change-database`](../../.claude/skills/change-database/SKILL.md) | Planner; an ordinary session. Coder and Code review after #96 |
| A change is finished | [`check`](../../.claude/skills/check/SKILL.md), [`update-docs`](../../.claude/skills/update-docs/SKILL.md) | Coder, ordinary sessions |
| An agent, a skill or a rule changes | [`review-instructions`](../../.claude/skills/review-instructions/SKILL.md) | Ordinary sessions |

## The rules

What a change must respect, whoever writes it. The one who codes reads them before starting, and the one who reviews checks each of them.

| When the change touches | Read |
|---|---|
| Models, migrations, the history of exams, backups, TALA Central's collections | [`database.md`](../../.claude/rules/database.md) (DB) |
| The queue, Redis, the programs that the desktop app starts | [`cache.md`](../../.claude/rules/cache.md) (RD) |
| Python code, TALA Central's API, libraries | [`backend-api.md`](../../.claude/rules/backend-api.md) (API) |
| A screen or a text, in the app or TALA Central | [`ui-ux.md`](../../.claude/rules/ui-ux.md) (UI) |
| Workflows, `Makefile`, `scripts/` | [`ci-cd.md`](../../.claude/rules/ci-cd.md) (CI) |
| A diagram | [`UML_DESIGN_RULES.md`](../../.claude/rules/UML_DESIGN_RULES.md), named by its section, as its rules have no number |
| Anything, before its pull request; installers and versions | [`deployment.md`](../../.claude/rules/deployment.md) (DEP) |

- **Each rule has a number**, such as DB-4, except those for diagrams. A remark names it, with the file and the line, and what goes wrong. A number is never given to another rule.
- **A rule is not optional.** Only the product manager accepts an exception, for one pull request, which says why.
- **They apply to what a change adds or modifies.** Older code that breaks one is mentioned under "Outside this task", and not fixed on the way.
- **A rule that is unclear, wrong or often broken is changed**, in its own pull request: Scrum proposes it to the product manager.
- **They must be read by the agents themselves in a separate folder**: Claude Code loads them alone only for the folder where it was started.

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

## Technical challenges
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

When the product manager chooses the challenge, and not before, Scrum adds `**Chosen:** <date>, by the product manager` under "Requirement". The task planner then completes the last two parts.

## The plan

| Step | Who |
|---|---|
| 1. Writes the plan and proposes the subtasks, on the ticket of the challenge | Planner |
| 2. Checks it, has it drawn and judged if it changes how parts work together, and sends it back or removes its "Draft" line | Scrum, with UML and Design patterns |
| 3. Approves it, asks for a change, or refuses it | Product manager |
| 4. Writes the decision on the ticket | Scrum |
| 5. Creates the tickets of the subtasks, or writes the next plan | Planner |

Under "Plan":

```markdown
**Refused:** Plan 1, <date>: <reason>
**Approved:** Plan 2, <date>, by the product manager

**Plan 2**, <date>, made from commit `<commit>`

**Changes from Plan 1:** what is different, and what happens to the tickets that exist

**Result:** what will exist at the end

### Choices made
- **<choice>**, because <reason>

### Steps
1. **<what changes>**, in <where>. *Check:* <a check that could fail>

### Risks
| Risk | Covered by |
|---|---|

### Needed from a person
### Not in this plan
```

- **An approval is for one number.** Any change after Scrum removed the "Draft" line gives a new number, to approve again. The lines of earlier plans stay, as a history; each new one goes
  below, and the last one counts.
- **A refused plan** gives a new one. If the reason concerns the need or the solution, Agile first corrects the requirement and the challenge. If the task is given up, Scrum removes
  "Chosen" and refuses the present plan, so that its approval cannot be used later.
- **A plan that changes when subtasks exist** says for each ticket: kept, rewritten, added or ended. No other subtask starts, and no ticket changes, before the approval.
  Work already started or finished is not rewritten: its correction is a new subtask.
- The agents use the product manager's GitHub account, so these lines do not prove who decided. Only Scrum writes them, after the product manager's own words.

"Subtasks" lists them in order, with their numbers once they exist. The ticket of a subtask, attached to the challenge, has a result as its title:

```markdown
**Part of:** #<challenge>
**Plan:** Plan <number> of #<challenge>, steps <numbers>
**After:** nothing | #<subtask> merged | #<subtask> finished | `<line>` on #<ticket>

What it does, in one or two sentences.

**Done when**
- [ ] A result that can be checked
```

"After" uses only these four forms, one for each condition, so that `coder` can check them. `merged` needs a pull request with `Closes #<subtask>` in its description; `finished` is for a subtask that may have none;
the last one waits for a line written on a ticket, such as a decision or a result.

## The work on a subtask

The one who judges did not write the code, and nothing reaches GitHub before it passed.

1. Scrum checks that the plan is approved and that what is under "After" is finished, then calls `coder` with the number of the subtask.
2. `coder` works in `.claude/worktrees/<subtask>`, runs the checks, commits without pushing, and leaves its report on the subtask. If the code contradicts the plan, it stops, and Scrum calls the planner.
3. Scrum calls `reviewer` with that commit. It opens exactly that commit in a new folder, runs the checks again, judges the change with the eight questions, and leaves its report.
4. **Refused**: Scrum counts the refusal and puts the label `changes-needed` on the subtask. `coder` corrects in a new commit, or answers with a source. Back to 3. A third refusal stops the work, and the product manager gets both views.
5. **Passed**: Scrum removes the label. `coder` opens the pull request, on exactly that commit, and follows GitHub's jobs. A later correction makes it a draft until the new commit has passed and is pushed.
6. The product manager decides the merge. The `sync` skill then removes the folder and the branch.

**What the board shows:** the label `changes-needed`, from a refusal, or a GitHub job that the change makes fail, until the next pass; and a card "Instruction to clarify: ..." in "Needs answer" for each instruction to the coding agents that
a remark shows as missing or unclear, with the wording proposed. The product manager decides each one.

This is for the work of `coder`. The pull request of an ordinary session is reviewed by someone who did not write it (DEP-3).

The report of `coder` is the one of the `agent-report` skill, with these lines after "Status":

```markdown
**Commit:** <full number>, on <branch>, in .claude/worktrees/<subtask>
**Plan:** Plan <number> of #<challenge>, steps <numbers>
**Checks:** one line each: command, passed | failed | not run, with the reason
**Done when:** each one: met and how it was seen, or not
**Rules read:** the files
**Small choices:** those that the plan did not settle
```

The report of `reviewer` has the heading `### Report from reviewer to Scrum`, and these lines after "Status". `coder` reads the first two:

```markdown
**Commit:** <full number>
**Verdict:** passed | refused
**Checks:** one line each, run by `reviewer`: command, passed | failed | not run, with the reason
**The eight questions:** one short line each, with its source (file:line or command); or `Not completed: <question>`; or, for a very small change, why it does not apply
1. Problem definition: ...
4. Requirements: each "Done when" and each rule concerned, met or not
7. Failure analysis: also what was not tried: offline, Windows, an old computer
8. Validation: the result of the new tests without the change
**Findings:** serious | minor, question <n>, file:line, what goes wrong, the rule or the reason
  - Instruction: missing | unclear | not followed, and which one
  - Wording proposed: "<text>", and where | the instruction was clear
```

"Verdict" is there only after a judgement. The other questions have their line too.

These are instructions, not a lock: the agents use the product manager's GitHub account, so GitHub cannot stop one that does not follow them. Comparing the commits shows it.

## The diagrams and the design

The diagrams are in `docs/diagrams/`, in the form of the [`uml-diagrams`](../../.claude/skills/uml-diagrams/SKILL.md) skill. The first of them map the codebase: an overview of the packages, and the class diagrams of each one; the others show how it
behaves. They show the code of `master` as it is, never what is wanted. Only `uml` changes them, in its own pull
request: another change that makes one untrue leaves it, and says so.

| When | UML | Design patterns | Then |
|---|---|---|---|
| **A plan changes how parts work together**, before its approval | Sketches it on the challenge: as it is, and as it would be | Judges the sketch: `sound` or `to change` | A "must change" goes back to the planner, while the plan is still a draft |
| **A change was merged** | Corrects only the diagrams that became wrong, and says so when none did | Reviews that pull request: are the diagrams true? | The product manager decides the merge. A weak design in the code is a ticket to propose |
| **The product manager wants something else**, in words or on a diagram | Says what differs from the code | Says what it gives and costs | Agile studies it as a requirement |

A plan changes how parts work together when it adds, removes or moves a class, an interface, a package, a program, a stored state or a message between them. Otherwise Scrum skips this step, and says so.

Both think from the eight questions. One that they cannot answer goes to Scrum, who asks Agile.

## Add a layer

1. Its agent in `.claude/agents/`, with `eight-questions` and `agent-report` under `skills`, and only the tools it needs.
2. What it receives, what it leaves on the ticket, and when it sends the work back.
3. Its line in the table above.
