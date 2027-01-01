# Documentation

Each folder is for one reader. Start with the row that is yours.

| You want to | Folder | Pages |
|---|---|---|
| See how the code is made, in drawings | [`diagrams/`](diagrams/) | Sorted by kind: `package/` (which part uses which), `class/` (what each part is made of), `sequence/` (what happens, step by step), `state/` (the stages of one thing) |
| Work on TALA Health | [`development/`](development/) | [Setup](development/setup.md): environment, weights, data<br>[Architecture](development/architecture.md): design, request flow, API<br>[Releasing](development/releasing.md): publish a version, and the history<br>[The agents' workflow](development/agent-workflow.md): from a request to a reviewed pull request |
| Install or look after it at a hospital | [`hospitals/`](hospitals/) | [Hospital server](hospitals/hospital-server.md): shared accounts and history<br>[Updates](hospitals/updates.md): how a new version arrives, signed<br>[Going back](hospitals/going-back.md): when a new version does not work |
| Know what may be used or given | [`legal/`](legal/) | [Licences](legal/licences.md)<br>[Letter to BatmanLab](legal/batmanlab-licence-request.md), about Mammo-CLIP |

Each program also has its own page, beside its code: [the app](../client/README.md), [TALA Central](../central/README.md), [the research](../research/README.md).

## Where a page goes

1. **First, look for a page that already covers the subject**, and complete it. Two pages on one subject end up contradicting each other.
2. **Choose the folder by who reads the page**, not by who writes it. When there are two readers, take the one who needs it most, and link from the other place.
3. **Only this page is directly in `docs/`.** One level of folders, except in `diagrams/`, which is sorted by kind of diagram. A new folder needs a new kind of reader and at least two pages.
4. **Name it by its subject**, in lower case with hyphens: `going-back.md`. No date, number or "new" in the name.
5. **Add it to the table above**, in the same change. A diagram goes in the list of `diagrams/README.md` instead.
6. **When a page moves**, correct everything that names it in the same change, also in the code, the tests, `.claude/` and the workflows: `git grep "<name>.md"`.
7. **Delete a page that is no longer true or useful**: git keeps it.

What concerns one program only stays beside its code. Drafts, reports and temporary files never go in `docs/`.
