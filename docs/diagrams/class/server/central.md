# What does a hospital keep for TALA Central, and when does it leave?

**Drawn from:** commit `e9ac964`, 2027-01-01
**Sources:** `backend/src/tala/central`

This is the **hospital's side** of the connection to TALA Central, the team's server. It is optional: without it, a hospital works the same. What must leave waits in the database until it can be sent, then is deleted. **An item that the receiver refuses is deleted too, alone**: it is lost, and the rest still goes. Nothing in it names a patient.

## The parts

```mermaid
classDiagram
    class Link {
        address: str
        key: str
        hospital: str
        licence: text, signed
        images_allowed: bool
        images_accepted: bool
        last_sync: date and time [0..1]
        problem: str
        study: dict
        get() Link
        connected() bool
    }
    class Outgoing {
        uid: str, unique
        data: dict
        content: bytes [0..1]
        put(uid, kind, data, content)
    }
    class Kind["Outgoing.Kind"] {
        <<enumeration>>
        EXAM
        FEEDBACK
        IMAGE
        COMPUTER
        OUTCOME
    }
    class RelayAnswer {
        <<enumeration>>
        received
        refused
        later
    }
    class Licence {
        <<dataclass, readOnly>>
        hospital: str
        plan: str
        expires: date
        state(today: date) valid, ending or expired
    }
    class service["service.py"] {
        <<module>>
        connect(address, code)
        disconnect()
        accept_images(accepted: bool)
        load_licence(text: str)
        licensed() bool
        add_exam(analysis, images, seconds, exam) str
        add_feedback(exam, side, agrees, conclusion, basis)
        add_images(exam, images)
        add_outcome(exam, study, outcome)
        study_of(day: date) str
        receive(items)
        send_all(status)
        relay_all(relay)
        start(status, relay)
    }
    class licence["licence.py"] {
        <<module>>
        read(text: str, public_key: str) Licence
    }
    class client["client.py"] {
        <<module>>
        call(address, method, path, key, data) status and body
        normalise(address: str) str
    }
    class computer["computer.py"] {
        <<module>>
        facts(folder, recent_seconds) dict
    }
    Outgoing --> "1" Kind : kind
    licence ..> Licence : creates
    service ..> Link
    service ..> Outgoing
    service ..> RelayAnswer
    service ..> licence
    service ..> client
    service ..> computer
```

- **`Link`** has one line at most: the connection, the licence, what may be sent, and the study in progress.
- **`Outgoing`** is the waiting list. The same `uid` replaces what waits: a doctor who changes an opinion before it left sends only the last one.
- Images wait here only when both `images_allowed` (the team) and `images_accepted` (the hospital's administrator) are true.
- **`RelayAnswer`** is what became of a group given to the hospital server: received, refused for good, or to be tried again later.
- `service.py` has four subjects: the connection, the licence, what is sent, and the study.

**What happens:** [when the figures of an analysis are sent to TALA Central](../../sequence/server/central.md)

## Not shown

Classes left out: `CentralProblem` and `NotALicence` (errors), `Status` (how Windows gives the memory of the computer, inside `computer.py`), `CentralConfig` (Django's registration of the package).

- **TALA Central itself**: data leaves for it at `client.call`. What it does with them is outside this map.
- **A computer connected to a hospital server** does not call TALA Central: `relay_all` hands what waits to [`hospital_link`](hospital-link.md), which gives it to that server, in groups of 100 at most, and images one by one. The server refuses a whole group without saying for which item: the group is cut in two, and again, until the refused item is alone. Only that one is deleted, with a line in the log. After any other failure, everything not yet delivered is kept for the next turn.
- The licence key, the newest version and the usual time of an analysis, also kept in `Link`.
