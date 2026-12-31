---
name: project-board
description: Read TALA Health's GitHub Project, move a card, and tag the product manager when one of the eight questions has no answer. For the scrum agent only; use it to know the state of the work or to follow a decision that waits.
---

# The board

https://github.com/orgs/A-team-software/projects/2. Only Scrum moves cards and tags the product manager.

| Column | Meaning |
|---|---|
| Backlog | Not chosen yet |
| Ready | Chosen by the product manager |
| Needs answer | Waits for an answer of the product manager |
| In progress | An agent is working on it |
| In review | Its pull request is open |
| Done | Finished: the board also closes the ticket |

The board has rules of its own: new tickets are added to it, and tickets and pull requests that are linked, merged or closed can move by themselves. Read a card's
column before moving it. Never move one to Done: merging does it.

## Read it

```bash
gh api graphql --paginate -f query='query($endCursor: String) { organization(login: "A-team-software") { projectV2(number: 2) {
  items(first: 100, after: $endCursor) { pageInfo { hasNextPage endCursor } nodes {
    content { ... on Issue { number title state parent { number } } ... on PullRequest { number title state } ... on DraftIssue { title } }
    fieldValueByName(name: "Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } } } } } } }' \
  --jq '.data.organization.projectV2.items.nodes[] | [.fieldValueByName.name, .content.number, .content.title, "part of", .content.parent.number // "-"] | @tsv'
```

If it answers `INSUFFICIENT_SCOPES`, the user must run `gh auth refresh -s project`.

## Move a card

```bash
.claude/skills/project-board/move.sh <ticket> "Needs answer"
```

It prints the column before and after.

## Tag the product manager

Only when a question cannot be answered from the code, the documentation or the tickets. One comment holds all the questions of a ticket:

```markdown
@ANORAK-MATTFLY, #<ticket> needs your answer.

**Question 4, Requirements:** <one precise question>
- **Missing:** <what is not known, and what depends on it>
- **Checked:** <where the answer was looked for>
- **Possible answers:** A. <answer and what it changes> B. <answer and what it changes>
- **Recommended:** A, because <reason>
```

Repeat the block, from its title, for each other question.

1. On the ticket, the question says `Not completed: <the precise question>`.
2. Look first for a tag that already asks it: never ask twice.
3. Post the comment, then move the card of the requirement to "Needs answer". Its challenges have their own cards: those that do not depend on the answer can be
   chosen and go on.
4. When a person of the team has answered (last command of the `agent-report` skill), write the answer and its date on the ticket, in place of `Not completed`, and move
   the card back to the column it came from. An unclear answer is a new question, not a guess.

Agents write with the user's own GitHub account. So a comment in the form above, or any that an agent wrote, is never an answer. GitHub may not send a
notification for it either: also give the questions at the end of your message in Claude Code.
