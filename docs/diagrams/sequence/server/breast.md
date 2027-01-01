# What happens when up to four images are analysed?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/breast`

The files are read first. Anything that is missing or contradictory is said before the slow part, the AI model.

## Step by step

```mermaid
sequenceDiagram
    participant caller
    participant a as : AnalyzeMammograms
    participant d as decoder : MammogramDecoder
    participant m as detector : CancerDetector
    participant p as policy : AlertPolicy
    caller->>a: execute(uploads, labels)
    loop each file
        a->>d: decode(name, data)
        alt it cannot be read
            Note over a: kept aside with the reason,<br/>and the others go on
        end
    end
    alt two different patients
        a-->>caller: MixedPatients
    else an image does not say its breast or view
        a-->>caller: LabelsNeeded, before the slow part
    else
        loop each mammogram, one at a time
            a->>m: assess(mammogram)
            m-->>a: findings
        end
        a->>p: verdicts(assessments)
        p-->>a: a verdict for each breast
        a-->>caller: AnalysisReport
    end
```

Too many images are refused before anything else. The same image given twice is kept aside, like a file that cannot be read. If no image is left, the answer is `NothingToAnalyse`.

**The classes:** [`breast`](../../class/server/breast.md)
