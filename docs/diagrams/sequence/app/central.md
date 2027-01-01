# What happens when a doctor gives an opinion?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `client/lib/features/central`, `client/lib/features/breast`

The card appears under a result when the hospital is connected to TALA Central.

## Step by step

```mermaid
sequenceDiagram
    actor doctor
    participant f as : FeedbackCard
    participant c as : AnalysisController
    participant a as api : TalaApi
    doctor->>f: agrees or not, for each breast
    f->>c: sendFeedback(opinions, shareImages)
    c->>a: sendFeedback(exam, opinions, files, labels)
    Note over c,a: the files only if the doctor chose to share<br/>them
    a-->>f: how many images will be sent
    Note over f: thanks the doctor, and gives<br/>the reference to withdraw<br/>images
```

`FeedbackCard` does not know the controller: it receives the function `send`. What the server then does is in [`central`](../../class/server/central.md).

**The classes:** [`central`](../../class/app/central.md)
