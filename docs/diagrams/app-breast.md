# How does the app go from the images to the result on the screen?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `client/lib/features/breast`

This is the largest part of the app, and its centre. It has three layers: what the server answers (`domain`), the conversation with the server (`data`), and the screens (`presentation`). It also holds two things that the whole app uses: the
**home screen**, and **`TalaApi`**, the only class that talks to the server.

## What the server answers

```mermaid
classDiagram
    class Analysis {
        model: String
        exam: String [0..1]
        saved: bool
        missingViews: ViewLabel [*]
    }
    class ViewResult {
        name: String
        view: String
        cancer: double
        image: picture
        overlay: picture
    }
    class BreastResult {
        side: String
        score: double
        flagged: bool
    }
    class Outcome {
        <<enumeration>>
        suspicious
        noSign
        incomplete
    }
    class Evaluation {
        threshold: double
        sensitivity: double
        specificity: double
        patients: String
        totalBreasts: int
    }
    class PatientDetails {
        name: String
        number: String
        birthDate: String
        known: bool
    }
    class FileProblem {
        name: String
        problem: String
    }
    class DemoCase {
        id: String
        title: String
    }
    class Truth {
        label: String
        side: String
        isCancer: bool
    }
    Analysis --> "*" ViewResult : views
    Analysis --> "*" BreastResult : breasts
    Analysis --> "*" FileProblem : problems
    Analysis --> "1" Evaluation : evaluation
    Analysis --> "1" PatientDetails : patient
    Analysis --> "0..1" DemoCase : demoCase
    BreastResult --> "1" Outcome : outcome
    DemoCase --> "0..1" Truth : truth
```

These classes mirror the answers of the server ([`api`](backend-api.md), `schemas.py`). The app decides nothing medical: `outcome` comes from the server.

## The images, the conversation and the state of the screen

```mermaid
classDiagram
    class AnalysisController {
        busy: bool
        reading: bool
        notice: String [0..1]
        canAnalyse: bool
        place(picked, into)
        move(from, to)
        remove(slot)
        analyse()
        runDemoCase(id)
        sendFeedback(opinions, shareImages) int
        clear()
    }
    class SlotImage
    class UploadFile {
        name: String
        bytes: bytes
    }
    class InspectedImage {
        side: String
        view: String
        problem: String
        label: ViewLabel [0..1]
        contradicts(slot: ViewLabel) bool
    }
    class ViewLabel {
        <<enumeration>>
        rightCc
        rightMlo
        leftCc
        leftMlo
    }
    class TalaApi {
        baseUrl: String
        login(name, pin) Account
        inspect(files) InspectedImage [*]
        analyze(files, labels) Analysis
        analyzeChest(files) ChestAnalysis
        exams(words, from, missing) ExamPage
        central() CentralState
        update() UpdateState
        onSessionExpired(message)
    }
    class TalaApiException {
        message: String
        files: FileProblem [*]
    }
    class LabelsNeededException
    class ImageToLabel {
        position: int
        side: String
        choices: ViewLabel [*]
    }
    class picked_files["picked_files.dart"] {
        <<module>>
        readPickedFiles(picked, max, maxBytes) UploadFile [*]
    }
    class Analysis
    class CentralState["central : CentralState"]
    AnalysisController --> "1" TalaApi : api
    AnalysisController --> "0..4" SlotImage : slots, one for each ViewLabel
    AnalysisController --> "0..1" Analysis : result
    AnalysisController --> "0..1" TalaApiException : error
    AnalysisController --> "0..1" CentralState : central
    AnalysisController ..> picked_files
    SlotImage --> "1" UploadFile : file
    SlotImage --> "1" InspectedImage : info
    InspectedImage ..> ViewLabel
    TalaApiException <|-- LabelsNeededException
    LabelsNeededException --> "1..*" ImageToLabel : images
    TalaApi ..> TalaApiException : creates
    picked_files ..> UploadFile : creates
```

- **`AnalysisController`** is the state of the breast screen: the four places for the images, the running analysis, its result or its error. It tells the screen when something changes.
- **`TalaApi`** shows 7 of its operations here. It has about 30, for every part of the app: accounts, history, TALA Central, new versions, chest scans.

