---
name: update-docs
description: Keep TALA Health's documentation true after a change - find the pages that became untrue, correct them, put a new page in the right folder, and check every link. Use before the commit of any change to behaviour, commands, files or settings, when a page moves or is renamed, or when the user says that the documentation is wrong, missing or messy.
---

# Update the documentation

`docs/README.md` lists the pages and says where a new one goes. `docs/diagrams/` is changed only when the user asks (`uml-diagrams` skill): otherwise name the page that became untrue in your report.

1. **List what changed for a reader**: a command, a file or a folder, a setting, an endpoint, a limit, something a user sees or must do. Nothing in the list: say so, and stop at step 5.
2. **Find the pages that speak of it**, by each name, old and new, and by the words a reader would use:
   ```bash
   git grep -n -i -e "<old name>" -e "<word>" -- '*.md' .claude ':!docs/diagrams'
   ```
   Look also at the comments of the code, the texts of the app (French, in `client/lib`), and these, which are often forgotten:

   | Changed | Page |
   |---|---|
   | An endpoint, a package, a program | `docs/development/architecture.md` |
   | A tool, a weight, an environment variable | `docs/development/setup.md` |
   | What is kept, sent or deleted | `docs/hospitals/hospital-server.md`, and the app's settings |
   | The database | `docs/hospitals/going-back.md` |
   | A library, a model, a dataset | `docs/legal/licences.md` |
   | An agent, a skill, a rule | `docs/development/agent-workflow.md`, `CLAUDE.md` |

3. **Read each sentence against the code**, not against memory. Correct what is false, and delete what no longer helps. A promise to a hospital about its data is checked twice: where it is made, and where the code keeps it.
4. **Write for the reader of that folder**, as briefly as the page around it. Complete an existing page before adding one.
5. **Check the links**, also when nothing else changed:
   ```bash
   python3 .claude/skills/update-docs/check-links.py
   ```
   It proves that a link leads somewhere, not that the page is true.

An error that was there before your change is mentioned, not corrected, unless the user asked for the documentation itself. The history in `docs/development/releasing.md` and a published release note are not rewritten: they say what was true then.
