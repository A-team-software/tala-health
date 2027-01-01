# What happens when the server inside the app starts?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/desktop`, `backend/src/tala/updates/installed_model.py`

The app starts one program, which starts the others. The app waits until the model is loaded.

## Step by step

```mermaid
sequenceDiagram
    participant app
    participant m as main.py
    participant p as programs.py
    participant w as worker.py
    participant s as server.py
    participant mo as : Models
    app-)m: start, with the file to write when ready
    m->>p: start_redis(folder)
    m->>mo: choose the model for this start
    m->>p: start_worker(folder)
    p-)w: run()
    m->>s: serve(ready_file, running)
    s->>s: convert the database, after a copy
    Note over w: loads the model, then writes<br/>READY in Redis
    alt READY
        s->>mo: loaded(version)
        s->>s: start the background work
        s-)app: writes the ready file: address of the server
    else the worker or Redis stopped
        s->>mo: refuse(version), if it was a new model
        Note over s: everything stops, and the app<br/>offers to start again
    end
```

The server watches the app: when the app closes or crashes, `stop_with` stops the server, its worker and Redis. If Redis or a worker stops, `stop_if_one_stops` stops all of them.

**The classes:** [`desktop`](../../class/server/desktop.md)
