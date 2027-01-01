# What happens when the app opens?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `client/lib/main.dart`, `client/lib/core`, `client/lib/features/account`

The app needs a server, then someone signed in. The screen shown depends on what is missing.

## Step by step

```mermaid
sequenceDiagram
    participant t as : TalaApp
    participant st as settings : ServerSettings
    participant l as local : LocalServer
    participant se as session : Session
    t->>st: useLocal?
    alt the server inside the app
        t->>l: the hospital server to use, if any
        t-)l: start()
        Note over t: shows LocalServerScreen<br/>meanwhile
        l-)t: changed: ready, or failed
    else another address
        t->>l: stop()
    end
    t->>se: useServer(address)
    alt nobody has an account yet
        Note over t: RegisterScreen
    else nobody is signed in
        Note over t: LoginScreen
    else
        Note over t: HomeScreen
    end
```

**The classes:** [`core`](../../class/app/core.md)
