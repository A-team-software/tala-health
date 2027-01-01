# What happens when the figures of an analysis are sent to TALA Central?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/central`, `backend/src/tala/shared/background.py`

On a computer used alone, or on the hospital server.

## Step by step

```mermaid
sequenceDiagram
    participant caller
    participant s as service.py
    participant o as Outgoing
    participant b as sending : Background
    participant c as client.py
    participant l as : Link
    caller->>s: add_exam(analysis, images, seconds)
    opt connected
        s->>o: put the figures, field by field
        s-)b: soon()
    end
    s-->>caller: the exam's identifier
    b->>s: send_all(status)
    s->>o: the first 100, without the images
    s->>c: call(...)
    alt received
        s->>o: delete them, also those refused
        s->>l: keep the answer: licence, study, newest version
    else no answer
        s->>l: problem: sent later
    end
```

The images follow, one by one. This also runs every 15 minutes with nothing to send: that is how the licence is renewed.

**The classes:** [`central`](../../class/server/central.md)
