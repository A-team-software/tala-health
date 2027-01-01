---
paths:
  - ".github/**"
  - "Makefile"
  - "scripts/**"
  - ".githooks/**"
---

# CI/CD rules

GitHub Actions tests each pull request, and builds the installers when asked or for a version. The workflows' comments say why they are as they are: read them before a change.

## What runs, and when

- **CI-1. Every pull request runs the tests**, and `ci.yml` has no `paths` filter: a required check that never starts blocks the merge for ever. An expensive workflow for one part of the
  repository can have a filter; its list names every file that can break it, itself included, and it is not made a required check.
- **CI-2. A workflow calls the commands that a person runs**: `make test`, not a copy of its content. What runs on GitHub can then be run here.
- **CI-3. No test, check or step is removed, skipped or made optional to become green.** No `continue-on-error`, no `|| true` on a check. A test that fails sometimes is repaired, or has a ticket.
- **CI-4. A merge builds no installer.** Windows and macOS machines start for a version tag, by hand, or for the hospital server's package: they are slow, and cost money when the repository is
  private.
- **CI-5. Each job has `timeout-minutes`, and each workflow `concurrency`** that cancels the run it replaces. A workflow that another one calls has a prefix in its group (`ci.yml` explains it).

## Safe

- **CI-6. `permissions: contents: read` at the top.** Only the job that needs more receives it, and only that: today, `release` in `installers.yml`.
- **CI-7. No secret in a file, a log or an artifact.** Secrets come from GitHub, for the step that needs them. The key that signs updates is never on GitHub (`docs/hospitals/updates.md`).
- **CI-8. No `pull_request_target`**, and nothing written by someone else (title, branch, comment) directly inside a `run:`: pass it through `env:`. Anyone can write it.
- **CI-9. Actions have a version, and come from a publisher already used here.** Another one is a decision. An action that is not GitHub's is pinned to its full commit in a job that can write to the repository or
  receives a secret of ours.
- **CI-10. What is downloaded is pinned and checked**: a commit, or a fingerprint in the script or beside it (`scripts/*.sha256`). Never "latest". Dependencies are installed from the lock files (`--frozen`, `--frozen-lockfile`).

## Reliable

- **CI-11. A cache only saves time.** Its key contains the hash of what it depends on, and the workflow passes without it. Never an account, a patient's image or a secret in a cache.
- **CI-12. The versions of tools are written, and the same everywhere**: Flutter, uv and Node.js, in every workflow that uses them.
- **CI-13. An installer is tried, not only built**: it installs, starts, analyses an image, stops, and a hospital can go back to the published version. A new file in the package has its check.
- **CI-14. Scripts stop at the first error** (`set -euo pipefail` in bash, `$ErrorActionPreference = "Stop"` in PowerShell, and the exit code of each program checked). Those in `scripts/` run with
  macOS's bash 3.2.
- **CI-15. An artifact has a `retention-days`**, and `if-no-files-found: error`.

*Before a change is accepted:* the changed workflow ran on the branch, and the pull request links to that run. A step that only runs for a tag is said to be untried. If GitHub starts no job, the pull request
says "not run": nothing is then proved.
