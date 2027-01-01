# What happens when a doctor asks for an analysis?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/api`, `backend/src/tala/breast`, `backend/src/tala/accounts`, `backend/src/tala/exams`, `backend/src/tala/central`, `backend/src/tala/hospital_link`, `client/lib/features/breast/data/tala_api.dart`

The mammograms cross the packages in this order, in the installed app.

## Step by step

```mermaid
sequenceDiagram
    participant app as app : TalaApi
    participant api
    participant breast
    participant accounts
    participant exams
    participant central
    app->>api: POST /api/breast/analyses (1 to 4 images)
    api->>breast: analyse, in the worker
    breast-->>api: a verdict for each breast
    api->>accounts: a line in the access log
    api->>exams: keep the result, without the images
    opt connected to a hospital server
        Note over api: hospital_link shares the exam<br/>in the background
    end
    api->>central: the figures, without the patient
    Note over central: kept to be sent later, only if<br/>this hospital is connected
    api-->>app: the result
```

The other sequence pages say what happens inside some of these steps.

**The packages:** [overview](../package/overview.md)
