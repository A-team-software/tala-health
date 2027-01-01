# How does the app start, and how does it find its server?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `client/lib/main.dart`, `client/lib/core`

The app always needs a server to talk to. There are three choices, kept by **`ServerSettings`**: the server inside the app (the usual one), the same one connected to a hospital server, or a server at another address. **`TalaApp`** looks at this
choice and at who is signed in, and shows the right screen.

The classes that are a kind of `ChangeNotifier` tell the screens when they change; the screens are then drawn again.

## The parts

```mermaid
classDiagram
    class ChangeNotifier {
        <<library>>
    }
    class TalaApp {
        <<widget>>
    }
    class ServerSettings {
        url: String
        useLocal: bool
        activeUrl: String [0..1]
        load(local) ServerSettings
        setLocal()
        setHospitalServer(server)
        setUrl(input)
    }
    class LocalServer {
        url: String [0..1]
        failure: String [0..1]
        setupNeeded: bool
        find() LocalServer [0..1]
        start()
        stop()
    }
    class DevelopmentServer {
        address: String
    }
    class HospitalServer {
        address: String
        code: String
        parse(address, code) HospitalServer
        problem() String [0..1]
    }
    class Session["account : Session"]
    ChangeNotifier <|-- ServerSettings
    ChangeNotifier <|-- LocalServer
    LocalServer <|-- DevelopmentServer
    TalaApp --> "1" ServerSettings : settings
    TalaApp --> "1" Session : session
    ServerSettings --> "0..1" LocalServer : local
    ServerSettings --> "0..1" HospitalServer : hospitalServer
    LocalServer --> "0..1" HospitalServer : hospitalServer
```

- **`LocalServer`** starts the program described in [`desktop`](backend-desktop.md), and learns its address when it is ready. `DevelopmentServer` replaces it for developers.
- **`HospitalServer`** is an address and a code. `problem()` says what is wrong with them, before they are kept.

## The look and the words

```mermaid
classDiagram
    class theme["theme.dart"] {
        <<module>>
        buildTheme(brightness) ThemeData
        heading(size) TextStyle
    }
    class TalaColors {
        light: TalaColors
        dark: TalaColors
        accent: Color
        alert: Color
    }
    class TalaTheme {
        <<extension>>
        tala: TalaColors
    }
    class TalaLogo {
        <<widget>>
        size: double
    }
    class TalaMark {
        <<widget>>
        size: double
    }
    class wording["wording.dart"] {
        <<module>>
        riskIn100(p) String
        strength(score, threshold) String
        outcomeName(outcome) String
        frenchDate(iso) String
    }
    theme ..> TalaColors
    TalaTheme ..> TalaColors
    TalaLogo ..> TalaMark : creates
    TalaLogo ..> TalaTheme
    TalaMark ..> TalaTheme
```

`wording.dart` holds the sentences used in several places, so that the same thing is always said in the same way.

## What happens when the app opens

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

## Not shown

Classes left out: `_TalaAppState` (the changing part of `TalaApp`), `_MarkPainter` (draws the logo).
