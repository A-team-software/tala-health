# What happens when the hospital server starts?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/hospital_server`, `backend/src/tala/central`, `backend/src/tala/updates`

The database starts first. A backup is made before a new version changes it.

## Step by step

```mermaid
sequenceDiagram
    participant m as main.py
    participant d as database.py
    participant s as server.py
    participant b as backup.py
    participant o as central, updates
    m->>m: prepare: certificate and backup code, when missing
    m->>d: start PostgreSQL
    d-->>m: its port
    m->>s: serve(folder, port, postgres_port)
    opt a new version will convert the database
        s->>b: create a backup, unless one was just made
    end
    s->>s: convert the database
    s->>d: announce: the menu can now be used
    s-)o: start their work in the background
    s-)b: check every 10 minutes whether a backup is due
    Note over s: answers the computers until it<br/>is stopped
```

If PostgreSQL stops or a backup was restored, the server ends by itself so that Windows starts it again.

**The classes:** [`hospital_server`](../../class/server/hospital-server.md)
