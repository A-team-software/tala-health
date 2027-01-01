---
name: reproduce-fault
description: Prove a suspected fault of TALA Health with a temporary test on a copy of the code, and say what is proven and what was only read. Use when a fault is found while reading, drawing, reviewing or planning, when someone reports a bug, and before opening a ticket about one.
---

# Reproduce a fault

A fault that was only read in the code may not exist: something else can prevent it. Proving it takes minutes, and a wrong ticket takes days.

1. **Write the scenario** in one sentence: who does what, what happens, what should have happened. Then look for what would prevent it: who calls this code, and which check comes before.
2. **Work on a copy**, never in the folder of someone else:
   ```bash
   git fetch -q origin && git worktree add --detach <main folder>/.claude/worktrees/fault-<short-name> origin/master
   ```
   The main folder is the first one of `git worktree list`. Start each command with `cd <full path of the copy> &&`. For the server, first `scripts/fetch_third_party.sh Mammo-FM`, then `uv sync --frozen` in its `backend/`.
   Any agent may write in this copy, even one that changes no file elsewhere: nothing of it is committed.
3. **Write one test** beside those that already cover this code, with their fakes. It asserts what *should* happen, so it fails because of the fault. Never use real data, an account database, a hospital's address or key.
   Two programs that speak to each other are tested with the real code of both sides: a fake of the other side hides their disagreement.
   ```bash
   cd <full path of the copy>/backend && uv run --frozen pytest -q <file>::<test>
   ```
4. **Read why it fails.** Only the expected reason counts, not a missing name or a wrong setup. Then change the one condition that causes the fault: the test must pass. If it passes at once, the fault is not there, or not where you thought.
5. **Since when?** `git log -S "<the line>" --oneline -- <file>`, then `git tag --contains <commit>`: a version that hospitals have makes it more urgent.
6. **Remove the copy**: `git worktree remove --force <folder>`, only the one you made. Keep the text of the test for the report.

## Say it with its degree of proof

| Word | Means |
|---|---|
| **Reproduced** | The test failed for the expected reason |
| **Reproduced, failure caused on purpose** | A part was made to fail to see what follows: the result is proven, not that it happens |
| **Read in the code** | Not tried: say why |
| **Reported** | Someone saw it: who, when, which version |

Give the scenario, the degree, who is concerned (a patient or their data first), the versions, the file and line of the cause, and the test. Do not correct it on the way: the main session proposes the ticket, and the test becomes the first one of the correction.

**Before writing anything on GitHub**: if it is a weakness in security, or concerns the secrecy of a patient's data or their consent, in a version that hospitals have, use the `private-finding` skill instead.
