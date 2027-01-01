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
  (`docs/hospitals/going-back.md`).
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

## Data that stays right

- **DB-18. A power cut at any moment leaves a database that opens, and the next start finishes the update.** Migrations keep Django's transaction: no `atomic = False`. Work done outside
  the database is repeatable, or written under another name then renamed, as `copy_database` does.
  *Check:* kill `migrate` at several moments on a copy, run it again, and compare the rows.
- **DB-19. One line of migrations.** Two branches that each add one to the same app make two ends, and `migrate` stops. The second to merge deletes its own, not yet published, and
  makes it again on top of `master`. No `makemigrations --merge`.
- **DB-20. A migration never imports the app's code** (`tala.…`): that code changes later, and the migration would change with it. It uses `apps.get_model`, and keeps its own copy of what it needs.
- **DB-21. The length of a text is checked before it is saved.** SQLite accepts one that is too long, PostgreSQL refuses it: the fault would only show in a hospital. What a person typed is
  refused with a message; a copied name or address may be cut, as in `exams/service.py`.
  *Check:* a test saves a text longer than its column.
- **DB-22. The database itself refuses impossible data**: `unique` for what exists once, a foreign key for a link, a `CheckConstraint` for a new column with few possible values. A check in Python is not
  enough when two requests arrive together. On a table already in use, the migration first deals with the rows that break it (DB-5).
- **DB-23. Receiving the same data twice changes nothing**, for the history and for TALA Central: the network cuts, and computers send again. What is sent has an identifier made by the sender, and one bad item
  does not block the others.
  *Check:* a test sends the same batch twice, then one with a bad item in the middle.
- **DB-24. What grows with the hospital is read in parts**: a page, or a limit. A column used often to filter or sort has an index. An encrypted column cannot have one: searching for a patient reads the whole
  history, so nothing else may do that during an analysis.
- **DB-25. Dates keep their time zone**: `timezone.now()`, never `datetime.now()`, for what goes in the database. "Today" is the hospital's day (`timezone.localdate()`).
- **DB-26. A backup counts once it was restored.** A change of the backup or of a table it holds is tried by restoring, on another server and over an older version.
  *Check:* `test_a_backup_restores_everything_on_another_server`, `test_an_old_backup_restored_on_the_same_server_is_converted`.
- **DB-27. At TALA Central, a request never becomes a query as it is.** Each value is first checked to be the expected type (zod, or `text`): an object such as `{"$ne": null}` would match everything. In a `$regex`,
  only characters that were filtered.

## Before a change is accepted

All of these, in this order. The pull request gives the result of each one, or says "not run" and why:

1. `makemigrations --check --dry-run` (DB-1), and no published migration changed (DB-2).
2. The SQL was read: `uv run --frozen python manage.py sqlmigrate <app> <number>`.
3. SQLite: a database with rows, as the last published version leaves it, is converted, and the same rows are read.
4. PostgreSQL: the same. `make test` runs the migrations on it, but on an empty database.
5. The last published version reads **and writes** the converted database (DB-3, DB-4).
6. The conversion was interrupted, then started again (DB-18).
7. With a long history (20,000 exams), the time and the disk space of the conversion were measured. A slow computer takes several times longer: more than a few seconds here goes in the pull request.
8. `make test` passes, with the new tests.
9. The product manager was told what can be lost, and if going back needs the copy. That answer is for the history in `docs/development/releasing.md`.
