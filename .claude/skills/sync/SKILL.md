---
name: sync
description: Merge a TALA Health pull request when the user asks for it, then update master and remove merged branches. Use when the user says to merge, that a pull request was merged, or to clean up branches.
---

# After a pull request

**Merge** only if the user asked for it, and only that pull request. Its tests must have passed (`gh pr checks <number>`):

```bash
gh pr merge <number> --squash
```

Merging does not build the installers (`docs/development/releasing.md`). If it changes the libraries or `packaging/`, say that a Windows
build should be started by hand before the next version. If it has conflicts, merge `origin/master` into its branch, resolve them, and run the `check` skill.
The merge makes a new commit: `reviewer` judges it before the push. For a change of `coder`, call it to do this in its folder.

**Update `master`**: `git fetch --prune origin`, then, in the folder where `master` is checked out,
`git merge --ff-only origin/master`. If it refuses because of uncommitted changes, leave them and tell the user.

**Remove the branch**, only when `gh pr view <number> --json state,headRefName,headRefOid` says `MERGED` and `headRefOid` is
the local branch's last commit (`git rev-parse <branch>`). Otherwise it has work that was not merged: ask.

```bash
git worktree list                        # if the branch has its own folder:
git worktree remove <folder>             # refuses when it has uncommitted changes: do not force it
git branch -D <branch>                   # -d does not recognise a squash merge
git push origin --delete <branch>
```

Leave the other branches alone, and list those that look finished.

**The diagrams**: if the merge changed code, say which pages of `docs/diagrams/` became untrue, if any, and propose to update them (`uml-diagrams` skill). Do not start it without a yes.
