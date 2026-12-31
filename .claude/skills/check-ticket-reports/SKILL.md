---
name: check-ticket-reports
description: Check GitHub Project tickets' and pull requests' comment sections for @scrum-agent / @agile-agent tags, slash commands, and structured agent reports (clarifications, blockers, review remarks) so SCRUM & Agile agents can be triggered and respond to the human PM.
argument-hint: "[--issue-number <N>] [--dry-run]"
---

# Check For Reports On Ticket's Comment Section

Use this skill to ensure no tag, clarification request, blocker, or agent report left on a GitHub Project ticket's comment section goes unanswered.

## What It Detects

Scanning comments on open issues and pull requests (or a single ticket `#N`), ignoring other bots and the comments marked with `<!-- tala-scrum-agent -->`:

1. **Direct SCRUM / Agile tags or commands:**
   - `@scrum-agent`, `/scrum`, `/report` → triggers `scrum-master` to report to `@<PM_GITHUB_HANDLE>`.
   - `@agile-agent`, `/agile`, `/decompose` → triggers `agile-analyst` to break the business requirement into technical challenges.
   - `/escalate` → triggers `scrum-master` to tag `@<PM_GITHUB_HANDLE>` and email when configured.
2. **Structured agent reports (`### Agent Report — \`<agent>\``):**
   - `status: needs_clarification` or `status: blocked` → escalates to the PM via `scrum-master` (`needs-pm-guidance` + `agent:escalation` + email when configured).
   - `status: changes_requested` → flags to `scrum-master` so workflow instructions or task scoping can be adjusted.
   - `status: done` / `pass` → acknowledges report and flags readiness for PM review.
3. **Already-handled guard:** If a newer comment containing `<!-- tala-scrum-agent -->` appears **after** the triggering comment, that comment is skipped so agents never reply twice or loop.
4. **Authorization guard (public repo):** Only triggers from `OWNER`, `MEMBER`, `COLLABORATOR`, or `PM_GITHUB_HANDLE` are acted on, plus agent reports posted by this repository's own workflows.

Outside `--dry-run`, each one found is handled on its ticket: comment, labels and, if configured, email.

## How to Run

### Dry-run locally (safe, read-only)

```bash
python3 scripts/agents/scrum_workflow.py --mode check-reports --dry-run
python3 scripts/agents/scrum_workflow.py --mode check-reports --issue-number <N> --dry-run
```

### Live via GitHub Actions

Run `.github/workflows/scrum-agents.yml` via `workflow_dispatch` with `action=check-reports` (optional `issue_number`), or let the scheduled weekday run execute automatically (`07:00 UTC` / `08:00 Kinshasa`).

### Manual triage with `gh` (when no token is passed to Python)

```bash
gh issue list --state open --limit 30 --json number,title,labels,updatedAt
gh issue view <N> --json title,labels,comments
```

Check for the latest comment from an authorized author that mentions `@scrum-agent`, `@agile-agent`, `/escalate`, or `### Agent Report —` without a newer `<!-- tala-scrum-agent -->` reply, then follow [`.claude/skills/scrum/SKILL.md`](../scrum/SKILL.md) and [`.claude/skills/project-report/SKILL.md`](../project-report/SKILL.md).

## Note on GitHub Project v2

GitHub Projects v2 draft cards do not have comment sections. Always convert draft cards that need agent tracking into linked Issues so comments can be scanned reliably.
