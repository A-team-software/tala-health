---
paths:
  - "backend/src/tala/**/*.py"
  - "backend/tests/**/*.py"
  - "backend/pyproject.toml"
  - "backend/uv.lock"
  - "central/src/app/**/route.ts"
  - "central/src/lib/**/*.ts"
---

# Backend API rules

They protect the server on each computer, the hospital server and TALA Central. How the code is organised: `docs/development/architecture.md`.

## Who may do what

- **API-1. Closed by default.** An endpoint needs a login. Opening one (`permission_classes = []`) needs a reason in the code, a limit on attempts if it checks a secret, and the
  product manager's agreement.
  *Check:* add the path to `test_everything_but_health_and_login_needs_a_login`.
- **API-2. Managing accounts, reading the access log, allowing an update, deleting an exam and connecting to TALA Central use `IsAdministrator`**, checked by the server. Anyone signed in may install an update
  that an administrator allowed. A button hidden in the app protects nothing.
  *Check:* a test where a doctor receives 403.
- **API-3. PINs, tokens and keys are never logged, returned or stored in clear.** The database has only the hash of a login's token and of a PIN. The key that a hospital sends to TALA Central is kept as it is, as it must be sent again: it never leaves the server. The lock after 5 wrong PINs and the limit
  of attempts stay.
- **API-4. Each action on an account, an exam or an update writes its line in the access log**, without anything that names a patient: an exam is named by its reference.

## What comes in

- **API-5. Every input is checked before it is used**: a serializer for JSON, `api/uploads.py` for files, `intake.ts` at TALA Central. An endpoint that takes files
  refuses a size that is too large before it reads the body (`refuse_too_large`).
- **API-6. Uploads stay in memory.** `FILE_UPLOAD_HANDLERS` does not change, and no code writes an image to a file: it could be left on a disk. One exception exists, in
  `breast/infrastructure/decoders.py`, because Mammo-FM only reads a path: it is deleted at once. Do not add another.
- **API-7. Nothing from a request becomes a path, a command, a module name or SQL.**
- **API-8. Another program is not trusted**, even ours: a computer checks again what the hospital server gives it, and its certificate through the code; updates are checked with
  their signature each time.

## What goes out

- **API-9. One form for errors**: `{"detail": {"message": ...}}`, from `api/errors.py` (at TALA Central, `{"message": ...}` from `lib/http.ts`), in French, saying what to do. A new kind of error is added to `STATUS`. No stack trace, path or
  internal name in an answer.
- **API-10. Never a result that was not computed.** An incomplete exam, an unreadable image or a stopped worker is said as such. It is never "no sign of cancer".
- **API-11. The form of an answer is chosen on purpose**, field by field: never a whole model or an internal object. Those of an analysis are in `api/presenters.py`. A change is compared with the app's code that reads them (`client/lib/features/*/`), as its tests use a fake server.
- **API-12. Programs are updated separately.** Add optional fields; do not rename, remove or change the meaning of one. If a computer and a hospital server of the previous
  version would no longer understand each other, change `LINK` in `hospital_link/versions.py`. TALA Central still accepts what published versions send, and an item it or the hospital
  server does not know must not lose the others.

## How it is written

- **API-13. Views only translate** between HTTP and the use cases. Rules are in the `domain`, in the use cases or in `service.py`.
- **API-14. The layers hold**: a package uses only those below it, the `domain` is pure Python, exam types do not import each other, the backend never imports `research/`, and adapters are
  chosen in `api/container.py` only.
  *Check:* `backend/tests/unit/test_architecture.py`. Its list changes only on purpose, with the reason in the pull request.
- **API-15. `TALA_*` settings are read in `shared/config.py` only.** A new one is documented where it is used.
- **API-16. The alert threshold and the performance figures come from the model card**, never from a constant in the code.
- **API-17. It works without internet and on Windows**: no call to the outside during an analysis, no path written with `/`, no program that a hospital's computer does not have. A slow or
  absent network has a time limit, and never blocks an analysis.
- **API-18. A new library has a reason, a licence allowed by `docs/legal/licences.md`, a pinned version in the lock file, and passes `make audit`.** It also makes the installers larger.
- **API-19. New behaviour has a test that fails without it**, through HTTP when it is an endpoint, with fakes and not the model. The refused cases are tested too: no login, wrong role, bad
  input.
- **API-20. No error is swallowed.** Catch the exception that is expected, and log what a person needs to repair it, without a patient's details.

*Before a change is accepted:* `make lint` and `make test`; for TALA Central, `make central-test`. A new or changed endpoint is in the tables of `docs/development/architecture.md`.
