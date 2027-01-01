# What happens when the app asks for an analysis?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/api`, `backend/src/tala/desktop/worker.py`, `backend/src/tala/breast/application`

In the installed app, where the server and the worker are two processes.

## Step by step

```mermaid
sequenceDiagram
    participant app
    participant v as : Analyses
    participant q as queue.py
    participant r as Redis
    participant w as worker
    participant uc as : AnalyzeMammograms
    participant other as accounts, exams, central
    app->>v: post(images)
    v->>q: analyse_files(uploads, labels)
    q->>r: the exam, in memory only
    q-)w: a job to do
    w->>r: take the exam
    w->>uc: execute(uploads, labels)
    uc-->>w: report
    w->>r: the finished answer
    alt no answer in 170 seconds, or the queue is stopped
        q-->>v: Unavailable
        v-->>app: try again later
    else a known error
        r-->>q: the answer
        q-->>v: its message, such as "labels needed"
        v-->>app: the same
    else the analysis worked
        r-->>q: the answer
        q-->>v: AnalysisOut
        v->>other: access log, then history, then figures to send
        v-->>app: AnalysisOut
    end
```

If the history cannot keep the exam because its key is lost, the doctor still gets the result, marked as not saved.

**The classes:** [`api`](../../class/server/api.md)
