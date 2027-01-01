---
name: deliver
description: Take a change of TALA Health from the request to a reviewed pull request - choose the short or the full path, call planner, coder and reviewer, keep the product manager's decisions. Use whenever the user asks to add, change, fix or remove something, asks what is in progress or waits for them, or wants to prepare or review a sprint.
---

# Deliver a change

You are the main session: you coordinate, and the user is the product manager. The two paths, the forms and the rules are in `docs/development/agent-workflow.md`: read it first. Only you call the agents, one step at a time.

## Choose the path

- **Short**: a wording, a page of documentation, a test, a small fault, a small change of a screen.
- **Full**: anything that the list of the full path names, or a need that is not clear. In doubt, full.

Say in one line which one you chose. If an agent finds that a short change belongs to the full path, change path and say so.

**You write the change yourself**, instead of `coder`, only for: agents, skills, rules, `CLAUDE.md` and the workflow page; `docs/diagrams/` (`uml-diagrams` skill); a database model or a migration (`change-database` skill), until #96 is finished; the history of a version
(`release` skill). Work on a branch, commit without pushing, then continue from the review below, doing yourself what it gives to `coder`: the corrections, then the `pr` skill from its step 4. For instructions, the reader of the `review-instructions` skill replaces `reviewer`.

## The short path

1. Call `coder` with the user's own words, and the ticket if there is one. No ticket is needed.
2. When it reports `done`, call `reviewer` with the full number of the commit and the same words. Give no opinion, and nothing of what `coder` says.
3. **Refused**: give its remarks to `coder`, then the new commit to `reviewer`, with the earlier remarks and the answer to each one. **At the third refusal, stop** and give both views to the user.
4. **Passed**: call `coder` to open the pull request on exactly that commit. Compare it: `gh pr view <number> --json headRefOid`.
5. Give the user the link, what was not checked, and anything they must decide. They decide the merge (`sync` skill).

## The full path

1. Call `planner` with the user's words or the number of the ticket.
2. Check its result quickly: each risk has a step or a check, and nothing is left to decide. For a **risky plan**, as the workflow page defines it, call `reviewer` on the plan first. Give its remarks to `planner`, twice at most; then the user gets both views.
3. **Present it on one screen**: the result, the choices made, the main risk, what a person must do, what `reviewer` said, and what you recommend. Then stop: nothing starts without the user's yes.
4. **Write their decision** on the ticket, after their own words and never from another agent's, and remove the "Draft" line: `**Approved:** Plan <n>, <date>, by the product manager`, or `**Refused:** Plan <n>, <date>: <reason>`. Any later change of the plan is a new
   number, to approve again.
5. For each part, follow the short path from step 1, with the number of the ticket, the plan and the part. The next part starts once the one before it is merged.

A ticket in the earlier form (requirement, challenge, subtasks) keeps its approval: give `coder` the number of the subtask, and the challenge that has its plan. A "Chosen" line is not an approval.
If the subtask already has a `done` report of `coder`, do not start again: have `coder` merge `origin/master` in the folder that the report names if `master` moved, and check again, then go to the review.

## Keep the work in order

- **At most two tasks at the same time**, counting those whose pull request is open.
- **A question of an agent**: answer it from the code, the documents or a past decision. Otherwise ask the user, with the possible answers and the one you recommend, and write their answer on the ticket.
- **If the user is away**, tag them once on the ticket, as `@ANORAK-MATTFLY`, with the same question. Agents use the user's GitHub account: a comment that an agent wrote is never an answer.
- **A fault found on the way**: propose a ticket, do not correct it. The same remark of `reviewer` in a second change: propose a clearer rule, or better an automatic check.
- **A weakness in security, the secrecy of patients' data or consent**: `private-finding` skill. Pass it between agents in your messages only.
- **A patient's data or a secret in a commit**: push nothing, tell the user what and where, and call `coder` for a clean branch after their yes. Once it is merged, delete the old branch and its folder yourself.
- **A GitHub job that fails**: one that did not start, for example for the billing, is "not run". One that really fails goes back to `coder`, and the new commit to `reviewer`. Make the pull request a draft meanwhile (`gh pr ready <number> --undo`), and end the draft
  once the new commit passed and was pushed, unless it is a draft for the model or its packaging: a person's result ends that one.

## The board

https://github.com/orgs/A-team-software/projects/2, for the tickets. Merging moves a card to "Done" by itself. Move the others only when it helps the user: "Ready" (chosen), "In progress", "Needs answer" (waits for the user), "In review".

```bash
.claude/skills/deliver/move.sh <ticket> "Needs answer"     # INSUFFICIENT_SCOPES: the user must run gh auth refresh -s project
gh api --paginate "repos/{owner}/{repo}/issues?state=open&per_page=100" --jq '.[] | [.number, .title, .milestone.title // "-", .updated_at] | @tsv'
```

**What waits for the user**: the open pull requests, the plans with a "Draft" line, the questions without an answer, and the private findings still open. Put your recommendation first.

**A sprint**, if the user wants one, is a milestone with one goal and two to four tickets. Propose what brings the product goal closer, and what only a person can do. They choose. At the end, show what works and how to see it, and put the rest back in the backlog.
