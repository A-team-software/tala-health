# How does a computer work with its hospital server?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `backend/src/tala/hospital_link`

A hospital can have one common server for its accounts and its history. This package is the **computer's side** of that link, inside each app. The images are still analysed on the computer. When the server does not answer, the work goes on with
what the computer knows.

## The parts

```mermaid
classDiagram
    class Logins {
        keep(session_id: int, token: str)
        of(session_id: int) str [0..1]
        forget(session_id: int) str [0..1]
        all() session and token [*]
    }
    class service["service.py"] {
        <<module>>
        sign_in(name, pin) Account, token, warning
        register(name, pin) Account, token
        sign_out(session)
        ask(session, method, path, data) Response
        forward(session, request) Response
        change_own_pin(session, current, new) Response
        relay(items) bool
        update_source(system, version, size) Source
    }
    class exams["exams.py"] {
        <<module>>
        start()
        share()
    }
    class connection["connection.py"] {
        <<module>>
        ask(method, path, data, token) JSON
        call(method, path, data, token) bytes
    }
    class versions["versions.py"] {
        <<module>>
        headers() dict
        check_server(answer)
        refuse_old_computers(get_response)
    }
    class HospitalServerProblem {
        message in French, for the user
    }
    HospitalServerProblem <|-- IncompatibleVersions
    service --> "1" Logins : logins
    service ..> connection
    exams ..> service
    exams ..> connection
    connection ..> versions
    connection ..> HospitalServerProblem : creates
    versions ..> IncompatibleVersions : creates
```

- **`Logins`** holds, in memory only, the login of each person on the hospital server. It is empty after someone signed in without the server.
- **`forward`** passes a request on as it came: accounts, the access log and the licence belong to the server.
- **`share`** runs every minute: it gives the server the new exams, then deletes those that were deleted there.
- **`versions`** lets the two sides say when one is too old for the other. `refuse_old_computers` runs on the hospital server; the rest runs on the computer.

## What happens when someone signs in on a connected computer

```mermaid
sequenceDiagram
    participant caller
    participant s as service.py
    participant c as connection.py
    participant a as accounts
    participant l as logins : Logins
    caller->>s: sign_in(name, pin)
    s->>c: ask(POST /api/auth/login)
    alt the server accepts
        c-->>s: account and the server's token
        s->>a: remember a copy of the account, open a session here
        s->>l: keep the server's token
        s-->>caller: account, token
    else the server does not answer, or is too old
        s->>a: sign_in, if this account was already used here
        s-->>caller: account, token, warning
    else the server refuses
        s->>a: delete the copy, if this PIN was still right here
        s-->>caller: WrongPin
    end
```

An account locked on the server is refused here too (`Locked`), and its copy stays.

## Not shown

Every class of the package is drawn. `relay` carries what is meant for TALA Central, which only the hospital server contacts. What the server answers is on the pages of [`api`](backend-api.md) and [`hospital_server`](backend-hospital-server.md).
