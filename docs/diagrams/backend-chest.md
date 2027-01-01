# How does a chest CT scan become a risk of lung cancer?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `backend/src/tala/chest`

The package has the same three layers as [`breast`](backend-breast.md), and the two never use each other. The difference that matters: a scan gives a **risk for each of the next six years**, never an alert, because no threshold was measured.

## The parts

```mermaid
classDiagram
    class AssessChestScan {
        execute(uploads) ChestReport
    }
    class ChestReport {
        <<dataclass, readOnly>>
        problems: file and reason [*]
        model_name: str
        population: str
    }
    class ChestScan {
        <<dataclass, readOnly>>
        warnings: str [*]
        from_slices(slices) ChestScan
    }
    class Slice {
        <<dataclass, readOnly>>
        series: str
        position: float
        thickness: float
        pixels: array
        contrast: bool
    }
    class Patient {
        <<dataclass, readOnly>>
        name: str
        number: str
        birth_date: str
        study_date: str
        known() bool
    }
    class LungCancerRisk {
        <<dataclass, readOnly>>
        by_year: float [*] ordered
    }
    class SliceReader {
        <<interface>>
        read(name: str, data: bytes) Slice
    }
    class RiskModel {
        <<interface>>
        model_name: str
        population: str
        assess(scan: ChestScan) LungCancerRisk
    }
    class DicomSliceReader
    class SybilRiskModel {
        scores(scan: ChestScan) array
    }
    AssessChestScan --> "1" SliceReader : reader
    AssessChestScan --> "1" RiskModel : model
    AssessChestScan ..> ChestReport : creates
    ChestReport --> "1" ChestScan : scan
    ChestReport --> "1" LungCancerRisk : risk
    ChestScan --> "1..*" Slice : slices, ordered
    ChestScan --> "0..1" Patient : patient
    Slice --> "1" Patient : patient
    SliceReader <|.. DicomSliceReader
    RiskModel <|.. SybilRiskModel
```

`ChestScan.from_slices` is the guard: it refuses the files that do not make one complete scan (two people, two series, slices that are missing or too thick, a scan that is too short). As in `breast`, the two adapters fit the interfaces without
naming them.

## Inside the model, and the errors

```mermaid
classDiagram
    class SybilRiskModel
    class SybilNet {
        forward(volume) scores for 6 years
    }
    class Calibration {
        risk(scores) float [6]
    }
    class volume["infrastructure/volume.py"] {
        <<module>>
        volume(scan: ChestScan) tensor
    }
    class weights["infrastructure/weights.py"] {
        <<module>>
        is_installed(folder: Path) bool
        keep(in_the_app: Path, folder: Path) Path
    }
    class ChestDomainError {
        message in French, for the user
    }
    class UnsuitableScan {
        problems: file and reason [*]
    }
    SybilRiskModel --> "1..*" SybilNet : networks
    SybilRiskModel --> "1" Calibration : calibration
    SybilRiskModel ..> volume
    SybilRiskModel ..> weights
    ChestDomainError <|-- UnreadableSlice
    ChestDomainError <|-- UnsuitableScan
    ChestDomainError <|-- ModelNotInstalled
```

Sybil is several networks whose results are averaged, then turned into risks by `Calibration`. `weights` says whether the model is on this computer: many hospitals have no scanner.

## What happens when a scan is given

```mermaid
sequenceDiagram
    participant caller
    participant a as : AssessChestScan
    participant r as reader : SliceReader
    participant s as ChestScan
    participant m as model : RiskModel
    caller->>a: execute(uploads)
    loop each file
        a->>r: read(name, data)
        alt not a slice
            Note over a: kept aside with the reason
        end
    end
    a->>s: from_slices(slices)
    alt not one complete scan
        s-->>a: UnsuitableScan
        a-->>caller: UnsuitableScan, with the files kept aside
    else
        s-->>a: scan
        a->>m: assess(scan), one at a time
        m-->>a: risk
        a-->>caller: ChestReport
    end
```

## Not shown

Classes left out, all pieces of the network in `sybil_net.py`: `_Conv3d`, `_Block`, `_Attention`, `_ConvAttention`, `_Pool`, `_RiskByYear`.

A chest result is not kept in the history and is not prepared for TALA Central: both only know breasts.
