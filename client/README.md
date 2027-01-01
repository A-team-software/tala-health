# TALA Health desktop client

Flutter app (French) that clinicians install on Windows. The installer contains everything: the app, the TALA
server, its queue (Redis and a Celery worker) and its model. The analysis runs on the same computer, without internet. The
app can also share its accounts with other computers through a hospital server, or use an analysis server.

## Develop

```bash
make run           # the server, in one terminal
make account       # once: an account (asks for a name, a role and a PIN) to sign in with
make client-run    # the app, on Windows only, in another
make client-test   # analysis and tests, with a fake server
# The app against the running server and the real model:
cd client && flutter test integration_test -d windows "--dart-define=TALA_NAME=<name>" --dart-define=TALA_PIN=...
```

## Layout

- `lib/core/`: theme, French wording rules, which server to use (saved on the computer), the server inside the app, the hospital server
- `lib/features/account/`: first start, login screen and the signed-in session (in memory only: closing the app signs out)
- `lib/features/central/`: the hospital's connection to TALA Central, and the doctor's opinion on a result
- `lib/features/updates/`: the offer to install a new version
- `lib/features/breast/`: `domain/` (results), `data/` (API client), `presentation/` (screen, widgets)

## Installer

GitHub builds it (`.github/workflows/installers.yml`) after the tests pass, checks that it installs, starts and
analyses an image, and keeps it for 30 days on the run's page (Actions > Installers):

| | Needs |
|---|---|
| `TALA-Health-Setup.exe` (French, no administrator rights) | Windows 10 or 11, 64-bit |

Plan for 8 GB of memory, 16 GB for chest CT scans (5 GB for a scan, on an Apple M4's processor), and 4 GB of free disk. The full installer is over 1 GB: copy it on a USB stick where the
connection is slow. GitHub's has no demonstration cases, which are not in git. The Windows package takes them when
`artifacts/demo_cases` is on the computer that builds it (`packaging/tala_server.spec`): this was not tried.

**Do not give it to a hospital before Mammo-CLIP's authors agree**: see [docs/legal/licences.md](../docs/legal/licences.md).

The workflow runs for each version published, or by hand from the Actions page: not after a merge, to save money. Publishing a version, which also
creates a GitHub release: [docs/development/releasing.md](../docs/development/releasing.md).

**It is not signed yet.** Windows SmartScreen shows a warning until we have a Windows code-signing certificate.

## On a hospital's computer

1. Install and open the app. The first start can take a minute or more while the antivirus reads the new files.
2. Create the first account: your name and a 4-digit PIN, asked each time the app is opened. It is an administrator: click
   your name at the top left to add the others, see the access log or change your PIN.

The accounts and the log (`server.log`, for support) are in `%LOCALAPPDATA%\TALA Health`.

So is the **history of exams** (**Historique**, at the top of the app): each analysis, with the patient's name, number and birth
date when the files give them or a doctor adds them. They are encrypted with the key in `tala.sqlite3.key`, next to the
database. Windows protects that key for the Windows account: copied to another computer or account, the history
cannot be read. **If a Windows password is reset by
IT rather than changed by its owner, the key is lost**: the app says so, deletes nothing, and analyses still work, but the
history cannot be read any more. No image is ever saved: they stay in the hospital's archive. Anonymised copies that a doctor
chose to share with [TALA Central](../central/README.md) wait there until they are sent.

Administrators delete one exam, or all before a date, in the history. They are also removed from the copies in `backups`, made
before updates. On a computer connected to a [hospital server](../docs/hospitals/hospital-server.md#history-of-exams), the history is the
hospital's: deleting needs the server, and reaches every computer.

**Forgotten PIN:** an administrator gives a new one in the app. If no administrator can sign in, close the app and delete
`tala.sqlite3` in that folder: all the accounts, the log **and the history** are lost, and the app asks to create the first
account again.

## Connecting to a hospital server

For the same accounts on several computers, each analysing its own images: [docs/hospitals/hospital-server.md](../docs/hospitals/hospital-server.md).

## Connecting to an analysis server

For several computers using one for their analyses. Start the shared one with
`HOST=0.0.0.0 TALA_ALLOWED_HOSTS=<its address> make run`, create the accounts on it with `make account` (see
[docs/development/setup.md](../docs/development/setup.md)), then set its address in the app under Réglages > Serveur d'analyse.

That server uses plain HTTP, so PINs and images can be read on the network: put it behind HTTPS before using it with real
patient images.

With `make client-run`, `make run` on this computer stands in for the server inside the app, which that build does not
contain.
