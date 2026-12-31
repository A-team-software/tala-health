---
name: project-report
description: Make a structured report on a TALA Health GitHub Project board item (linked issue or pull request) — used by SCRUM & Agile agents to report to the human PM, and by other agents to report status, blockers, code review remarks, or clarification requests to SCRUM & Agile.
argument-hint: "<issue-or-pr-number> [pm-report | pm-escalation | clarification | status]"
---

# Make a Report on GitHub Project

GitHub Projects v2 does not support comment threads directly on draft cards. Every report goes on the **linked Issue or Pull Request** (and syncs Project v2 status fields automatically when `PROJECTS_TOKEN`, `PROJECT_OWNER`, and `PROJECT_NUMBER` are configured).

## Who Reports to Whom

| Author | Recipient | Required Tag & Label |
|---|---|---|
| `scrum-master` / `agile-analyst` | Human PM (`@<PM_GITHUB_HANDLE>`) | `@<PM_GITHUB_HANDLE>`, plus `needs-pm-guidance` when guidance is required |
| Any other agent (coding, review, UML, design patterns, deployment, etc.) | `scrum-master` / `agile-analyst` | `@scrum-agent` (or `@agile-agent` for requirement scope), plus `agent:escalation` when blocked or asking a first-principles question |

Never include patient images, filenames that may name a patient, model weights, PINs, private emails, or secrets in any report.

## Standard Formats

### 1. SCRUM Master Board Report (to PM)

```markdown
<!-- tala-scrum-agent -->
## SCRUM Master Report — @<PM_GITHUB_HANDLE>

- **Trigger:** <why this report ran>
- **Open issues:** <n> | **Open PRs:** <n>
- **Project board status:** <status counts or sync note>

### Needs PM Guidance (`needs-pm-guidance` / `question`)
- #<n> <title>

### Blocked / Escalated (`status:blocked` / `agent:escalation`)
- #<n> <title>

### Business Requirements Pending Decomposition (`type:business-req`)
- #<n> <title>

### Stale Open Issues
- #<n> <title>

### Recommended Next Actions (for PM guidance)
- <proposal>
```

### 2. PM Guidance / Escalation (to PM, triggers email when high/blocker)

Use the **PM Guidance Needed** format from [`.claude/agents/scrum-master.md`](../../agents/scrum-master.md), explicitly stating:
- Source agent, urgency (`low` | `normal` | `high` | `blocker`), whether email was sent
- Single decision-ready question
- First-principles reason it matters
- Verified facts (with file/issue links)
- Options & trade-offs
- What is blocked until answered

### 3. Agent Report Back (other agents → SCRUM & Agile)

```markdown
### Agent Report — `<agent-name>`

- **Task / Issue:** <ref>
- **Status:** `done` | `in_progress` | `blocked` | `needs_clarification` | `changes_requested` | `pass`
- **Summary:** <1–3 concise lines>
- **Verified Facts / Checks:** <commands, results, or file links>
- **First-Principles Questions (if `needs_clarification`):** <exact question, why it matters, options, what is blocked>
- **Next:** `<agent that should continue>` (only when `done` or `pass`)
- **Report To:** @scrum-agent
```

### 4. Handoff (`scrum-master` → another agent)

Only for a slice that the PM said is **Ready**. The agent has not seen the conversation: everything it needs is here or linked.

```markdown
<!-- tala-scrum-agent -->
### Handoff — `<agent-name>`

- **Slice:** <title and issue>
- **Goal:** <the outcome, one sentence>
- **Acceptance criteria:** <Given / When / Then, or a link to them>
- **Start from:** <files, docs, pull request, report of the previous agent>
- **Limits:** <out of scope, hard gates that apply>
- **Decisions of the PM:** <links to the answers>
```

## Posting

- **Interactive check / preview first:**
  ```bash
  python3 scripts/agents/scrum_workflow.py --mode report --issue-number <N> --dry-run
  ```
- **Automated via GitHub Actions:** trigger `.github/workflows/scrum-agents.yml` (`workflow_dispatch` with `action=board-report` or `action=escalate-pm`) or apply the corresponding label (`agent:scrum`, `needs-pm-guidance`, `agent:escalation`, `status:blocked`).
- **Direct comment (when explicitly asked by the user):**
  ```bash
  gh issue comment <N> --body-file <report.md>
  ```
  Report the resulting comment URL back to the user.
