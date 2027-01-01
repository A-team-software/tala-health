# What is the hospital server made of?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `backend/src/tala/hospital_server`

The **hospital server** is one program on one computer of the hospital. It holds the accounts, the access log and the history for all the others. It has no AI model. It runs its own database, PostgreSQL, and makes a backup every day. An
administrator manages it with a menu. Nearly everything is functions, grouped in six modules.

## The parts

```mermaid
classDiagram
    class main["main.py"] {
        <<module>>
        main(argv) menu, prepare, run or backup
        prepare(folder)
        run(folder, port)
        open_menu(folder, port)
        use_django(folder, postgres_port)
    }
    class server["server.py"] {
        <<module>>
        serve(folder, port, postgres_port)
    }
    class menu["menu.py"] {
        <<module>>
        show(folder, port, postgres_port)
        show_accounts()
        create_account()
        show_log()
        backup_settings(folder, postgres_port)
        restore_backup(folder, postgres_port) bool
        update() bool
    }
    class database["database.py"] {
        <<module>>
        start(folder) port
        stop(folder)
        announce(folder, port)
        connect(folder, port, database)
        port_in_use(folder) int [0..1]
    }
    class backup["backup.py"] {
        <<module>>
        create(folder, port, label) Path
        restore(folder, port, file, backup_code)
        due(folder) bool
        late(folder) bool
        copy_to(folder, target)
        forget(folder, ids)
        clean(folder)
    }
    class identity["identity.py"] {
        <<module>>
        create_certificate(path)
        server_code(folder) str
        addresses() str [*]
    }
    class BackupProblem {
        message in French, for the administrator
    }
    main ..> server
    main ..> menu
    main ..> database
    main ..> backup
    main ..> identity
    server ..> backup
    server ..> database
    server ..> identity
    menu ..> backup
    menu ..> identity
    menu ..> BackupProblem
    backup ..> database
    backup ..> identity
    backup ..> BackupProblem : creates
    identity ..> database
```

- **`run`** serves until it is stopped; the **menu** is another start of the same program, which speaks to the same database.
- **`identity`** makes the certificate, and the short code by which each computer recognises this server.
- **`forget`** removes a deleted exam from the backups too. `serve` adds it to the `after_deletion` list of [`exams`](backend-exams.md).
- `menu.py` shows seven of its actions here; it has others for PINs, roles, closing an account and release notes.

## What happens when the hospital server starts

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

## Not shown

Every class of the package is drawn: there is one. The answers it gives are views of [`api`](backend-api.md). Its arrows to the other packages are in the [overview](overview.md).
