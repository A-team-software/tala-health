# How do mammograms become an answer for each breast?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `backend/src/tala/breast`

The package has three layers. The **domain** holds the medical rules, in plain Python. The **application** runs them in order. The **infrastructure** reads the files and runs the AI model. The domain says what it needs through *ports*, and the
infrastructure provides it: the AI model can be replaced without touching the rules.

## The images and what the model finds

```mermaid
classDiagram
    class Mammogram {
        <<dataclass, readOnly>>
        name: str
        pixels: array
        warnings: str [*]
    }
    class PatientDetails {
        <<dataclass, readOnly>>
        name: str
        number: str
        birth_date: str
        known() bool
        same_person(other: PatientDetails) bool
    }
    class ViewLabel {
        <<dataclass, readOnly>>
    }
    class Laterality {
        <<enumeration>>
        LEFT
        RIGHT
    }
    class View {
        <<enumeration>>
        CC
        MLO
    }
    class SourceFormat {
        <<enumeration>>
        DICOM
        PICTURE
    }
    class ViewAssessment {
        <<dataclass, readOnly>>
    }
    class Findings {
        <<dataclass, readOnly>>
        heatmap: array
    }
    class Probability {
        <<dataclass, readOnly>>
        value: float, 0 to 1
    }
    Mammogram --> "0..1" Laterality : laterality
    Mammogram --> "0..1" View : view
    Mammogram --> "1" SourceFormat : source_format
    Mammogram --> "0..1" PatientDetails : patient
    ViewLabel --> "1" Laterality : laterality
    ViewLabel --> "1" View : view
    ViewAssessment --> "1" Mammogram : mammogram
    ViewAssessment --> "1" Findings : findings
    Findings --> "1" Probability : cancer
    Findings --> "1" Probability : mass
    Findings --> "1" Probability : calcification
```

A `Mammogram` is one image, showing one breast from one side (a *view*: CC from above, MLO at an angle). When the file does not say which breast or view it shows, the doctor says it with a `ViewLabel`. What the model finds on it is its `Findings`.

## The decision

```mermaid
classDiagram
    class AlertPolicy {
        <<dataclass, readOnly>>
        threshold: float
        verdicts(assessments) BreastVerdict [*]
        view_cancer_rate(assessment) float
    }
    class BreastVerdict {
        <<dataclass, readOnly>>
        score: float
        suspicious: bool
        complete: bool
        cancer_rate_in_study: float [0..1]
        outcome() Outcome
    }
    class Outcome {
        <<enumeration>>
        SUSPICIOUS
        NO_SIGN
        INCOMPLETE
    }
    class StudyCalibration {
        <<dataclass, readOnly>>
        prevalence: float
        points: score and share [*]
        cancer_rate(score: float) float
    }
    class PerformanceSummary {
        <<dataclass, readOnly>>
        dataset: str
        sensitivity: float
        specificity: float
        patients: str
        african_patients: bool
    }
    class ViewAssessment {
        <<dataclass, readOnly>>
    }
    class Laterality {
        <<enumeration>>
    }
    AlertPolicy --> "1" PerformanceSummary : performance
    AlertPolicy --> "0..1" StudyCalibration : calibration
    AlertPolicy --> "0..1" StudyCalibration : view_calibration
    AlertPolicy ..> BreastVerdict : creates
    BreastVerdict --> "1..*" ViewAssessment : assessments
    BreastVerdict --> "0..1" Laterality : laterality
    BreastVerdict ..> Outcome
```

`AlertPolicy` is the heart of it. It averages the scores of a breast's views and compares the result with the alert threshold. Above it, the breast is *suspicious*, even on one view. Below it, there is *no sign* only if both views were analysed;
otherwise the exam is *incomplete*. An image whose breast is unknown counts as a breast of its own.

## The use cases, and what can be replaced

```mermaid
classDiagram
    class AnalyzeMammograms {
        execute(uploads, labels) AnalysisReport
    }
    class RunDemoCase {
        list() DemoCase [*]
        execute(case_id: str) AnalysisReport
    }
    class AnalysisReport {
        <<dataclass, readOnly>>
        problems: file and reason [*]
        model_name: str
    }
    class MammogramDecoder {
        <<interface>>
        decode(name: str, data: bytes) Mammogram
    }
    class CancerDetector {
        <<interface>>
        model_name: str
        assess(mammogram: Mammogram) Findings
    }
    class DemoCaseCatalog {
        <<interface>>
        list() DemoCase [*]
        get(case_id: str) DemoCase
        read_file(case: DemoCase, file: str) bytes
    }
    class MammoFmDecoder
    class MammoClipDetector {
        assess_with_embedding(mammogram: Mammogram)
    }
    class FileSystemDemoCaseCatalog
    class AlertPolicy
    AnalyzeMammograms --> "1" MammogramDecoder : decoder
    AnalyzeMammograms --> "1" CancerDetector : detector
    AnalyzeMammograms --> "1" AlertPolicy : policy
    AnalyzeMammograms ..> AnalysisReport : creates
    RunDemoCase --> "1" DemoCaseCatalog : catalog
    RunDemoCase --> "1" AnalyzeMammograms : analyze
    MammogramDecoder <|.. MammoFmDecoder
    CancerDetector <|.. MammoClipDetector
    DemoCaseCatalog <|.. FileSystemDemoCaseCatalog
```

