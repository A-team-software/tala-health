# What happens in the app when a chest CT scan is given?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `client/lib/features/chest`, `client/lib/features/breast`

The app first asks whether the chest model is installed. Then the analysis starts as soon as the scan is given, without another button.

## Step by step

```mermaid
sequenceDiagram
    participant h as : HomeScreen
    participant c as chest : ChestController
    participant p as picked_files.dart
    participant a as api : TalaApi
    h->>c: load()
    c->>a: chestInstalled()
    a-->>c: yes or no
    Note over h: ChestImport is shown only if<br/>yes
    h->>c: analyse(picked)
    c->>p: readPickedFiles(picked, max, maxBytes)
    c->>a: analyzeChest(files)
    alt it worked
        a-->>c: ChestAnalysis
    else
        a-->>c: TalaApiException, its reasons grouped
    end
    c-)h: changed: the result or the message
```

**The classes:** [`chest`](../../class/app/chest.md)
