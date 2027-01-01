# The diagrams of TALA Health

They show the code as it is on `master`, so that everyone can follow it and use the same words. To change how something works, change a diagram or say it in words: the `uml` agent then says what differs from the code. How they are made:
[agent-workflow.md](../agent-workflow.md#the-diagrams-and-the-design).

## The map of the codebase

Start with the [overview](overview.md): which parts exist, and which one uses which. Then one page for each part. Every class of the server and of the app is drawn on its page, or named there under "Not shown", except the database migrations, which only change the tables from one version to the next. The Next.js app of TALA Central (`central/`) is not in this map.

**The server** (`backend/src/tala`), from the top to the bottom:

| Page | The question it answers |
|---|---|
| [`desktop`](backend-desktop.md) | How does the server inside the app start and stop? |
| [`hospital_server`](backend-hospital-server.md) | What is the hospital server made of? |
| [`api`](backend-api.md) | How does the server answer the app? |
| [`hospital_link`](backend-hospital-link.md) | How does a computer work with its hospital server? |
| [`exams`](backend-exams.md) | What is kept of an exam, and who can change it? |
| [`central`](backend-central.md) | What does a hospital keep for TALA Central, and when does it leave? |
| [`updates`](backend-updates.md) | How does a new version reach a computer? |
| [`accounts`](backend-accounts.md) | Who can sign in, and what is written about it? |
| [`breast`](backend-breast.md) | How do mammograms become an answer for each breast? |
| [`chest`](backend-chest.md) | How does a chest CT scan become a risk of lung cancer? |
| [`shared`](backend-shared.md) | What does every part of the server share? |

**The app** (`client/lib`):

| Page | The question it answers |
|---|---|
| [`main.dart` and `core`](app-core.md) | How does the app start, and how does it find its server? |
| [`features/account`](app-account.md) | How does the app handle logins and accounts? |
| [`features/breast`](app-breast.md) | How does the app go from the images to the result on the screen? |
| [`features/chest`](app-chest.md) | How does the app show a chest CT scan? |
| [`features/history`](app-history.md) | How does the app show past exams? |
| [`features/central`](app-central.md) | What does the app show about TALA Central, and how does a doctor give an opinion? |
| [`features/updates`](app-updates.md) | How does the app offer a new version? |
| [`features/release_notes`](app-release-notes.md) | How does the app show what each version brought? |

## How to read a class diagram

- **A box** is a class: a kind of thing the program handles. First what it knows, then what it can do, with `()`.
- **«module»** is a file of functions, without a class. **«interface»** is a promise: what something must be able to do, whoever does it. **«enumeration»** is a closed list of values. **«dataclass, readOnly»** is a group of values that never changes once
  made. **«widget»** is a piece of the screen. **«library»** comes from outside the project.
- **A full arrow** means "holds": the name at its end says as what, and the number how many. `1` is always one, `0..1` is one or none, `*` is any number, `1..*` is at least one.
- **A dashed arrow** means "uses", without keeping it.
- **A full line with a hollow triangle** means "is a kind of". **A dashed one with a hollow triangle** means "keeps the promise of".
- **A full line with a filled diamond** means "belongs to": deleted with its owner.
- A name such as `breast : TalaApi` is a class drawn on the page of another part.
- **A detail that is missing proves nothing**: only what helps to understand is drawn.

## Glossary

The word of the code, explained. Some words have several meanings in the code: each one has its line.

| Word | In plain words | In the code |
|---|---|---|
| Access log | Who did what, and when. Never the name of a patient | `accounts`: `Event`; app: `LogEntry` |
| Adapter | The part that really does what an interface promises | `MammoClipDetector`, `MammoFmDecoder`, `DicomSliceReader`, `SybilRiskModel` |
| Alert threshold | The score above which a breast is suspicious. Measured by the evaluation, never typed by hand | `AlertPolicy.threshold` |
| App | The program that the clinician sees | `client/lib` |
| Central, the package | The hospital's side: what waits to be sent, and the licence | `backend/src/tala/central` |
| TALA Central | The team's server for all hospitals. Outside this map | `central/` |
| Controller | The state of a screen: what is given, what is running, the result or the error | `AnalysisController`, `ChestController` |
| Demo case | A public exam whose biopsy is known | `DemoCase` |
| Evaluation | How well the model did when it was measured, shown with each result | `PerformanceSummary` in `breast`; `Evaluation` in `api`, `updates` and the app; `ModelEvaluation` in the app's updates |
| Exam, in the history | One analysis that was kept, without its images | `exams`: `Exam`; app: `ExamSummary`, `StoredExam` |
| Exam, in the queue | The images that wait to be analysed | `api`: `queue.py` |
| Findings | What the model sees on one image | `breast`: `Findings` |
| Forgotten | The reference of a deleted exam, kept so that it is deleted everywhere | `exams`: `Forgotten` |
| Hospital server | One computer that holds the accounts and the history of a hospital | `hospital_server`; its address in the app: `HospitalServer` |
| Licence | The hospital's right to use TALA Health, with an end date | `Licence`, in `central` and in the app |
| Login | Being signed in on this computer | `accounts`: `Session`; app: `Session`. On the hospital server at the same time: `Logins` |
| Manifest | The signed text that announces a new version | `updates`: `Manifest` |
| Model | The AI that reads the images. It has its own versions | `Models`, `CancerDetector`, `RiskModel` |
| Opinion | Whether the doctor agrees with a result, and what they know | `Opinion`, `Feedback` in `api`; `Opinion`, `FeedbackCard` in the app; "feedback" in `Outgoing` |
| Outcome, of an analysis | What TALA concludes for a breast: suspicious, no sign, or incomplete | `Outcome` in `breast` and in the app |
| Outcome, confirmed | What the breast turned out to be, known later, in a study | `Exam.outcome`; the view `Outcome` in `api`; `OutcomeCard` in the app |
| Patient | Who the exam is about | `PatientDetails` in `breast` and in the app, `Patient` in `chest`, `Patient` and `PatientOut` in `api` |
| Queue | The line where exams wait for the worker, in memory only | `api`: `queue.py`, with Redis |
| Server | The program that answers the app. In most places, the one inside the app, on the same computer | `backend/src/tala`, started by `desktop` or `hospital_server` |
| Settings | Three things: the server that the app uses; where the model is; the configuration of Django | `ServerSettings` in the app; `Settings` in `shared`; `api/settings.py` |
| Slot | The place of one view on the breast screen | `SlotImage`, `ViewSlots` |
| Study, at a hospital | A period during which every exam gets its confirmed outcome | `Link.study`, `Exam.study`; app: `StudySummary` |
| Study, of the evaluation | The public images on which the model was measured | `StudyCalibration`, `cancer_rate_in_study` |
| Use case | One thing that the program does for someone, from start to end | `AnalyzeMammograms`, `RunDemoCase`, `AssessChestScan` |
| Verdict | The decision for one breast | `BreastVerdict` in `breast`. In the app, `BreastVerdict` is the box that shows it, and `BreastResult` the decision |
| View, of a breast | One of the two ways to take the image: CC or MLO | `breast`: `View`; with the side: `ViewLabel` |
| View, of the server | The class that answers one address | `api`: `Login`, `Analyses`, and the others |
| Worker | The process that holds the model and analyses the exams of the queue | `desktop`: `worker.py` |
