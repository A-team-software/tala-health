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

## Show what a review found

The label `changes-needed`, on the ticket of the subtask, says that its last review refused it, or that it makes a GitHub job fail. It goes at the next pass (a 404 means that it was not there):

```bash
gh api "repos/{owner}/{repo}/issues/<subtask>/labels" -f "labels[]=changes-needed" --jq '.[].name'
gh api -X DELETE "repos/{owner}/{repo}/issues/<subtask>/labels/changes-needed" --jq '.[].name'
```

**An instruction to clarify** has its own ticket. Look first for one on the same instruction, open or closed:

```bash
gh api --paginate "repos/{owner}/{repo}/issues?state=all&per_page=100" --jq '.[] | select(.title | startswith("Instruction to clarify:")) | [.number, .state, .title] | @tsv'
```

- **An open one** receives the new remark as a comment.
- **One that the product manager refused** is opened again only if a patient, their data or a hospital is concerned, or if they ask. Otherwise do nothing.
- **One closed after a yes**: the instruction was changed and is still not enough. Create a new one that links to it.
- **None**: create it.

Its title is
`Instruction to clarify: <subject>`, with the label `documentation` and this text. Then move its card to "Needs answer":

```markdown
**Instruction:** <file, and the rule or the sentence; or "missing", and where it would go>
**Now:** "<the present text>"
**Proposed:** "<the wording that leaves only one reading>", or an automatic check: <which one>
**Remarks:** <link to each review, with what went wrong in a few words>
**Decision:** waits for the product manager
```

Do not tag the product manager for it. Give the list at the end of your message in Claude Code. Never a weakness in security, a patient or a hospital in it.

**Has a remark come back?** Search the earlier reviews, by the number of the rule or a word of the remark, and count the different subtasks:

```bash
gh api --paginate "repos/{owner}/{repo}/issues/comments?per_page=100" --jq '.[] | select(.author_association | IN("OWNER", "MEMBER", "COLLABORATOR"))
  | select(.body | startswith("### Report from reviewer")) | select(.body | contains("<DB-4>")) | .html_url'
```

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
