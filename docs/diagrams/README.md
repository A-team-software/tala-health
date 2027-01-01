# The diagrams of TALA Health

They show the code as it is on `master`, so that everyone can follow it and use the same words. To change how something works, change a diagram or say it in words: the `uml` agent then says what differs from the code. How they are made:
[agent-workflow.md](../development/agent-workflow.md#the-diagrams-and-the-design).

## The map of the codebase

Each folder is one kind of diagram. Start with the [overview](package/overview.md), then open the class page of a part. It links to what happens in that part, and back.

Every class of the server and of the app is drawn on its class page, or named there under "Not shown", except the database migrations, which only change the tables from one version to the next. The Next.js app of TALA Central (`central/`) is not in this map.

### Packages: which part uses which

| Page | The question it answers |
|---|---|
| [Overview](package/overview.md) | What are the parts of the code, and which one uses which? |

### Classes: what each part is made of

**The server** (`backend/src/tala`), from the top to the bottom:

| Page | The question it answers |
|---|---|
| [`desktop`](class/server/desktop.md) | How does the server inside the app start and stop? |
| [`hospital_server`](class/server/hospital-server.md) | What is the hospital server made of? |
| [`api`](class/server/api.md) | How does the server answer the app? |
| [`hospital_link`](class/server/hospital-link.md) | How does a computer work with its hospital server? |
| [`exams`](class/server/exams.md) | What is kept of an exam, and who can change it? |
| [`central`](class/server/central.md) | What does a hospital keep for TALA Central, and when does it leave? |
| [`updates`](class/server/updates.md) | How does a new version reach a computer? |
| [`accounts`](class/server/accounts.md) | Who can sign in, and what is written about it? |
| [`breast`](class/server/breast.md) | How do mammograms become an answer for each breast? |
| [`chest`](class/server/chest.md) | How does a chest CT scan become a risk of lung cancer? |
| [`shared`](class/server/shared.md) | What does every part of the server share? |

**The app** (`client/lib`):

| Page | The question it answers |
|---|---|
| [`main.dart` and `core`](class/app/core.md) | How does the app start, and how does it find its server? |
| [`features/account`](class/app/account.md) | How does the app handle logins and accounts? |
| [`features/breast`](class/app/breast.md) | How does the app go from the images to the result on the screen? |
| [`features/chest`](class/app/chest.md) | How does the app show a chest CT scan? |
| [`features/history`](class/app/history.md) | How does the app show past exams? |
| [`features/central`](class/app/central.md) | What does the app show about TALA Central, and how does a doctor give an opinion? |
| [`features/updates`](class/app/updates.md) | How does the app offer a new version? |
| [`features/release_notes`](class/app/release-notes.md) | How does the app show what each version brought? |

### Sequences: what happens, step by step

**Across several parts:**

| Page | The question it answers |
|---|---|
| [An analysis](sequence/analysis.md) | What happens when a doctor asks for an analysis? |

**In the server:**

| Page | The question it answers |
|---|---|
| [`desktop`](sequence/server/desktop.md) | What happens when the server inside the app starts? |
| [`hospital_server`](sequence/server/hospital-server.md) | What happens when the hospital server starts? |
| [`api`](sequence/server/api.md) | What happens when the app asks for an analysis? |
| [`hospital_link`](sequence/server/hospital-link.md) | What happens when someone signs in on a connected computer? |
| [`exams`](sequence/server/exams.md) | What happens when an administrator deletes an exam? |
| [`central`](sequence/server/central.md) | What happens when the figures of an analysis are sent to TALA Central? |
| [`updates`](sequence/server/updates.md) | What happens when an administrator allows a new version of the app? |
| [`accounts`](sequence/server/accounts.md) | What happens when someone signs in? |
| [`breast`](sequence/server/breast.md) | What happens when up to four images are analysed? |
| [`chest`](sequence/server/chest.md) | What happens when a chest CT scan is analysed? |
| [`shared`](sequence/server/shared.md) | What happens when there is something to send at once? |

**In the app** (`features/release_notes` has none: its class page says why):

| Page | The question it answers |
|---|---|
| [`main.dart` and `core`](sequence/app/core.md) | What happens when the app opens? |
| [`features/account`](sequence/app/account.md) | What happens in the app when someone signs in? |
| [`features/breast`](sequence/app/breast.md) | What happens when a doctor drops images and asks for the analysis? |
| [`features/chest`](sequence/app/chest.md) | What happens in the app when a chest CT scan is given? |
| [`features/history`](sequence/app/history.md) | What happens when a doctor finds an exam and names the patient? |
| [`features/central`](sequence/app/central.md) | What happens when a doctor gives an opinion? |
| [`features/updates`](sequence/app/updates.md) | What happens when a new version of the app is installed? |

### States: the life of one thing

| Page | The question it answers |
|---|---|
| [A model](state/model.md) | How does a new model come into use on a computer? |

## How to read a package diagram

- **A box** is a part of the code. A larger box around others holds them.
- **An arrow** goes from the part that uses to the part that is used.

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

## How to read a sequence diagram

- **Each column** is one that takes part. `session : Session` is one object, with its name and its class. Time goes down.
- **A full line with a filled head** is a request that waits for its answer. **With an open head**, it does not wait. **A dashed line** is the answer.
- **A frame** changes the order: `alt` is one case or another, `opt` happens only in the case named, `loop` is repeated.

## How to read a state diagram

- **A box** is a stage in the life of one thing. The black dot is the start, the circled one the end.
- **An arrow** is what makes it change: the event, then the condition between `[ ]`.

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
| Relay | To give the hospital server what waits for TALA Central: it sends it on | `relay` in `hospital_link`; `relay_all`, `RelayAnswer` in `central` |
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
