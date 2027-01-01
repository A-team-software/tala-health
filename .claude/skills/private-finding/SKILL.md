---
name: private-finding
description: Record and follow a weakness of TALA Health that must not be public - security, secrecy of patients' data, consent - without losing it. Use when such a weakness is found in a version that hospitals have, when its correction is planned, reviewed or released, and to know which ones are still open.
---

# A finding that must stay private

The repository is public: tickets, comments, commits and the messages of pull requests can be read by anyone, and stay readable after being deleted. What is only said in a conversation is forgotten.
So it is written in a **draft security advisory** of the repository, which only its administrators see.

**Is it one?** Yes if knowing it helps someone to read, change or delete data, to enter without the right to, or to get round a patient's or a hospital's agreement, in a published version. In doubt, yes.
A fault that is only in code not yet published, or that only loses time, is an ordinary ticket.

## Who does what

- **Any agent** that finds one writes nothing on GitHub, and describes it in its final message. `scrum` or the session that called it passes it on.
- **`scrum`, or an ordinary session,** records it, after the product manager's yes for that finding. No other agent does.
- **Never in it**: the name of a hospital or a patient, real data, a key, a ready-made attack.

## Record it

1. Look first at those that exist:
   ```bash
   gh api --paginate "repos/{owner}/{repo}/security-advisories?per_page=100" --jq '.[] | [.ghsa_id, .state, .severity, .summary] | @tsv'
   ```
2. Show the text to the product manager, and wait for their yes. Then, with a JSON file in a temporary folder (`summary`, `description`, `severity`: `low`, `medium`, `high` or `critical`, and
   `"vulnerabilities": [{"package": {"ecosystem": "other", "name": "tala-health"}, "vulnerable_version_range": "<= 1.2.0"}]`):
   ```bash
   gh api "repos/{owner}/{repo}/security-advisories" --input <file.json> --jq '[.ghsa_id, .state] | @tsv'
   ```
   The state must be `draft`. The description says: the scenario, its degree of proof (`reproduce-fault` skill), the versions, the file and line, the correction proposed, and the number of the public ticket.
3. **The public ticket**, if the work needs one, says only what the code will do, such as "Save only the fields that changed". No consequence, no word such as "security" or "consent", no link to the advisory, and no remark that something is left out.

If GitHub refuses, nothing is recorded: say so, and keep it at the top of the message to the product manager until it is.

## Follow it

- **Planning and coding**: `scrum` gives the real reason in its message to each agent. The plan, the commit, the names of the tests and the review stay as neutral as the ticket.
- **When preparing a version or a sprint**, `scrum` lists the drafts, and gives the product manager those still open, in Claude Code only.
- **Corrected**: once the version with the correction is published, write its number in the advisory (`gh api -X PATCH "repos/{owner}/{repo}/security-advisories/<ghsa_id>" --input <file.json>`).
- **Closed**: once the hospitals have that version, and the product manager agrees: `state` becomes `closed`.
- **Never `published`**: that makes it public. Only the product manager does it, on GitHub.
