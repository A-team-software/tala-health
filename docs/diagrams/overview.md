# What are the parts of the code, and which one uses which?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `backend/src/tala`, `backend/tests/unit/test_architecture.py`, `client/lib`

TALA Health has two halves. The **server** (Python, `backend/src/tala`) analyses the images and keeps the accounts and the history. The **app** (Flutter, `client/lib`) is what the clinician sees; it only talks to the server, by
requests. In the installed product, a copy of the server runs inside the app.

An arrow goes from the part that uses to the part that is used: a change in the second can force a change in the first. Each part has its own page, with its classes, in the [list](README.md).

## The server, below its programs

```mermaid
flowchart TD
    api["«package» api<br/>answers the app's requests"]
    hospital_link["«package» hospital_link<br/>from a computer to its hospital server"]
    exams["«package» exams<br/>the history"]
    central["«package» central<br/>what waits for TALA Central"]
    updates["«package» updates<br/>new versions"]
    accounts["«package» accounts<br/>people, logins, access log"]
    breast["«package» breast<br/>mammograms"]
    chest["«package» chest<br/>chest CT scans"]
    shared["«package» «global» shared<br/>configuration, log, background work"]
    api -.-> hospital_link
    api -.-> exams
    api -.-> central
    api -.-> updates
    api -.-> accounts
    api -.-> breast
    api -.-> chest
    hospital_link -.-> exams
    hospital_link -.-> central
    hospital_link -.-> updates
    hospital_link -.-> accounts
    exams -.-> central
    exams -.-> updates
    exams -.-> accounts
    central -.-> updates
    updates -.-> accounts
```

`shared` is marked «global»: its arrows are left out of the drawing, and are in the table. `breast` and `chest` use no other package, not even `shared`: the medical rules depend on nothing else.

## The server's two programs

```mermaid
flowchart TD
    desktop["«package» desktop<br/>the server inside the app"]
    hospital_server["«package» hospital_server<br/>the hospital's common server"]
    api["«package» api"]
    hospital_link["«package» hospital_link"]
    exams["«package» exams"]
    central["«package» central"]
    updates["«package» updates"]
    accounts["«package» accounts"]
    chest["«package» chest"]
    desktop -.-> api
    desktop -.-> hospital_link
    desktop -.-> central
    desktop -.-> updates
    desktop -.-> accounts
    desktop -.-> chest
    hospital_server -.-> api
    hospital_server -.-> exams
    hospital_server -.-> central
    hospital_server -.-> updates
    hospital_server -.-> accounts
```

Nothing uses these two: they are the top. There is no circle anywhere in the server. A test, `test_architecture.py`, holds the list of what each package may use, and fails when a package uses another one.

| Package | Uses, in the code | Allowed by the test, but not used today |
|---|---|---|
| `shared` | nothing | |
| `breast` | nothing | `shared` |
| `chest` | nothing | `shared` |
| `accounts` | nothing | `shared` |
| `updates` | `shared`, `accounts` | |
| `central` | `shared`, `updates` | |
| `exams` | `shared`, `accounts`, `updates`, `central` | |
| `hospital_link` | `shared`, `accounts`, `updates`, `central`, `exams` | |
| `api` | `shared`, `breast`, `chest`, `accounts`, `updates`, `central`, `exams`, `hospital_link` | |
| `hospital_server` | `shared`, `accounts`, `updates`, `central`, `exams`, `api` | |
| `desktop` | `shared`, `chest`, `accounts`, `updates`, `central`, `hospital_link`, `api` | `exams` |

## The app

```mermaid
flowchart TD
    main["main.dart<br/>starts the app, chooses the screen"]
    breast["features/breast<br/>home screen, mammograms,<br/>and every request to the server"]
    account["features/account<br/>login, accounts"]
    history["features/history<br/>past exams"]
    central["features/central<br/>TALA Central, the doctor's opinion"]
    chest["features/chest<br/>chest CT scans"]
    updates["features/updates<br/>new versions"]
    release_notes["features/release_notes<br/>what each version brought"]
    main -.-> account
    main -.-> breast
    breast <-.-> account
    breast <-.-> history
    breast <-.-> central
    breast <-.-> chest
    breast <-.-> updates
    breast -.-> release_notes
    history -.-> account
    updates -.-> release_notes
```

Every part also uses `core` (settings, colours, shared wording), which uses none of them. A double arrow means that each side uses the other. `features/breast` is the centre: it holds the home screen and `TalaApi`, the only class that talks to
the server. No test watches the app's dependencies.

## What happens when a doctor asks for an analysis

The mammograms cross the packages in this order, in the installed app.

```mermaid
sequenceDiagram
    participant app as app : TalaApi
    participant api
    participant breast
    participant accounts
    participant exams
    participant central
    app->>api: POST /api/breast/analyses (1 to 4 images)
    api->>breast: analyse, in the worker
    breast-->>api: a verdict for each breast
    api->>accounts: a line in the access log
    api->>exams: keep the result, without the images
    opt connected to a hospital server
        Note over api: hospital_link shares the exam<br/>in the background
    end
    api->>central: the figures, without the patient
    Note over central: kept to be sent later, only if<br/>this hospital is connected
    api-->>app: the result
```

The package pages say what happens inside each step.

## Not shown

- **TALA Central itself** (`central/` at the top of the repository): another program, outside this map. When a hospital is connected, data leaves for it: the figures of each analysis, the doctors' opinions, the confirmed outcomes of a
  study, facts about the computers and, when everyone agreed, anonymised images. The package `central` above is only the hospital's side.
- `research/` (evaluation of the model), `packaging/` (the installers) and the tests.
- Libraries: Django, PyTorch, Flutter, Redis, PostgreSQL.
- Imports made only inside a function are counted as the others.
