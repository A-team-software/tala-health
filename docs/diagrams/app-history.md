# How does the app show past exams?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `client/lib/features/history`

The history is a list that can be searched, and a screen for one exam. The result shown is the one that was given on that day: nothing here can change it. A doctor can complete the patient's details and, for an exam of a study, say what each
breast turned out to be. Only an administrator can delete.

## The parts

```mermaid
classDiagram
    class HistoryScreen {
        <<widget>>
    }
    class ExamScreen {
        <<widget>>
        id: String
    }
    class OutcomeCard {
        <<widget>>
    }
    class patient_dialog["patient_dialog.dart"] {
        <<module>>
        showPatientDialog(exam, current) PatientDetails [0..1]
    }
    class ExamPage {
        next: int [0..1]
        onlyHere: String [0..1]
    }
    class ExamSummary {
        id: String
        reference: String
        at: String
        analysedBy: String
        outcomes: side and outcome [*]
        study: String
        confirmed: map
        outcomeMissing: bool
    }
    class StudySummary {
        name: String
        exams: int
        missing: int
        excluded: int
    }
    class StoredExam {
        model: String
        modelVersion: String
    }
    class StoredView {
        view: String
        cancer: double
    }
    class Session["account : Session"]
    class BreastResult["breast : BreastResult"]
    class PatientDetails["breast : PatientDetails"]
    HistoryScreen --> "1" Session : session
    HistoryScreen --> "*" ExamSummary : exams
    HistoryScreen --> "0..1" StudySummary : study
    HistoryScreen ..> ExamScreen : creates
    ExamScreen --> "1" Session : session
    ExamScreen --> "0..1" StoredExam : exam
    ExamScreen ..> OutcomeCard : creates
    ExamScreen ..> patient_dialog
    OutcomeCard --> "1" ExamSummary : exam
    ExamPage --> "*" ExamSummary : exams
    ExamPage --> "0..1" StudySummary : study
    ExamSummary --> "1" PatientDetails : patient
    StoredExam --> "1" ExamSummary : summary
    StoredExam --> "*" BreastResult : breasts
    StoredExam --> "*" StoredView : views
```

- `onlyHere` has a message when the hospital server does not answer: only the exams of this computer are then shown.
- `StoredView` has scores but no picture: images are never kept.
- `OutcomeCard` appears only for an exam of a study.

## What happens when a doctor finds an exam and names the patient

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

## Not shown

Classes left out:

- Pieces of the screens: `_StudyBanner`, `_Row`, `_ReasonDialog` (why an exam is left out of a study), `_PatientDialog`.
- The changing part of each widget: `_HistoryScreenState`, `_ExamScreenState`, `_OutcomeCardState`, `_ReasonDialogState`, `_PatientDialogState`.

The fields drawn for `HistoryScreen` and `ExamScreen` that change are kept in those last classes. `StoredExam` also has the files that could not be read and the evaluation of the model.
