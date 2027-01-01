# How does the server answer the app?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `backend/src/tala/api`

`api` is the door of the server. Each address the app can ask has one **view**, a class that reads the request, calls the package that knows the answer, and gives it back. Two lists say which addresses exist: `urls.py` for a computer, and
`hospital_server_urls.py` for the hospital server, which has no analysis.

In the first four diagrams, every view is a kind of `APIView`, from the library Django REST framework. An operation has the name of the request: `get` reads, `post` creates or starts, `patch` and `put` change, `delete` removes.

## The views about people

```mermaid
classDiagram
    class APIView {
        <<library>>
    }
    class Health {
        get()
    }
    class Login {
        post()
    }
    class Register {
        post()
    }
    class Logout {
        post()
    }
    class OwnPin {
        post()
    }
    class AdministratorView {
        answer(request, here) Response
    }
    class Accounts {
        get()
        post()
    }
    class AccountDetail {
        patch(account_id)
    }
    class Events {
        get()
    }
    class BearerAuthentication {
        authenticate(request) Account and Session
    }
    class IsAdministrator {
        has_permission(request, view) bool
    }
    class LoginThrottle {
        rate = 10 each minute
    }
    APIView <|-- Health
    APIView <|-- Login
    APIView <|-- Register
    APIView <|-- Logout
    APIView <|-- OwnPin
    APIView <|-- AdministratorView
    AdministratorView <|-- Accounts
    AdministratorView <|-- AccountDetail
    AdministratorView <|-- Events
    AdministratorView ..> IsAdministrator
    Login ..> LoginThrottle
    Register ..> LoginThrottle
```

`BearerAuthentication` checks who is asking, for every view except `Health`, `Login` and `Register`. `AdministratorView` does one more thing for its three children: on a computer connected to a hospital server, it passes the request on to that server.

## The views about analyses

```mermaid
classDiagram
    class Analyses {
        post()
    }
    class Views {
        post()
    }
    class DemoCases {
        get()
    }
    class DemoCaseAnalyses {
        post(case_id)
    }
    class Chest {
        get()
    }
    class ChestAnalyses {
        post()
    }
    class uploads["uploads.py"] {
        <<module>>
        read_uploads(request) name and bytes [*]
        read_labels(request) ViewLabel [*]
        refuse_too_large(request)
    }
    Analyses ..> uploads
    Views ..> uploads
    ChestAnalyses ..> uploads
```

`Analyses` analyses, `Views` only says what each image shows before the analysis. `Chest` says whether scans can be analysed here.

## The views about the history

```mermaid
classDiagram
    class Exams {
        get()
    }
    class ExamDetail {
        get(exam_id)
        patch(exam_id)
        delete(exam_id)
    }
    class Outcome {
        put(exam_id)
    }
    class Deletion {
        post()
    }
    class Incoming {
        <<hospital server only>>
        post()
    }
    class Deleted {
        <<hospital server only>>
        get()
    }
    class IsAdministrator
    Deletion ..> IsAdministrator
    ExamDetail ..> IsAdministrator : to delete
```

The list (`Exams`), one exam (`ExamDetail`), its confirmed outcome in a study (`Outcome`), and deleting all those before a date (`Deletion`). `Incoming`
and `Deleted` are how the computers and their hospital server share it.

## The views about TALA Central and new versions

```mermaid
classDiagram
    class Central {
        get()
        post()
        patch()
        delete()
    }
    class CentralItems {
        <<hospital server only>>
        post()
    }
    class Feedback {
        post()
    }
    class Updates {
        get()
    }
    class Approval {
        post()
    }
    class Preparation {
        post()
    }
    class Installer {
        post()
    }
    class UpdatePiece {
        <<hospital server only>>
        get()
    }
    class update_views["update_views.py"] {
        <<module>>
        refuse_during_a_study()
    }
    class uploads["uploads.py"] {
        <<module>>
    }
    class IsAdministrator
    Central ..> IsAdministrator : to change
    Approval ..> IsAdministrator
    Approval ..> update_views
    Feedback ..> uploads
```

`Feedback` is the doctor's opinion on a result. A new model cannot be allowed while a study is open: its figures must come from one model.

## Behind the views

