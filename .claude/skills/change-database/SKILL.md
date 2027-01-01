---
name: change-database
description: Carry out, step by step, the validations that TALA Health's database rules ask for when a model or a migration changes, on SQLite and PostgreSQL, with data already in use and a way back. Use to plan, make or review a change in any models.py or migrations folder, or to the hospital server's backup.
---

# Change the database

The rules are in `.claude/rules/database.md` (DB-1 to DB-27): read them first. This page says how to do its list "Before a change is accepted". Hospitals have no copy of this data elsewhere.

**Not yet for the `coder` agent.** Until #96 is finished, which proves these steps on the hospitals' PostgreSQL 18, `coder` and `reviewer` still answer `blocked` for a model or a migration. An ordinary session can do it, when the product manager asked for
that change, and says which steps did not run.

## Before writing it

1. **Can it be avoided?** A value that can be computed, or a field that exists already, needs no change.
2. **Choose the safe form**: add, never rename or remove (DB-3). A new column accepts null or has `db_default` (DB-4). To replace a column: add the new one, write both, and remove the old one in a later version.
3. **Say what happens to**: the rows that exist, the last published version after going back, an older backup that is restored, a computer and a server that do not have the same version, the hospital server's backup (DB-12).
   An answer that is missing is a question for the product manager, before the code.

## Make it

```bash
cd backend && uv run --frozen python manage.py makemigrations <app> -n <what_it_does>
```

Read the file. For a migration that changes data, write first the test that starts from difficult rows (DB-5). It imports nothing from `tala` (DB-20).

## Validate it

`last=$(git describe --tags --abbrev=0 --match 'v*' origin/master)` is the last published version. Work with temporary files only: `export TALA_DATABASE=<temporary folder>/trial.sqlite3`, and check its value before each `migrate`.

| Step | How | Good when |
|---|---|---|
| 1. Complete | `uv run --frozen python manage.py makemigrations --check --dry-run`<br>`git diff --name-only --diff-filter=a "$last" -- ':/backend/src/tala/*/migrations/*'` | "No changes detected", then nothing |
| 2. SQL | `uv run --frozen python manage.py sqlmigrate <app> <number>` | No `DROP` or `RENAME` of what `$last` uses. On SQLite, a table can be made again: read what is copied |
| 3. SQLite, with rows | In a copy of `$last` (`git worktree add --detach <folder> "$last"`, then there `scripts/fetch_third_party.sh Mammo-FM`, and `uv sync --frozen` in `backend/`), `migrate`, then add accounts, exams and log lines by its own code. Keep a copy of the file. With the new code, `migrate` | The same rows are read, compared one by one |
| 4. PostgreSQL, with rows | The same, in a test beside those of `backend/tests/api/test_hospital_server.py`, which start their own server | The same rows. Write the version: `SHOW server_version`. Another one than 18 is "not run on 18" |
| 5. Going back | With the code of `$last`, on the converted file: read, then add a row in **each** table changed | Both work. If not, going back needs the copy: the product manager must know |
| 6. Power cut | On a copy of the file of step 3, start `migrate`, stop it with `kill -9` at three different moments, then run it again | It finishes, and the rows are those of step 3 |
| 7. Long history | The same with 20,000 exams: the time, and the size of the file before, during and after | A few seconds. More goes in the pull request |
| 8. Backup | The tests that DB-12 and DB-26 name | They pass |
| 9. Everything | The `check` skill | It passes |

A table that `$last` does not have starts empty: steps 3 and 5 then concern the others, which must not change.

## Say it

In the pull request, one line for each step: passed, failed, or not run and why. Then, for the product manager, in plain words: what can be lost, whether a hospital can go back directly or needs the copy, and how long the update takes.
Correct `docs/hospitals/going-back.md` if the answer changes, with the `update-docs` skill.

Remove the copies that you made, by name. Never open a hospital's database, key or backup for a trial (DB-15).
