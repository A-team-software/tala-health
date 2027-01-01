# How does a computer work with its hospital server?

**Drawn from:** commit `e9ac964`, 2027-01-01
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
        relay(items) RelayAnswer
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

**What happens:** [when someone signs in on a connected computer](../../sequence/server/hospital-link.md)

## Not shown

Every class of the package is drawn. `relay` carries what is meant for TALA Central, which only the hospital server contacts. Its answer, `RelayAnswer`, is drawn with [`central`](central.md): "refused" only when the server answers that the content is not valid or too large (400 or 413), "later" after any other failure, or when nobody is signed in on the server. What the server answers is on the pages of [`api`](api.md) and [`hospital_server`](hospital-server.md).
