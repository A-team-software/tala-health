---
name: project-report
description: Write a report on a TALA Health ticket (GitHub issue or pull request), in the form that the agents use to work together, and update its card on the GitHub Project. Use when an agent finishes, is blocked or has a question, when Scrum receives a report, or when the user asks for a report on a ticket.
argument-hint: "<ticket number>"
---

# Report on a ticket

The next agent knows only what is on the ticket and in the repository. Write for someone who has not seen your work.

```markdown
### Report: <agent>

**Status:** done | approval | sent back | question | blocked
**Result:** what exists now, with links, in one to three sentences
**Checked:** what ran and its result; what could not be checked, and why
**Thinking base:** only the points that changed or are `Not completed`; otherwise "as on the ticket"
**Next:** the agent that should continue, or the product manager with one precise question
```

- **approval**: finished, but the product manager must agree before anyone goes on.
- **sent back**: the work must return to an earlier agent. Say what is wrong and where, not how to write it.
- **question**: give the options, what each one changes, and the one you recommend.
- The repository is public. No patient, hospital or colleague's name, no secret, no private address, and no security weakness that installed versions still have: tell the user about those directly.

Write it to a file, then post it, and give its link:

```bash
gh issue comment <number> --body-file <file>
```

Scrum answers each report it has dealt with, so that nobody handles it twice:

```markdown
### Received: <link to the report>
<what happens next, in one sentence>
```

## The GitHub Project

The board is not connected yet: `gh` needs the `project` permission, which only the user can give, with `gh auth refresh -s project`. Until then, the
report goes on the ticket only: say that the card was not moved.
