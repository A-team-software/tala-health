# What happens when an administrator allows a new version of the app?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/updates`

On a computer used alone, or on the hospital server.

## Step by step

```mermaid
sequenceDiagram
    participant caller
    participant s as service.py
    participant u as : Update
    participant d as downloads : Background
    participant r as receiver : Receiver
    participant st as store.py
    caller->>s: announce(signed text)
    s->>s: read and check the signature
    s->>u: keep it, not allowed yet
    caller->>s: approve(by)
    s->>u: approved_by = by
    s-)d: soon()
    d->>s: download what is missing
    s->>r: fetch(system, manifest, file, source)
    r->>st: receive(manifest, file, source)
    alt complete and genuine
        st-->>r: path of the file
    else cut
        Note over r: what was received stays, and<br/>it goes on later
    end
    caller->>s: installer(system)
    s->>st: is_genuine: checked once more
    s-->>caller: where the installer is
```

The person then starts the installer: nothing installs itself.

**The classes:** [`updates`](../../class/server/updates.md) | **The life of a model:** [its states](../../state/model.md)
