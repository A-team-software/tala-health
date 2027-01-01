# What does every part of the server share?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `backend/src/tala/shared`

`shared` holds the few things that every package needs: the configuration, the log file, the code by which a computer recognises its hospital server, and work that is repeated in the background. It knows nothing of medicine or of hospitals.

## The parts

```mermaid
classDiagram
    class ServerConfig {
        <<dataclass, readOnly>>
        database: Path
        standalone: bool
        redis_url: str [0..1]
        hospital_server: str [0..1]
        is_hospital_server: bool
        model_dir: Path [0..1]
        from_env() ServerConfig
    }
    class Settings {
        <<dataclass, readOnly>>
        model_card: Path
        cancer_head: Path [0..1]
        device: str [0..1]
        mammo_clip_weights() Path
        sybil_weights() Path
        demo_cases_dir() Path
        from_env() Settings
    }
    class config["config.py"] {
        <<module>>
        export(changes)
        version() str
        redis_server_path() Path
        postgres_bin() Path
    }
    class Background {
        soon()
        start(work)
    }
    class log_file["log_file.py"] {
        <<module>>
        log_to(path: Path)
        shorten(log: Path)
    }
    class server_code["server_code.py"] {
        <<module>>
        code_of(certificate: bytes) str
        readable(code: str) str
        normalise(code: str) str
    }
    config ..> ServerConfig : checks the names against
```

- **`ServerConfig`** says what kind of server this process is: alone in the app, connected to a hospital server, or the hospital server itself. **`Settings`** says where the model and its files are. Both are read from environment variables, and only
  in `config.py`.
- **`Background`** repeats one piece of work in its own thread for as long as the server runs. Four use it: what is sent to TALA Central, the sharing of the history, the downloads of new versions, and the daily backup.

## What happens when there is something to send at once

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

## Not shown

Every class of `shared` is drawn. Left out: twelve other fields of `ServerConfig` (keys, folders, PostgreSQL), and `artifacts_dir`, `third_party_dir`, `model_dir`, `sybil_dir` and `mammo_clip_src` of `Settings`.
