# What happens in the app when someone signs in?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `client/lib/features/account`, `client/lib/main.dart`, `client/lib/features/breast/data/tala_api.dart`

The screen asks `Session`, which asks the server. The screens then change by themselves.

## Step by step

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

**The classes:** [`account`](../../class/app/account.md)