```mermaid
classDiagram
    class container["container.py"] {
        <<module>>
        use_cases() UseCases
        chest() AssessChestScan
        build_use_cases(settings) UseCases
        inspect_images(uploads) Inspection [*]
        prepare_images(uploads, labels) dict [*]
        chest_is_installed(settings) bool
    }
    class UseCases {
        <<dataclass, readOnly>>
    }
    class AnalyzeMammograms["breast : AnalyzeMammograms"]
    class RunDemoCase["breast : RunDemoCase"]
    class AssessChestScan["chest : AssessChestScan"]
    class queue["queue.py"] {
        <<module>>
        analyse_files(uploads, labels) status and body
        assess_chest_scan(uploads) status and body
        prepare_images(uploads, labels) status and body
        analyse_demo_case(case_id) status and body
        analyse(job) in the worker
        assess_chest(job) in the worker
    }
    class presenters["presenters.py"] {
        <<module>>
        analysis(report) AnalysisOut
        chest_analysis(report) ChestAnalysisOut
        inspection(i) InspectedImage
        login(account, token, warning) LoginOut
    }
    class errors["errors.py"] {
        <<module>>
        answer(exc) status and body
        handle(exc, context) Response
    }
    UseCases --> "1" AnalyzeMammograms : analyze
    UseCases --> "1" RunDemoCase : demo_cases
    container ..> UseCases : creates
    container ..> AssessChestScan : creates
    queue ..> container
    queue ..> presenters
    queue ..> errors
    errors ..> presenters
```

- **`container`** is the only place that knows which AI model and which file reader are used: it puts them into the use cases.
- **`queue`** hands an exam to the worker, another process that holds the model, and waits for its answer. Without a queue, as with `make run`, the view analyses by itself.
- **`presenters`** turns results into what the app receives; **`errors`** turns each known error into a message in French.

Two more modules have no class: `settings.py` (the configuration of Django) and `asgi.py` (where the web server starts).

## What the app receives for an analysis

```mermaid
classDiagram
    class AnalysisOut {
        exam: str
        saved: bool
        model: str
    }
    class PatientOut {
        name: str
        number: str
        birth_date: str
    }
    class ViewResult {
        name: str
        view: str
        cancer: float
        image: picture
        overlay: picture
    }
    class BreastResult {
        side: str
        score: float
        flagged: bool
        outcome: str
    }
    class Problem {
        name: str
        problem: str
    }
    class Evaluation {
        threshold: float
        sensitivity: float
        specificity: float
        patients: str
    }
    class DemoCaseOut {
        id: str
        title: str
    }
    class Truth {
        label: str
        side: str
        age: int
    }
    class ChestAnalysisOut {
        slices: int
        warnings: str [*]
        population: str
    }
    class ChestPatient {
        name: str
        number: str
    }
    class RiskInYears {
        years: int
        risk: float
    }
    AnalysisOut --> "0..1" PatientOut : patient
    AnalysisOut --> "1..*" ViewResult : results
    AnalysisOut --> "1..*" BreastResult : breasts
    AnalysisOut --> "*" Problem : problems
    AnalysisOut --> "1" Evaluation : evaluation
    AnalysisOut --> "0..1" DemoCaseResult : case
    DemoCaseOut <|-- DemoCaseResult
    DemoCaseResult --> "1" Truth : truth
    ChestAnalysisOut --> "0..1" ChestPatient : patient
    ChestAnalysisOut --> "1..*" RiskInYears : risks, ordered
    ChestAnalysisOut --> "*" Problem : problems
```

These are the shapes of the answers, in `schemas.py`. The app has its own classes for the same things, in [`features/breast`](app-breast.md): both must change together. There are also shapes for the login and the images to name:

```mermaid
classDiagram
    class LoginOut {
        token: str
    }
    class SignedIn {
        name: str
        role: str
        warning: str [0..1]
    }
    class AccountOut {
        id: int
        active: bool
        locked: bool
    }
    class EventOut {
        at: str
        action: str
        who: str
        about: str
    }
    class InspectedImage {
        name: str
        side: str
        view: str
        problem: str
    }
    class ImageToLabel {
        position: int
        name: str
        side: str
    }
    LoginOut --> "1" SignedIn : account
    SignedIn <|-- AccountOut
```

## What happens when the app asks for an analysis

In the installed app, where the server and the worker are two processes.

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

## Not shown

Classes left out, each in a few lines:

- What a request must contain: `Credentials`, `PinChange`, `NewAccount`, `AccountChange`, `Connection`, `Choice`, `Item`, `Opinion`, `Patient`, `Before`, `Sent`.
- Errors: `TooLarge`, `Unavailable`.

The arrows from the views to `accounts`, `exams`, `central`, `updates` and `hospital_link` are in the [overview](overview.md). Some fields of the answers are left out.
