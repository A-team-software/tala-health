# What happens when a doctor finds an exam and names the patient?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `client/lib/features/history`, `client/lib/features/breast/data/tala_api.dart`

The list comes from the server at each search: after a change, the app asks for it again.

## Step by step

```mermaid
sequenceDiagram
    participant h as : HistoryScreen
    participant e as : ExamScreen
    participant d as patient_dialog.dart
    participant a as api : TalaApi
    h->>a: exams(words)
    a-->>h: ExamPage
    h->>e: open this exam
    e->>a: openExam(id)
    a-->>e: StoredExam
    e->>d: showPatientDialog(...)
    d->>a: setPatient(exam, patient)
    a-->>d: PatientDetails
    d-->>e: the new details
    e-->>h: something changed
    h->>a: exams(words), again
```

**The classes:** [`history`](../../class/app/history.md)
