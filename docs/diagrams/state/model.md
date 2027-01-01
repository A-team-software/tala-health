# How does a new model come into use on a computer?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/updates/installed_model.py`

A new model is tried when the server starts. If it does not work, or if three tries in a row were cut, it is refused, and the one before goes on.

## The states

```mermaid
stateDiagram-v2
    [*] --> Waiting : install
    Waiting --> Tried : next start [files usable, fewer than 3 tries]
    Tried --> InUse : loaded
    Tried --> Refused : refuse
    Tried --> Tried : next start, after a cut [fewer than 3 tries]
    Tried --> Refused : next start [3 tries]
    Waiting --> Refused : next start [files missing]
    InUse --> Previous : a newer model is loaded
    Previous --> [*] : deleted when another one is loaded
```

While a model is tried or refused, the one that was in use stays. The names of the states are those of this page: the code keeps them as `next`, `active` and `refused` in a small file, `state.json`.

**The classes:** [`updates`](../class/server/updates.md)
