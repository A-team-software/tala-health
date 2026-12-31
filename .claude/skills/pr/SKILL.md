---
name: pr
description: Commit the current work on its branch, push it and open (or update) a GitHub pull request, then follow its tests. Use at the end of every change to TALA Health, or when the user asks for a pull request.
---

# Open a pull request

The `coder` agent follows the last part instead of steps 2 and 4 to 6.

1. **Right branch**: `git branch --show-current` must not be `master`. If it is, create the branch first (`CLAUDE.md`).
   If this branch's pull request is already merged, start a new branch.
2. **Checks**: the `check` skill has passed on the final version of the files.
3. **Commit** only the files of this task, by name: `git add <files>`, never `git add -A`. Read `git diff --cached` first:
   no patient image, secret or unrelated change. The message says what changes for the user of the code, as in "Add a
   release skill", not "fix".
4. **Push**: `git push -u origin HEAD`. Never force-push without asking.
5. **Open it**, or if `gh pr view` shows one for this branch, update its description when it is no longer true:
   ```bash
   gh pr create --base master --title "<what it does>" --body-file <file>
   ```
   The description is for someone who has not seen the conversation: what changes and why, how it was checked, and what
   was not checked or needs attention. A few lines are enough. Add a screenshot only if it shows no patient data.
6. **Follow the tests** in the background: `gh pr checks --watch`. If one fails, read it with
   `gh run view <run id> --log-failed`, fix it on the branch and push again.
7. **Report** the link, the state of the tests, and anything the user must decide. Do not merge.

## For the coder agent

The commit exists, was checked, and `reviewer` passed it. Nothing else may be pushed. From the folder of the subtask:

1. **Compare**, and stop if it prints something else than `same`:
   ```bash
   passed=<full number in the report of reviewer>
   [ "$(git rev-parse HEAD)" = "$passed" ] && [ -z "$(git status --porcelain)" ] && echo same
   ```
2. **Push only that commit**: `git push origin "${passed}:refs/heads/<branch>"`. Keep the braces: without them, zsh changes the name.
3. **Open it**: `gh pr create --base master --head <branch> --title "<what it does>" --body-file <file>`. The description follows DEP-2, 5, 7 and 8 (`.claude/rules/deployment.md`), links to the review, and ends with
   `Closes #<subtask>`. If `gh pr view <branch>` shows one that is open, update its description with `gh pr edit` instead. Add `--draft` if the change touches the model or its packaging, and `make test-model` or `make server-bundle` did not run.
4. **Read back**: `gh pr view <branch> --json headRefOid --jq .headRefOid` is the commit that passed.
5. **Follow the jobs** as in step 6 above, but correct and push nothing. One that GitHub did not start is "not run", neither passed nor failed. The reason:
   ```bash
   gh api "repos/{owner}/{repo}/check-runs/<job>/annotations" --jq '.[].message'
   ```
   When a job really fails, report it to `scrum`. A correction is a new commit, which starts again from step 1 once `reviewer` passed it.

Once the pull request is open, only `scrum` makes it a draft, or ends the draft.
