# What happens when a doctor drops images and asks for the analysis?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `client/lib/features/breast`

There are two steps: the app first asks the server what each image shows, to put it in its place. The analysis starts only when the doctor asks for it.

## Step by step

```mermaid
sequenceDiagram
    actor doctor
    participant v as : ViewSlots
    participant c as : AnalysisController
    participant p as picked_files.dart
    participant a as api : TalaApi
    doctor->>v: drops files
    v->>c: place(picked, into)
    c->>p: readPickedFiles(picked)
    p-->>c: files
    c->>a: inspect(files)
    a-->>c: what each image shows
    Note over c: puts each image in the place<br/>of its view, and says which<br/>ones it could not place
    doctor->>v: analyse
    v->>c: analyse()
    c->>a: analyze(files, labels)
    alt it worked
        a-->>c: Analysis
        Note over c: HomeScreen shows<br/>AnalysisReport
    else
        a-->>c: TalaApiException
        Note over c: HomeScreen shows its message
    end
```

An image in a place that its own file contradicts blocks the analysis until it is moved. Any change of an image removes the result shown, which would no longer match.

**The classes:** [`breast`](../../class/app/breast.md)
