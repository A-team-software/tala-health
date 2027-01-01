# What happens when an administrator deletes an exam?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `backend/src/tala/exams`, `backend/src/tala/accounts`, `backend/src/tala/updates/before_update.py`

On a computer used alone, or on the hospital server.

## Step by step

```mermaid
sequenceDiagram
    participant caller
    participant s as service.py
    participant e as Exam
    participant f as Forgotten
    participant hook as after_deletion
    participant log as accounts : Event
    caller->>s: delete(exam_id, by)
    s->>e: delete
    s->>f: keep its reference
    loop each function in the list
        s->>hook: these exams are gone
    end
    opt on a computer
        s->>s: delete it from the copies made before updates
    end
    s->>log: EXAM_DELETED, without the patient
```

When it is the hospital server, the computers where someone is signed in read its `Forgotten` list every minute and delete their copy.

**The classes:** [`exams`](../../class/server/exams.md)
