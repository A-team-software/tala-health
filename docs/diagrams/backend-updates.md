# How does a new version reach a computer?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `backend/src/tala/updates`

Two things have their own versions: the **app** and the **model** that analyses the images. A new version is first *announced* by a signed text, the **manifest**. An administrator then *allows* it. Only then is its file received, checked, and made
ready. The package is mostly functions; the classes hold what is known.

## The parts

```mermaid
classDiagram
    class service["service.py"] {
        <<module>>
        announce(text: str) Manifest
        approve(by, computer, kind)
        known(kind) Update and Manifest
        state(system: str) dict
        need(system: str)
        download(system, find_url)
        bring(system, manifest, file, source)
        installer(system: str) Path
        import_from(folder: Path)
        start(find_url)
    }
    class Update {
        manifest: text, signed
        approved_by: str
        systems: str [*]
        get(kind: Kind) Update
    }
    class Manifest {
        <<dataclass, readOnly>>
        version: str
        notes: str
        model_format: int
        release_notes: str
        folder() str
    }
    class Kind {
        <<dataclass, readOnly>>
        name: app or model
        prefix: str
        systems: str [*]
    }
    class File {
        <<dataclass, readOnly>>
        name: str
        size: int
        sha256: str
        url: str
    }
    class Evaluation {
        <<dataclass, readOnly>>
        sensitivity: float
        specificity: float
        breasts: int
        african_patients: bool
    }
    class manifest["manifest.py"] {
        <<module>>
        read(text: str, public_key: str) Manifest
        kind_of(system: str) Kind
    }
    class Receiver {
        fetch(system, manifest, file, source, then)
        problem(system: str) str
        forget_problems()
    }
    class store["store.py"] {
        <<module>>
        receive(manifest, file, source) Path
        is_complete(manifest, file) bool
        is_genuine(target, file) bool
        from_url(url: str) Source
        from_path(origin: Path) Source
    }
    class Models {
        waiting() str
        refused() str
        choose(in_the_app: Path) Path
        install(package: Path, version: str)
        loaded(version: str)
        refuse(version: str)
    }
    Manifest --> "1" Kind : kind
    Manifest --> "1..*" File : files, one for each system
    Manifest --> "0..1" Evaluation : evaluation
    manifest ..> Manifest : creates
    service ..> manifest
    service ..> Update
    service --> "1" Receiver : receiver
    service ..> Models : creates
    service ..> store
    Receiver ..> store
```

- **`Update`** is what the hospital's database keeps: at most one line for the app and one for the model. Its manifest is checked again each time it is read.
- **`Source`** is where the file comes from: the internet, a USB stick, or the hospital server. The functions of `store` do not see the difference.
- **`Models`** holds the models on this computer: the one in use, and the one to try at the next start.

Two more modules have no class: `before_update.py` copies a database before a new version converts it, and `release_notes.py` reads the notes of each version.

## What happens when an administrator allows a new version of the app

On a computer used alone, or on the hospital server.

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

## The life of a model on a computer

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

## Not shown

Classes left out: `UpdateProblem`, `CannotReceive`, `NotAnUpdate` and `BadModel` (errors), `UpdatesConfig` (Django's registration of the package).

A computer connected to a hospital server receives its files from that server: see [`hospital_link`](backend-hospital-link.md). New versions are announced by TALA Central, which is outside this map, or by a USB stick.
