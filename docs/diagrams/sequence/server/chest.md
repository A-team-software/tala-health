# What happens when a chest CT scan is analysed?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/chest`

A scan is hundreds of images, the *slices*. They are read one by one, then put together: if they do not make one complete scan, the model is not used and the person is told why.

## Step by step

```mermaid
sequenceDiagram
    participant caller
    participant a as : AssessChestScan
    participant r as reader : SliceReader
    participant s as ChestScan
    participant m as model : RiskModel
    caller->>a: execute(uploads)
    loop each file
        a->>r: read(name, data)
        alt not a slice
            Note over a: kept aside with the reason
        end
    end
    a->>s: from_slices(slices)
    alt not one complete scan
        s-->>a: UnsuitableScan
        a-->>caller: UnsuitableScan, with the files kept aside
    else
        s-->>a: scan
        a->>m: assess(scan), one at a time
        m-->>a: risk
        a-->>caller: ChestReport
    end
```

**The classes:** [`chest`](../../class/server/chest.md)
