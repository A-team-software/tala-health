# How does the app show a chest CT scan?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `client/lib/features/chest`

It works like the breast screen, but simpler: there is nothing to arrange, so the scan is analysed as soon as its folder is given. The result is a risk for each of the next six years, with the people on whom the model was made.

## The parts

```mermaid
classDiagram
    class ChestController {
        installed: bool [0..1]
        busy: bool
        load()
        analyse(picked)
        clear()
    }
    class ChestAnalysis {
        patient: String
        studyDate: String
        slices: int
        warnings: String [*]
        population: String
    }
    class YearlyRisk {
        years: int
        risk: double
    }
    class ChestImport {
        <<widget>>
        busy: bool
        onFiles(files)
    }
    class ChestReport {
        <<widget>>
    }
    class TalaApi["breast : TalaApi"]
    class TalaApiException["breast : TalaApiException"]
    class FileProblem["breast : FileProblem"]
    ChestController --> "1" TalaApi : api
    ChestController --> "0..1" ChestAnalysis : result
    ChestController --> "0..1" TalaApiException : error
    ChestAnalysis --> "*" YearlyRisk : risks
    ChestAnalysis --> "*" FileProblem : problems
    ChestReport --> "1" ChestAnalysis : result
```

`installed` has three values: yes, no, or not known yet. `ChestImport` and `ChestReport` do not know the controller: `HomeScreen`, in [`features/breast`](app-breast.md), connects them.

## What happens when a scan is given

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

## Not shown

Classes left out: `_ChestImportState` (the changing part of `ChestImport`), `_Year` (one line of `ChestReport`). The function `groupedByReason`, in `chest_analysis.dart`, says once a reason shared by many files.
