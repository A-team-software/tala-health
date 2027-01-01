# Who can sign in, and what is written about it?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `backend/src/tala/accounts`

An **account** is one person, with a 4-digit PIN and a role. A **session** is one signed-in app. The **access log** is a list of events: who did what, and when. The rules are functions in `service.py`; the classes are what the database keeps.

## The parts

```mermaid
classDiagram
    class Account {
        username: str, unique
        name: str
        is_active: bool
        failed_logins: int
        locked_until: date and time [0..1]
        is_administrator() bool
        username_for(name: str) str
    }
    class Role {
        <<enumeration>>
        ADMINISTRATOR
        DOCTOR
    }
    class Session {
        LIFETIME = 12 hours
        expires_at: date and time
        open(account: Account) token
        find(token: str) Session
    }
    class Event {
        at: date and time
        who: str
        about: str
        computer: str
    }
    class Action["Event.Action"] {
        <<enumeration>>
        SIGNED_IN
        REFUSED
        LOCKED
        ANALYSED
        EXAM_OPENED
        EXAM_DELETED
        UPDATE_ALLOWED
    }
    class service["service.py"] {
        <<module>>
        sign_in(name, pin, computer) Account
        sign_out(session, computer)
        register(name, pin, licensed, computer) Account
        create(name, pin, role, by, computer) Account
        change_pin(account, pin, by, computer, keep_session)
        change_role(account, role, by, computer)
        set_active(account, active, by, computer)
        record(action, who, about, computer)
    }
    class PinValidator {
        validate(password: str, user)
    }
    Account "1" *-- "*" Session : sessions
    Account --> "1" Role : role
    Event --> "1" Action : action
    service ..> Account
    service ..> Session
    service ..> Event : creates
    service ..> PinValidator : through Django
```

- Sessions belong to their account: when it is deleted, they go too.
- There is no line between `Event` and `Account` on purpose: names are copied into the log, so that an old line still says who, even after the account changed.
- `register` does not know what a licence is. It receives a question to ask, `licensed`, from the package above: this keeps `accounts` independent of [`central`](backend-central.md).

## What happens when someone signs in

```mermaid
sequenceDiagram
    participant caller
    participant s as service.py
    participant a as : Account
    participant e as Event
    caller->>s: sign_in(name, pin, computer)
    s->>a: find it by its name
    s->>a: check the PIN, unless it is locked
    alt right PIN, open account
        s->>e: SIGNED_IN
        s-->>caller: account
    else already locked
        s-->>caller: Locked
    else wrong PIN or closed account
        s->>e: REFUSED
        opt fifth wrong PIN
            s->>e: LOCKED, for 15 minutes
        end
        s-->>caller: WrongPin or Locked
    end
```

The caller then opens the `Session`. An unknown name gives the same answer as a wrong PIN.

## Not shown

Classes left out: `Refused`, `WrongPin` and `Locked` (the three errors of `service.py`, each with its message for the person), `Command` (`create_account`, for the team's own computers), `AccountsConfig` (Django's registration of the package).

Nine other kinds of event are not listed in `Event.Action`. The database migrations are not drawn.