## The screens

```mermaid
classDiagram
    class HomeScreen {
        <<widget>>
    }
    class SideRail {
        <<widget>>
    }
    class Section {
        <<enumeration>>
        analyse
        history
    }
    class ExamKindPicker {
        <<widget>>
    }
    class ExamKind {
        <<enumeration>>
        breast
        lung
        cervix
        prostate
    }
    class ViewSlots {
        <<widget>>
    }
    class DemoCases {
        <<widget>>
    }
    class AnalysisReport {
        <<widget>>
    }
    class PatientStrip {
        <<widget>>
    }
    class BreastResults {
        <<widget>>
    }
    class BreastVerdict {
        <<widget>>
    }
    class ViewCard {
        <<widget>>
    }
    class ConfidencePanel {
        <<widget>>
    }
    class AnalysisController
    HomeScreen --> "1" AnalysisController : controller
    HomeScreen ..> SideRail : creates
    HomeScreen ..> ExamKindPicker : creates
    HomeScreen ..> ViewSlots : creates
    HomeScreen ..> DemoCases : creates
    HomeScreen ..> AnalysisReport : creates
    SideRail --> "1" Section : section
    ExamKindPicker --> "1" ExamKind : kind
    ViewSlots --> "1" AnalysisController : controller
    DemoCases --> "1" AnalysisController : controller
    AnalysisReport --> "1" AnalysisController : controller
    AnalysisReport ..> PatientStrip : creates
    AnalysisReport ..> BreastResults : creates
    AnalysisReport ..> ViewCard : creates
    AnalysisReport ..> ConfidencePanel : creates
    BreastResults ..> BreastVerdict : creates
```

`HomeScreen` also creates the screens of other parts: the history, the chest scan, the card of a new version and the TALA Central dialog. `BreastVerdict` is the box that says the result for one breast, `ViewCard` shows one image with the zones to look at, and
`ConfidencePanel` says how far to trust the result.

`dialogs.dart` adds two functions: `showHelpDialog`, and `showSettingsDialog`, where the server is chosen.

## What happens when a doctor drops images and asks for the analysis

```mermaid
sequenceDiagram
    actor doctor
    participant v as : ViewSlots
    participant c as : AnalysisController
    participant p as picked_files.dart
    participant a as api : TalaApi
    doctor->>v: drops files
    v->>c: place(picked, into)
    c->>p: readPickedFiles(picked)
    p-->>c: files
    c->>a: inspect(files)
    a-->>c: what each image shows
    Note over c: puts each image in the place<br/>of its view, and says which<br/>ones it could not place
    doctor->>v: analyse
    v->>c: analyse()
    c->>a: analyze(files, labels)
    alt it worked
        a-->>c: Analysis
        Note over c: HomeScreen shows<br/>AnalysisReport
    else
        a-->>c: TalaApiException
        Note over c: HomeScreen shows its message
    end
```

An image in a place that its own file contradicts blocks the analysis until it is moved. Any change of an image removes the result shown, which would no longer match.

## Not shown

Classes left out:

- Pieces of the result: `SectionCard`, `AlertGauge`, `BreastShape`, `_BreastPainter`, `BreastGlyph`, `StudyRate`, `IncompleteExamBanner`, `MissingBreastNotice`, `TruthPanel`, `TechDetails`, `FrequencyBox`.
- Messages and titles: `WarningNotice`, `OfflineNotice`, `ErrorNotice`, `ScreenTitle`, `LegalNotice`, `ComingSoon`.
- Pieces of `ViewSlots`: `_Summary`, `_Slot`, `_Message`, `_Empty`, `_Filled`. Of `SideRail`: `_Item`, `_AccountMenu`.
- The settings dialog: `_SettingsDialog`, `_Mode`.
- The changing part of each widget: `_HomeScreenState`, `_PatientStripState`, `_SettingsDialogState`, `_SlotState`, `_ViewCardState`.
- One `extension on String`, without a name: an empty text counts as none.

Some fields of the answers are left out. `SectionCard`, `BreastResults`, `ConfidencePanel` and the messages are also used by the other parts of the app.
