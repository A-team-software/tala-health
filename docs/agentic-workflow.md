# Agentic Workflow — Phase 1: SCRUM & Agile

TALA Health is rolling out its agentic workflow in phases. This first phase establishes the **SCRUM & Agile** management layer that turns **business requirements** into **technical challenges**, routes reports from other agents, and keeps the human product manager (`PM_GITHUB_HANDLE`, default `@ANORAK-MATTFLY`) in control of every judgment call.

## Chain of Command

```mermaid
flowchart TD
    PM["Human Product Manager (@ANORAK-MATTFLY)"]
    SM["scrum-master (board flow, blockers, reports, escalations)"]
    AA["agile-analyst (business -> technical challenges, slices)"]
    OTHER["Other agents (Coding, Code Review, UML, Design Patterns, Deployment — next PRs)"]

    PM -->|"Guidance, priorities, decisions"| SM
    PM -->|"Requirements, scope calls"| AA
    SM -->|"Tags @PM + SMTP email when needed"| PM
    AA -->|"First-principles questions via SM"| PM

    SM <--> AA
    AA -->|"Scoped technical challenges"| SM
    SM -->|"Ready slices & rules"| OTHER
    OTHER -->|"Structured reports, blockers, clarifications"| SM
```

**Hierarchy rule:** Every other agent answers to `scrum-master` and `agile-analyst`. Only `scrum-master` and `agile-analyst` answer to the PM — except for an immediate P0 patient-safety issue, leaked secret, patient-data exposure, or commercial distribution of a non-commercial model (`docs/licences.md`).

## Included in Phase 1

### Agents (`.claude/agents/`)
- [`scrum-master`](../.claude/agents/scrum-master.md) — manages board flow, responds when tagged on the Project board, checks ticket comment sections for tags/reports, routes reports from other agents, tags & emails the PM.
- [`agile-analyst`](../.claude/agents/agile-analyst.md) — breaks the gate between business requirements and technical challenges (6-step Business-to-Technical Gate, vertical slices, Given/When/Then criteria, hard-gate checks).

### Skills (`.claude/skills/`)
- [`scrum`](../.claude/skills/scrum/SKILL.md) — invoke SCRUM & Agile modes locally (`decompose`, `report`, `check-reports`, `escalate`).
- [`project-report`](../.claude/skills/project-report/SKILL.md) — make a structured report on a GitHub Project item (linked Issue/PR).
- [`check-ticket-reports`](../.claude/skills/check-ticket-reports/SKILL.md) — check ticket/PR comment sections for unhandled tags and agent reports to trigger SCRUM & Agile.

### Issue Templates (`.github/ISSUE_TEMPLATE/`)
- `business-requirement.yml` — structured intake form that triggers `agile-analyst` (`type:business-req`).
- `agent-escalation.yml` — structured PM clarification / escalation form (`needs-pm-guidance`, `agent:escalation`).

### Planned Next (follow-up PRs)
- **Agents:** Coding Workflow, Code Review, UML, Design Patterns, Deployment.
- **Rules:** Database, Caching Server (Redis), Backend API, UI/UX, CI/CD, Deployment.
- **Skills:** Commit, extended Pull Request gate, Database Migration, Update Docs.

## First-Principles Rule & Clarification Gate

Every agent must think from first principles:
1. Identify the real clinician, hospital, or team problem.
2. Separate verified facts (repo files, model cards, `docs/licences.md`, issues) from assumptions.
3. Enforce TALA Health's hard constraints (non-commercial Mammo-CLIP licence, offline-first hospitals, pure Python `breast/domain/`, plain French clinician UI, no patient images/weights/secrets in git).
4. Choose the simplest valid step.
5. **If a first-principles question cannot be answered from verified facts, stop and ask.** Never guess.

Escalation path:
- Other agents post `### Agent Report — \`<agent>\`` with `Status: needs_clarification` (or `blocked` / `changes_requested`).
- `scrum-master` picks it up (via webhook or `check-ticket-reports`), labels `needs-pm-guidance` and `agent:escalation` (plus `status:blocked` when blocked), tags `@<PM_GITHUB_HANDLE>`, and emails the PM when escalation rules apply.

## GitHub Actions Automation

Workflow: [`.github/workflows/scrum-agents.yml`](../.github/workflows/scrum-agents.yml) running [`scripts/agents/scrum_workflow.py`](../scripts/agents/scrum_workflow.py) (pure Python 3.12 standard library).

| Trigger | Action |
|---|---|
| Comment `@scrum-agent`, `/scrum`, or `/report` (or label `agent:scrum`) | `scrum-master` posts a board & repo status report tagging `@<PM_GITHUB_HANDLE>` for guidance |
| Comment `@agile-agent`, `/agile`, or `/decompose`, label `agent:agile` / `type:business-req`, or new Business requirement issue | `agile-analyst` breaks the business requirement into technical challenges, TALA hard gates, vertical slices, and open PM questions |
| Comment `/check-reports` or dispatch `action=check-reports` | Finds the unhandled tags and agent reports on one ticket, or on all open ones, and handles each |
| Comment `/escalate`, label `agent:escalation` / `needs-pm-guidance` / `status:blocked`, or report with `needs_clarification` / `blocked` | `scrum-master` tags `@<PM_GITHUB_HANDLE>`, labels the item, and sends an SMTP email if configured |
| Report with `changes_requested`, `done`, or `pass` | `scrum-master` acknowledges and tags the PM to review remarks or approve next steps |
| Weekday schedule (`07:00 UTC` / `08:00 Kinshasa`) | Handles the tags and reports still waiting, then writes a digest on the run's page; emails it when something needs attention and SMTP is configured |
| Manual `workflow_dispatch` | Run `board-report`, `decompose`, `escalate-pm`, `check-reports`, or `project-sync` |

