# What happens when someone signs in?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/accounts`

The name is found first, then the PIN is checked. Five wrong PINs lock the account for 15 minutes.

## Step by step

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

**The classes:** [`accounts`](../../class/server/accounts.md)
