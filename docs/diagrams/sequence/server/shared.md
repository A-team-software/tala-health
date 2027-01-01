# What happens when there is something to send at once?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/shared`

`Background` repeats one piece of work for as long as the server runs, and can be woken up before its time.

## Step by step

```mermaid
sequenceDiagram
    participant caller
    participant b as sending : Background
    participant work
    loop until the server stops
        b->>work: do it
        alt it fails
            Note over b: written in the log, tried<br/>again at the next turn
        end
        Note over b: waits for its period, or for<br/>"soon"
        caller-)b: soon()
    end
```

`soon()` does not wait for the work: the caller goes on. A failure is never shown to the person by this class; each package keeps its own message.

**The classes:** [`shared`](../../class/server/shared.md)
