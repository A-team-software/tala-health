# How does the app show what each version brought?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `client/lib/features/release_notes`

The notes of every version are files inside the app, so they can be read without internet. They are read, sorted from the newest, and shown in a dialog.

## The parts

```mermaid
classDiagram
    class ReleaseNotes {
        version: String
        text: String
        load(bundle) ReleaseNotes [*]
    }
    class NoteLine {
        spans: text and bold [*]
        number: String
        parse(text: String) NoteLine [*]
    }
    class LineKind {
        <<enumeration>>
        title
        date
        heading
        bullet
        step
        text
    }
    class release_notes["release_notes.dart"] {
        <<module>>
        installedVersion: String
        compareVersions(a, b) int
    }
    class release_notes_dialog["release_notes_dialog.dart"] {
        <<module>>
        showReleaseNotes(context, installed, coming, bundle)
    }
    NoteLine --> "1" LineKind : kind
    ReleaseNotes ..> release_notes
    release_notes_dialog ..> ReleaseNotes
    release_notes_dialog ..> NoteLine
```

## No scenario

There is none worth following: one function opens one dialog, which reads files of the app and shows them. The server is not asked. The card of a new version gives the notes of the version that is coming, which are not in the app yet.

## Not shown

Classes left out: `_ReleaseNotesDialog` (the dialog), `_Line` (one line of it).
