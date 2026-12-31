---
paths:
  - "backend/src/tala/**/models.py"
  - "backend/src/tala/**/migrations/**"
  - "backend/src/tala/exams/**"
  - "backend/src/tala/updates/before_update.py"
  - "backend/src/tala/hospital_server/{database,backup}.py"
  - "central/src/lib/{db,intake,training}.ts"
---

# Database rules

The same models and migrations run on SQLite (each computer) and PostgreSQL 18 (the hospital server). They convert data that a hospital already uses, with nobody from the
team there. Accounts, exams and the access log exist nowhere else. TALA Central has its own database, MongoDB.

## Migrations

- **DB-1. Every change of a model has its migration, in the same pull request.**
  *Check:* `cd backend && uv run --frozen python manage.py makemigrations --check --dry-run` says "No changes detected".
- **DB-2. A migration that a published version contains is never edited, renamed or deleted.** Computers have already run it: add another one.
  *Check:* `git diff --name-only --diff-filter=a <last v* tag> -- 'backend/src/tala/*/migrations/*'` prints nothing.
- **DB-3. Add now, remove in a later version.** Never rename or remove a table or a column that the last published version uses: it could no longer read the data
  (`docs/going-back.md`).
- **DB-4. Code that does not know a new column can still write**: the last published version after going back, and the restore of an older backup. Its inserts leave the column out. In every table, even
  one that is not published yet, the column accepts null, or has a default in the
  database itself (`db_default`). Django's `default` is not enough, as the database does not keep it.
  *Check:* insert a row without the new column, on a migrated database.
- **DB-5. A migration that changes data loses none.** It has a test that starts from rows as the previous version wrote them, with the difficult ones: empty, doubled,
  very long, with accents. It gives the same result on both databases, and says what it cannot undo.
- **DB-6. Django's operations only.** SQL written by hand (`RunSQL`) needs a reason in the pull request, and a test on both databases.
- **DB-7. The copy before an update stays.** An installed program never converts a database without first trying `before_update.copy_database` on a computer, or the backup on the hospital server. When the copy
  on a computer fails, the app starts all the same: that is a decision, not a fault.

## Data

- **DB-8. What could name a patient is encrypted**, with `exams/protection.py`: name, number, birth date, file names. Never in a clear column, an index, the access log or
  a log file. A key is never replaced when the history is not empty.
- **DB-9. Images are never stored**, except the anonymised copies that wait for TALA Central.
- **DB-10. A result never changes.** `Exam.save` refuses it: do not go around it with `update()`, except for the fields that `exams/service.py` already changes.
- **DB-11. Deleting for good means everywhere**: the row, the copies made before updates (`before_update.forget`), the hospital server, its backups. A new place that keeps
  exams joins that list.
- **DB-12. A new column of the history is in the hospital server's backup**: `COLUMNS` in `hospital_server/backup.py`, and `SINCE` when older backups do not have it.
  *Check:* `test_backups_of_the_hospital_server_carry_every_column_of_the_history`.
- **DB-13. Changes that go together are in one `transaction.atomic()`**, and a value that is read then written is locked with `select_for_update()`: several computers write
  at once.
- **DB-14. Queries go through Django.** Where SQL is needed, values are parameters, and names of tables or columns come from the code, never from a request.
- **DB-15. Never test on real data.** Set `TALA_DATABASE` to a temporary file. Never open, copy or commit a hospital's database, key or backup.

## TALA Central

- **DB-16. No patient's name, number, birth date or exam time**, in any collection. A new field from hospitals is checked in `intake.ts`, and described in `db.ts`.
- **DB-17. MongoDB has no migrations**: code reads documents written before a field existed. A new field is optional, or a script fills it and is tried on a copy.

## Before a change is accepted

All of these, in this order. The pull request gives the result of each one, or says "not run" and why:

1. `makemigrations --check --dry-run` (DB-1), and no published migration changed (DB-2).
2. The SQL was read: `uv run --frozen python manage.py sqlmigrate <app> <number>`.
3. SQLite: a database with rows, as the last published version leaves it, is converted, and the same rows are read.
4. PostgreSQL: the same. `make test` runs the migrations on it, but on an empty database.
5. The last published version reads **and writes** the converted database (DB-3, DB-4).
6. `make test` passes, with the new tests.
7. The product manager was told what can be lost, and if going back needs the copy. That answer is for the history in `docs/releasing.md`.
