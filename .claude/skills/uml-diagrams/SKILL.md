---
name: uml-diagrams
description: Draw, update or explain TALA Health's UML diagrams in docs/diagrams/, in Mermaid, and check that GitHub will show them. Use when the user asks how a part works, asks to update the diagrams, or changed a diagram to show what they want, and to sketch a plan or review a diagram.
---

# UML diagrams

What to draw and what it means: `.claude/rules/UML_DESIGN_RULES.md`, to read whole before drawing. This page says how it is done here.

## What is asked

- **How does this work?** If a diagram answers and is still true, give its link and a few plain sentences. Otherwise read the code and answer. A question changes no file.
- **Update the diagrams.** On a branch of its own, or the one of an open pull request that changes `docs/diagrams/`. For each page, compare its "Drawn from" commit with today, on its "Sources":
  ```bash
  git diff --stat <commit> origin/master -- <sources>
  git diff --name-status --diff-filter=ADR <commit> origin/master -- backend/src client/lib packaging    # a part that is new, moved or gone
  ```
  A file that changed does not make the diagram wrong: read the change. Correct only the pages that became wrong, and give them the new commit. If none did, say so and stop. Then the `pr` skill: `reviewer` checks the pages against the code.
- **The user changed a diagram, or says what they would like.** Leave their files as they are. Say in plain words, one line each, what differs from the code and what would have to change, and check that you read it right. It is then a request like another (`deliver` skill).
- **Sketch a plan.** Only what it changes, as it is and as it would be, in the ticket and not in `docs/diagrams/`.

**Always**: each box, arrow and name comes from a file that you opened on `origin/master`, not from a document or a guess. One word for one thing, the one of the code, explained in the glossary. The sentences around a diagram are enough for someone who does not read code.
The map covers every package of `backend/src/tala` and `client/lib`; `central/` is left out, by decision of the product manager. Any other diagram answers a question that the others do not.

## The files

```
docs/diagrams/
├── README.md       the list by kind, how to read each kind, the glossary
├── package/        overview.md: the packages, and which one uses which
├── class/          what each part is made of
│   ├── server/     one file for each package of backend/src/tala: class/server/breast.md
│   └── app/        core.md, and one file for each feature of client/lib: class/app/history.md
├── sequence/       what happens, step by step: server/ and app/ with the same names as in class/;
│                   a scenario that crosses several parts is directly in it: sequence/analysis.md
└── state/          the life of one thing that goes through stages
```

**The folder is the kind of diagram, and a file holds one kind only.** Another kind (`deployment/`, `activity/`) gets its folder with its first diagram. Only `README.md` is directly in `docs/diagrams/`. A file has the name of its package,
feature or subject, with hyphens. Where a page goes in the rest of `docs/`: `docs/README.md`.

`docs/diagrams/README.md` has the list of the diagrams, each with the question it answers, then the glossary:

```markdown
| Word | In plain words | In the code |
|---|---|---|
```

Each other file is one subject, seen through one kind of diagram:

```markdown
# <The question it answers>

**Drawn from:** commit `<short number>`, <date>
**Sources:** `<file or folder>`, `<file or folder>`

The answer, in a few plain sentences.

## <The part, or the scenario>
<the diagram, then what it means>

**What happens:** <link to the sequence or state page> | **The classes:** <link to the class page>

## Not shown
What was left out and could surprise the reader.
```

- "Sources" holds every file that could make the diagram wrong: it is how a later change is noticed.
- **The map of the codebase** comes first in the list: `package/overview.md`, then one file for each package in `class/`. A module made of functions is a box marked `<<module>>`. Every class is drawn, or named under "Not
  shown". Structure and behaviour stay paired: each class page links to its sequence or state page, or says why there is none.
- About ten boxes at most. Beyond that, split by layer or by subject.
- No patient, hospital, secret or security weakness: the repository can be public.

## UML in Mermaid

GitHub draws Mermaid, which does not know all of UML. Where it differs, the meaning of the rules counts, not the drawing.

| Diagram | Mermaid | Note |
|---|---|---|
| Class | `classDiagram` | Interface: `<<interface>>`, with `<\|..` for what implements it. No ball and socket |
| Sequence | `sequenceDiagram` | `->>` waits for the answer, `-)` does not, `-->>` is a return. `alt`, `opt`, `loop`, `par` exist; write the others in a `Note` |
| State machine | `stateDiagram-v2` | `A --> B : event [condition] / action` |
| Package, component, deployment | `flowchart`, with a `subgraph` for what contains | The kind in the label: `"«device» Computer"`. Dependency: `-.->`. Protocol on the line |
| Activity | `flowchart` | Decision `{ }`; a `subgraph` for each one who acts. Draw joins and merges |
| Use case | Text | No diagram |

In a sketch of a change, write `(new)` or `(removed)` in the label: a colour alone is not enough.

## Check

```bash
.claude/skills/uml-diagrams/check.sh <file.md> ...
```

It reads every Mermaid block and names those that GitHub could not draw. The first time, it downloads Mermaid into a temporary folder. It needs Node.js 20 or later; without it or the network, the check is "not run".
It proves the syntax, not the truth: for that, open the sources.
