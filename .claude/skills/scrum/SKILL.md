---
name: scrum
description: Run TALA Health's SCRUM & Agile workflow — decompose a business requirement into technical challenges, report GitHub Project board status to the PM, check ticket comments for tags/reports, or escalate an unanswered first-principles question via GitHub tag and email.
argument-hint: "[decompose <issue|text> | report | check-reports | escalate <issue>]"
---

# SCRUM & Agile Workflow

Full guide: [docs/agentic-workflow.md](../../../docs/agentic-workflow.md).

## Chain of Command

```text
Human Product Manager (@ANORAK-MATTFLY / PM_GITHUB_HANDLE)
        ▲                                    │
        │ reports, @PM tags, SMTP emails     │ guidance & decisions
        │                                    ▼
SCRUM Master & Agile Analyst (.claude/agents/scrum-master.md, agile-analyst.md)
        ▲                                    │
        │ reports, blockers, clarifications  │ scoped technical challenges
        │                                    ▼
Other agents (added in follow-up PRs)
```

Every other agent answers to `scrum-master` / `agile-analyst`. Only `scrum-master` and `agile-analyst` answer to the PM (except immediate P0 patient-safety, secret-leak, patient-data, or licence-breach escalations).

## Modes

1. **Decompose a business requirement (`decompose`)** — act as `agile-analyst` (`.claude/agents/agile-analyst.md`).
   - Run the 6-step Business-to-Technical Gate.
   - If a first-principles question cannot be answered from verified facts, stop before marking **Ready** and escalate to the PM.
2. **Board report (`report`)** — act as `scrum-master` (`.claude/agents/scrum-master.md`) using `.claude/skills/project-report/SKILL.md`.
   - Read the tickets with `gh issue list` and `gh pr list`, and write the report yourself. The script (`python3 scripts/agents/scrum_workflow.py --mode report --dry-run`) needs `GITHUB_REPOSITORY` and `GITHUB_TOKEN`; it is made for GitHub Actions.
3. **Check ticket comments for tags/reports (`check-reports`)** — follow `.claude/skills/check-ticket-reports/SKILL.md`.
   - Without a token, use its "Manual triage with `gh`" section.
4. **Escalate to the PM (`escalate`)** — use the required **PM Guidance Needed** format in `.claude/agents/scrum-master.md`.
   - Tag `@<PM_GITHUB_HANDLE>` on GitHub, add `needs-pm-guidance`, and send email via `.github/workflows/scrum-agents.yml` (`action=escalate-pm`) when urgency is `high`/`blocker` or a first-principles question blocks progress.

## Rules

- Never guess when a first-principles question is hard to answer — ask the PM explicitly.
- Confirm before posting comments or sending emails outside an explicit request or automated workflow run.
- Never commit secrets, emails, patient images, or model weights.