### Note on GitHub Project v2 Boards

- **Where to tag agents:** GitHub Projects v2 does not support comments directly on draft cards. Link each board card to an Issue or Pull Request so tags and reports live in its comment section.
- **Moving a card starts nothing.** GitHub Actions has no trigger for Project boards. The status of the cards is read when an agent is tagged, by hand, and every weekday morning, once `PROJECTS_TOKEN`, `PROJECT_OWNER`, and `PROJECT_NUMBER` are configured.

## How the Other Agents Cooperate

The ticket (issue or pull request) is the only shared memory: an agent knows what is written there and in the repository, never what another agent "said" elsewhere.

| Step | Who | What is written on the ticket |
|---|---|---|
| 1. Requirement | PM | A *Business requirement* issue |
| 2. Breakdown | `agile-analyst` | Slices with acceptance criteria, and questions for the PM |
| 3. Decision | PM | Answers; says which slice is **Ready** |
| 4. Handoff | `scrum-master` | ``### Handoff — `<agent>` `` (format in [`project-report`](../.claude/skills/project-report/SKILL.md)) |
| 5. Work | The agent named | ``### Agent Report — `<agent>` ``, with its status and, when done, the next agent |
| 6. Next | `scrum-master` | A new handoff, or a question to the PM |

Handoffs are written in Claude Code (`/scrum`), where `scrum-master` can read the repository. The GitHub workflow only sorts, acknowledges, escalates and reports, and has `agile-analyst` break down requirements from the text of the ticket alone. `scrum-master` proposes the next agent; it does not start it. Merging, releasing and signing stay with the PM.

**To add an agent** (coding, code review, UML, design patterns, deployment):

1. Create `.claude/agents/<name>.md`, telling it to start from its handoff and to report with the `project-report` skill (a test checks that it names the skill).
2. Add it to the diagram and the lists on this page.
3. If it runs in GitHub Actions, its workflow must announce its report, because GitHub starts nothing for a comment made by a workflow. It needs `actions: write`:
   ```bash
   gh workflow run scrum-agents.yml -f action=check-reports -f issue_number=<N>
   ```
   Without it, the report waits for the next weekday morning run. Only reports are accepted from workflows, not commands such as `/escalate`.

## Setup (Repository Variables & Secrets)

The workflow works safely **with zero extra secrets** (deterministic triage, hard-gate detection, GitHub `@PM` tagging, and unit tests). Add these under **GitHub → Settings → Secrets and variables → Actions** to enable full automation:

| Name | Type | Required | Purpose |
|---|---|---|---|
| `PM_GITHUB_HANDLE` | Variable | No (default `ANORAK-MATTFLY`) | GitHub username tagged for guidance |
| `STALE_DAYS` | Variable | No (default `7`) | Days without update before flagging an open issue as stale |
| `PROJECT_OWNER` | Variable | For Project v2 sync | GitHub user or org owning the Project board |
| `PROJECT_NUMBER` | Variable | For Project v2 sync | Project board number (from the board URL) |
| `PROJECTS_TOKEN` | Secret | For Project v2 sync | Classic token with the `read:project` scope (the default `GITHUB_TOKEN` cannot read Projects v2) |
| `ANTHROPIC_API_KEY` | Secret | For full LLM reasoning | Uses `.claude/agents/*.md` as system prompts; deterministic fallback if unset |
| `ANTHROPIC_MODEL` | Variable | No (default `claude-opus-5-6`) | Another Anthropic model ID |
| `PM_EMAIL` | Secret | For email escalation | Product manager email address (never commit this) |
| `SMTP_HOST` | Secret | For email escalation | SMTP host |
| `SMTP_PORT` | Variable | No (default `587`) | `465` for implicit TLS (`SMTP_SSL`), `587` for STARTTLS |
| `SMTP_USER` | Secret | For email escalation | SMTP username |
| `SMTP_PASSWORD` | Secret | For email escalation | SMTP password or app password |
| `SMTP_FROM` | Variable | No | Optional `From:` address (defaults to `SMTP_USER`) |

## Security & Cost Controls

- **Public repo guard:** Only comments/new issues from `OWNER`, `MEMBER`, `COLLABORATOR`, or `PM_GITHUB_HANDLE` (and collaborator-applied labels) trigger agents.
- **Bot-loop prevention:** Automated comments contain `<!-- tala-scrum-agent -->`, and bot-authored events are ignored. The only exception: agent reports from this repository's own workflows, read by `check-reports`.
- **No shell injection:** Event payloads are read from `$GITHUB_EVENT_PATH` inside Python, never interpolated into shell commands.
- **No unapproved actions:** Agents never merge PRs, push tags, sign releases, or commit to `master` without explicit PM approval.

## Local Testing

The two dry runs read GitHub: set `GITHUB_REPOSITORY` and `GITHUB_TOKEN` first.

```bash
python3 -m unittest discover -s scripts/agents/tests -v
python3 scripts/agents/scrum_workflow.py --mode report --dry-run
python3 scripts/agents/scrum_workflow.py --mode check-reports --dry-run
```
