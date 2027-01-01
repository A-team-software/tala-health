---
name: uml-diagrams
description: The form of TALA Health's UML diagrams in docs/diagrams/, how to write UML in Mermaid, and how to check that GitHub will show them. Use to draw, correct or review a diagram.
---

# UML diagrams

What to draw and what it means: `.claude/rules/UML_DESIGN_RULES.md`. This page says how it is written here.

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
