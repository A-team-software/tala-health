# What happens when someone signs in on a connected computer?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/hospital_link`, `backend/src/tala/accounts`

The hospital server is asked first. When it does not answer, the computer uses the copy of the account that it kept.

## Step by step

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

**The classes:** [`hospital_link`](../../class/server/hospital-link.md)