The three interfaces are Python *protocols*: `MammoFmDecoder`, `MammoClipDetector` and `FileSystemDemoCaseCatalog` fit them by having the same operations. Nothing in their own code names the interface.

## The results and the demo cases

```mermaid
classDiagram
    class AnalysisReport {
        <<dataclass, readOnly>>
    }
    class ViewAssessment
    class BreastVerdict
    class AlertPolicy
    class PatientDetails
    class DemoCase {
        <<dataclass, readOnly>>
        id: str
        title: str
        files: str [*]
    }
    class GroundTruth {
        <<dataclass, readOnly>>
        age: int
        abnormality: str
    }
    class BiopsyResult {
        <<enumeration>>
        MALIGNANT
        BENIGN
        NORMAL
    }
    AnalysisReport --> "1..4" ViewAssessment : assessments
    AnalysisReport --> "1..4" BreastVerdict : verdicts
    AnalysisReport --> "1" AlertPolicy : policy
    AnalysisReport --> "0..1" PatientDetails : patient
    AnalysisReport --> "0..1" DemoCase : demo_case
    DemoCase --> "1" GroundTruth : truth
    GroundTruth --> "1" BiopsyResult : result
```

A demo case is a public exam whose biopsy is known: the report then carries the truth next to the result.

## The functions around them

```mermaid
classDiagram
    class analyze["application/analyze.py"] {
        <<module>>
        MAX_IMAGES = 4
        inspect(decoder, uploads) Inspection [*]
    }
    class Inspection {
        <<dataclass, readOnly>>
        name: str
        problem: str
    }
    class Mammogram
    class MammogramDecoder {
        <<interface>>
    }
    class training_images["infrastructure/training_images.py"] {
        <<module>>
        prepare(decoder, uploads, labels) anonymised images [*]
        keep_breast_only(pixels) array
    }
    class model_card["infrastructure/model_card.py"] {
        <<module>>
        load_alert_policy(card_path, cancer_head) AlertPolicy
    }
    class AlertPolicy
    class MammoFmDecoder
    class compressed["infrastructure/compressed.py"] {
        <<module>>
        is_consistent(dataset) bool
    }
    Inspection --> "0..1" Mammogram : mammogram
    analyze ..> Inspection : creates
    analyze ..> MammogramDecoder
    model_card ..> AlertPolicy : creates
    training_images ..> MammogramDecoder
    MammoFmDecoder ..> compressed
```

`model_card` is where the alert threshold enters the program: it reads the file that the evaluation wrote. `training_images` prepares the anonymised copies for TALA Central.

## The errors

```mermaid
classDiagram
    class BreastDomainError {
        message in French, for the user
    }
    class NothingToAnalyse {
        problems: file and reason [*]
    }
    class LabelsNeeded {
        images: position and Mammogram [*]
    }
    BreastDomainError <|-- UnreadableImage
    BreastDomainError <|-- TooManyImages
    BreastDomainError <|-- NothingToAnalyse
    BreastDomainError <|-- LabelsNeeded
    BreastDomainError <|-- MixedPatients
    BreastDomainError <|-- UnknownDemoCase
```

## What happens when up to four images are analysed

```mermaid
sequenceDiagram
    participant caller
    participant a as : AnalyzeMammograms
    participant d as decoder : MammogramDecoder
    participant m as detector : CancerDetector
    participant p as policy : AlertPolicy
    caller->>a: execute(uploads, labels)
    loop each file
        a->>d: decode(name, data)
        alt it cannot be read
            Note over a: kept aside with the reason,<br/>and the others go on
        end
    end
    alt two different patients
        a-->>caller: MixedPatients
    else an image does not say its breast or view
        a-->>caller: LabelsNeeded, before the slow part
    else
        loop each mammogram, one at a time
            a->>m: assess(mammogram)
            m-->>a: findings
        end
        a->>p: verdicts(assessments)
        p-->>a: a verdict for each breast
        a-->>caller: AnalysisReport
    end
```

Too many images are refused before anything else. The same image given twice is kept aside, like a file that cannot be read. If no image is left, the answer is `NothingToAnalyse`.

## Not shown

Classes left out: `_Classifier` (one of the three networks inside `MammoClipDetector`), `WrongModelCard` (the threshold file was made for another model: the server does not start).

Also left out: the rest of the fields of `PatientDetails`, `PerformanceSummary` and `DemoCase`. Who creates the adapters is on the page of [`api`](backend-api.md): `container.py`.
