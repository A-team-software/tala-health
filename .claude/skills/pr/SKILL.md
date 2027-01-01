---
name: pr
description: Commit the current work on its branch, push it and open (or update) a GitHub pull request, then follow its tests. Use at the end of every change to TALA Health, or when the user asks for a pull request.
---

# Open a pull request

A change of `coder` arrives here at step 4: it is already committed, checked and reviewed.

1. **Right branch**: `git branch --show-current` must not be `master`. If it is, create the branch first (`CLAUDE.md`).
   If this branch's pull request is already merged, start a new branch.
2. **Commit** only the files of this task, by name: `git add <files>`, never `git add -A`. Read `git diff --cached` first:
   no patient image, secret or unrelated change. The message says what changes for the user of the code, as in "Add a
   release skill", not "fix". Then the `check` skill passes on that commit.
3. **Review** that exact commit, before any push (DEP-3): the `reviewer` agent, or the `review-instructions` skill for agents, skills, rules, `CLAUDE.md` and the workflow page.
   A correction is a new commit, which is reviewed again.
4. **Push only the commit that passed.** Run this as one command. If nothing is pushed, stop:
   ```bash
   passed=<full number that the review gives>; branch=$(git branch --show-current)
   [ -n "$passed" ] && [ "$(git rev-parse HEAD)" = "$passed" ] && [ -z "$(git status --porcelain)" ] &&
     git push origin "${passed}:refs/heads/${branch}"
   ```
   Keep the braces: without them, zsh changes the name. Never force-push without asking.
5. **Open it**, or if `gh pr view <branch>` shows one that is open, update its description when it is no longer true:
   ```bash
   gh pr create --base master --head <branch> --title "<what it does>" --body-file <file>
   ```
   The description follows DEP-2, 5, 7 and 8 (`.claude/rules/deployment.md`), and is for someone who has not seen the conversation. A few lines are enough. It gives the result of the review, and ends with `Closes #<ticket>` if there is one, or
   `Part of #<ticket>` when other parts of the plan follow. Add `--draft` if the change touches the model or its packaging, and `make test-model` or `make server-bundle` did not run: a person's result ends the draft. Add a screenshot only if it shows no patient data.
   Then `gh pr view <branch> --json headRefOid --jq .headRefOid` must be the commit that passed.
6. **Follow the tests** in the background: `gh pr checks --watch`. If one fails, read it with `gh run view <run id> --log-failed`. One that GitHub did not start is "not run", neither passed nor failed; the reason:
   ```bash
   gh api "repos/{owner}/{repo}/check-runs/<job>/annotations" --jq '.[].message'
   ```
   A correction goes back to step 2. `coder` corrects nothing by itself here: it reports the failure.
7. **Report** the link, the state of the tests, and anything the user must decide. Do not merge.
