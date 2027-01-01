# What happens when a new version of the app is installed?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `client/lib/features/updates`, `client/lib/features/breast/data/tala_api.dart`

An administrator allows the version. The card then waits for its file, and someone chooses when to install.

## Step by step

```mermaid
sequenceDiagram
    actor admin as administrator
    participant u as : UpdateCard
    participant a as api : TalaApi
    u->>a: update()
    a-->>u: UpdateState: a new version, not allowed
    admin->>u: allow it
    u->>a: approveUpdate()
    loop every 5 seconds, until it is on this computer
        u->>a: update()
        opt the file is ready on the hospital server
            u->>a: prepareUpdate()
        end
    end
    admin->>u: install
    u->>a: updateInstaller()
    a-->>u: where the checked installer is
    u->>u: start(path)
```

Anyone can install once it is allowed, not only an administrator, and never during an analysis of mammograms. Without a new version, the card asks again every 30 minutes.

**The classes:** [`updates`](../../class/app/updates.md)
