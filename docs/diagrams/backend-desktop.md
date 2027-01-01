# How does the server inside the app start and stop?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `backend/src/tala/desktop`

On each computer, the app starts its own server. It is three programs that live and die together: the web server, **Redis** (the queue, in memory only) and a **worker** that holds the AI model. Where the chest model is installed, a second worker
holds it. The package has no class: it is four modules of functions.

## The parts

```mermaid
classDiagram
    class main["main.py"] {
        <<module>>
        main(argv)
        data_dir() Path
    }
    class programs["programs.py"] {
        <<module>>
        start_redis(folder) process and address
        start_worker(folder, kind) process
        stop_with(pid, before)
        stop_if_one_stops(programs)
        stop_redis()
        kill(programs)
    }
    class server["server.py"] {
        <<module>>
        serve(ready_file, running)
    }
    class worker["worker.py"] {
        <<module>>
        READY
        run()
        run_chest()
    }
    class Models["updates : Models"] {
        choose(in_the_app) Path
        loaded(version)
        refuse(version)
    }
    main ..> programs
    main ..> server
    main ..> worker
    main ..> Models : creates
    server ..> programs
    server ..> worker : READY
    server ..> Models : creates
```

## What happens when the app is opened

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

## Not shown

There is no class to leave out. How the app itself starts this program is on the page of [`core`](app-core.md): `LocalServer`. With a hospital server, the accounts of this computer are in a separate database file.
