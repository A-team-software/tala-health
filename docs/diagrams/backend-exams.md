# What is kept of an exam, and who can change it?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `backend/src/tala/exams`

Each analysis of mammograms is kept as one **exam**: its result, never its images. The result never changes. Only the patient's details may be completed, and the confirmed outcome when the exam is part of a study. What could name the patient is
encrypted.

## The parts

```mermaid
classDiagram
    class Exam {
        id: str
        at: date and time
        analysed_by: str
        model: str
        model_version: str
        threshold: float
        summary: dict [*]
        sealed_result: bytes, encrypted
        sealed_patient: bytes, encrypted
        on_server: bool
        study: str
        outcome: dict
        save() only once
    }
    class Forgotten {
        exam: str, unique
        at: date and time
        server_id: int [0..1]
    }
    class Box {
        seal(content) bytes
        open(sealed: bytes) content
    }
    class Found {
        <<dataclass, readOnly>>
        exams: dict [*]
        next: int [0..1]
    }
    class protection["protection.py"] {
        <<module>>
        box(key_file, may_create, machine) Box
        read_key(key_file: Path) bytes
        write_key(key_file, key, machine)
    }
    class service["service.py"] {
        <<module>>
        save(exam_id, analysis, by, computer)
        search(text, start, waiting_only, outcome_missing) Found
        open_exam(exam_id, by, computer) dict
        set_patient(exam_id, patient, by, computer) dict
        set_outcome(exam_id, given, by, computer) dict
        delete(exam_id, by, computer)
        delete_before(day, by, computer) int
        waiting() dict [*]
        received(items, computer)
        follow(deleted)
        after_deletion: function [*]
    }
    service ..> Exam
    service ..> Forgotten
    service ..> Found : creates
    service ..> protection
    protection ..> Box : creates
```

- **`Exam`** and **`Forgotten`** are not linked: when an exam is deleted, only its reference stays in `Forgotten`, so that it is deleted everywhere and never comes back.
- **`Box`** encrypts and decrypts. If its key is lost, analyses still work but are not kept.
- **`after_deletion`** is a list of functions to call once exams are deleted. The hospital server adds its own, to clean its backups, without `exams` knowing it.
- `waiting`, `received` and `follow` are for the sharing between a computer and its hospital server.

## What happens when an administrator deletes an exam

On a computer used alone, or on the hospital server.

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

## Not shown

Classes left out: `HistoryUnavailable`, `UnknownExam`, `OutcomeRefused` and `ResultsNeverChange` (errors), `Meta` (`Exam.Meta`: newest first), `_Blob` (how Windows protects the key), `ExamsConfig` (Django's registration of the package).

Also left out: who confirmed the outcome and when, the computer, and the version of the app, kept in `Exam`. Chest CT scans are not in the history. A confirmed outcome is also prepared for TALA Central, without the patient.
