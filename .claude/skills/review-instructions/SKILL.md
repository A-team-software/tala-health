---
name: review-instructions
description: Have a change to TALA Health's agents, skills, rules, CLAUDE.md or workflow page read by someone who did not write it, who walks through real cases. Use before the pull request of any change to these files, as no test can check an instruction.
---

# Review instructions

An instruction has no test. A reader who did not write it, and who follows it case by case, finds what its author cannot see: a dead end, two files that disagree, a sentence with two meanings.

1. **Commit** the change on its branch, without pushing. The reader judges that commit.
2. **List the cases**: three to eight situations that the instruction must handle, among them the first time, the ordinary one, nothing to do, a missing answer, a refusal then a correction, and being called directly instead of by the main session.
3. **Call one agent** (`general-purpose`) with this, and not your own opinion of the change:
   - the commit, and the request of the product manager word for word;
   - the files to read whole: those changed, and those that speak of the same thing (`git grep` the name of the agent or the skill);
   - the cases, to follow as the agent would, and each script to try on temporary files;
   - "Change nothing, on GitHub either. Only defects that would make an agent do the wrong thing or stop: file and line, the case, what goes wrong, the shortest wording that corrects it. No matters of taste. Say in one line that a case works."
4. **Judge each remark** in the files before correcting it. Refuse one that is wrong, and say why in the pull request.
5. **Correct in a new commit, then ask the same agent** to read the corrections, and what they may have broken. Two readings are usually enough. What was corrected after the last one is written in the pull request as "not read again".
   The commit to push is then the last one, once each remark is corrected, or refused with its reason.

For a small change, such as one sentence, one case and one reading are enough. A moved path needs `check-links.py` of the `update-docs` skill, not a reader.

The reading does not prove that an agent works: only a trial on a real ticket does. Say in the pull request whether there was one. For the code of `coder`, the `reviewer` agent judges, not this skill.
