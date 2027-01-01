# How does the app handle logins and accounts?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `client/lib/features/account`

**`Session`** is the centre: it knows who is signed in and holds the connection to the server, `TalaApi`. The screens ask it to sign in or out. The rules (wrong PINs, roles, licences) are in the server, in [`accounts`](backend-accounts.md): the app only shows its answers.

## The parts

```mermaid
classDiagram
    class Session {
        notice: String [0..1]
        signIn(name, pin)
        register(name, pin)
        signOut()
        useServer(url)
    }
    class Account {
        name: String
        warning: String [0..1]
        isAdministrator: bool
    }
    class ManagedAccount {
        id: int
        active: bool
        locked: bool
    }
    class Role {
        <<enumeration>>
        doctor
        administrator
    }
    class LogEntry {
        at: DateTime
        who: String
        action: String
        about: String
        computer: String
    }
    class TalaApi["breast : TalaApi"]
    class LoginScreen {
        <<widget>>
    }
    class RegisterScreen {
        <<widget>>
        first: bool
    }
    class LocalServerScreen {
        <<widget>>
    }
    class ServerSettings["core : ServerSettings"]
    class account_dialogs["account_dialogs.dart"] {
        <<module>>
        showOwnPinDialog(context, api)
        showAccountsDialog(context, api)
        showLogDialog(context, api)
    }
    Session --> "0..1" Account : account
    Session --> "1" TalaApi : api
    Account --> "1" Role : role
    Account <|-- ManagedAccount
    LoginScreen --> "1" Session : session
    LoginScreen --> "1" ServerSettings : settings
    LoginScreen ..> RegisterScreen : creates
    RegisterScreen --> "1" Session : session
    RegisterScreen --> "1" ServerSettings : settings
    LocalServerScreen --> "1" ServerSettings : settings
    account_dialogs ..> TalaApi
    account_dialogs ..> ManagedAccount
```

- `Account` is the person signed in here. `ManagedAccount` is an account as an administrator sees it in the list.
- `LogEntry` is one line of the access log. It has no arrow: only `TalaApi` creates it.
- `LocalServerScreen` is what people see while the server starts, or when it failed.

## What happens when someone signs in

```mermaid
sequenceDiagram
    participant l as : LoginScreen
    participant s as session : Session
    participant a as api : TalaApi
    l->>s: signIn(name, pin)
    s->>a: login(name, pin)
    alt accepted
        a-->>s: account
        s-)l: changed: TalaApp shows the home screen instead
    else refused
        a-->>l: TalaApiException, with the server's message
    end
```

When the server no longer accepts a login, `TalaApi` tells `Session`, which signs the person out and keeps the reason in `notice`.

## Not shown

Classes left out:

- Pieces of the screens: `AccountPage` (their common frame), `NameField`, `PinField`.
- The dialogs: `_FormDialog`, `_PinDialog`, `_NewAccountDialog`, `_Loaded`, `_AccountsDialog`, `_LogDialog`.
- The changing part of each widget: `_LoginScreenState`, `_RegisterScreenState`, `_FormDialogState`, `_PinDialogState`, `_NewAccountDialogState`, `_AccountsDialogState`, `_LogDialogState`.
