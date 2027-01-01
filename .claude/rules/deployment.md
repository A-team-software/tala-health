---
paths:
  - "packaging/**"
  - "client/installer/**"
  - "client/pubspec.yaml"
  - "client/assets/release_notes/**"
  - "docs/development/releasing.md"
  - "docs/hospitals/updates.md"
  - "docs/hospitals/going-back.md"
  - "backend/config/**"
---

# Deployment rules

What a valid pull request and a valid version are. How to do them: the `check`, `pr`, `sync` and `release` skills. Read the first part before **every** pull request, whatever it changes.

## A valid pull request

- **DEP-1. One subject, from an up-to-date `master`**, on its own branch. Nothing beyond the request: other problems are mentioned, not fixed.
- **DEP-2. It says where it comes from**: its ticket, or the user's request when there is none. For a planned task, also the approved number of the plan, and it does what the plan says.
- **DEP-3. The rules of each part it touches were followed** (table in `docs/development/agent-workflow.md`), and someone who did not write the change reviewed that exact commit before it was pushed: the `reviewer` agent, or the reader of the `review-instructions` skill for instructions. A new commit is reviewed again; for instructions, that skill says when it is not.
- **DEP-4. The `check` skill passed on the final files.** New behaviour has its tests, and documents that became untrue are corrected.
- **DEP-5. What did not run is written, with the reason.** "Not run" is never counted as passed, even when GitHub is what did not start.
- **DEP-6. It contains no patient image, model weight, account database, key, secret, or name of a hospital or a patient.** A security weakness of installed versions is not described: it is told to the
  product manager in Claude Code.
- **DEP-7. The description is for someone who was not there**: what changes and why, how it was checked, what can go wrong, and what a hospital would notice.
- **DEP-8. It says if a hospital can go back**: whether the published version still reads and writes the data.
- **DEP-9. The product manager decides the merge.** An agent does it only when asked, for that pull request. No push to `master`, and no force-push without a yes.

## A valid version

- **DEP-10. Built by GitHub, from a commit of `master`, by a tag `vX.Y.Z`** that was never used. A published tag is never moved, and deleted only if the product manager asks: a fault is corrected in the next number.
- **DEP-11. A Windows build succeeded since the last change** to the libraries, `packaging/` or `client/windows/`, before the tag.
- **DEP-12. Its notes in French are already on `master`**: `client/assets/release_notes/X.Y.Z.md`. They hide no limit, and claim nothing that was not measured.
- **DEP-13. The update keeps the accounts, the history, the settings and the model**, and going back was tried from the published version. The workflows name the right one (`docs/hospitals/going-back.md`).
- **DEP-14. Computers and hospital servers that are not updated at the same moment still work together**, or say which one to update.
- **DEP-15. It was tried on a real Windows computer** before it is signed. If it was not, this is said plainly before the signature is asked for.
- **DEP-16. Licences allow it.** Nothing with Mammo-CLIP is given to a hospital or anyone outside the project before its authors' written agreement (`docs/legal/licences.md`). `packaging/NOTICE.txt` names every
  component.
- **DEP-17. A new model is a separate version**, with its evaluation and the agreement of a person responsible for the clinical side. The threshold comes from `make evaluate`, never from an edit.
- **DEP-18. Three separate yeses from the product manager**: publish, sign, announce to hospitals. One does not count for the next.
- **DEP-19. The signing key is never read, copied, moved or committed**, and `backend/config/update_key.txt` does not change: hospitals would refuse the updates.
- **DEP-20. The history in `docs/development/releasing.md` is completed after the version is verified**: what changed, its limits, what was really tried, and whether going back is possible.
