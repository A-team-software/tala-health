# What does the app show about TALA Central, and how does a doctor give an opinion?

**Drawn from:** commit `7f9107f`, 2027-01-02
**Sources:** `client/lib/features/central`

Two things are here: the dialog where an administrator connects the hospital to TALA Central and sees its licence, and the card where a doctor says whether they agree with a result. Without a connection, the card is not shown, and the rest of the app works the same.

## The parts

```mermaid
classDiagram
    class CentralState {
        connected: bool
        hospital: String
        imagesAllowed: bool
        imagesAccepted: bool
        canShareImages: bool
        waiting: int
        problem: String
    }
    class Licence {
        plan: String
        expires: DateTime
        expired: bool
        ending: bool
        warning: String [0..1]
    }
    class Opinion {
        agrees: bool
    }
    class Conclusion {
        <<enumeration>>
        unknown
        cancer
        noCancer
    }
    class Basis {
        <<enumeration>>
        biopsy
        radiologist
        none
    }
    class FeedbackCard {
        <<widget>>
        canShareImages: bool
        send(opinions, shareImages) int
    }
    class central_dialog["central_dialog.dart"] {
        <<module>>
        showCentralDialog(context, api)
    }
    class Analysis["breast : Analysis"]
    class TalaApi["breast : TalaApi"]
    CentralState --> "0..1" Licence : licence
    Opinion --> "1" Conclusion : conclusion
    Opinion --> "1" Basis : basis
    FeedbackCard --> "1" Analysis : analysis
    FeedbackCard ..> Opinion : creates
    central_dialog ..> TalaApi
    central_dialog ..> CentralState
```

`canShareImages` needs three yeses: the hospital is connected, the TALA team allowed images, and an administrator of the hospital accepted. The doctor then chooses for each exam, and the patient must agree.

## What happens when a doctor gives an opinion

```mermaid
sequenceDiagram
    actor doctor
    participant f as : FeedbackCard
    participant c as : AnalysisController
    participant a as api : TalaApi
    doctor->>f: agrees or not, for each breast
    f->>c: sendFeedback(opinions, shareImages)
    c->>a: sendFeedback(exam, opinions, files, labels)
    Note over c,a: the files only if the doctor chose to share<br/>them
    a-->>f: how many images will be sent
    Note over f: thanks the doctor, and gives<br/>the reference to withdraw<br/>images
```

`FeedbackCard` does not know the controller: it receives the function `send`. What the server then does is in [`central`](backend-central.md).

## Not shown

Classes left out: `_CentralDialog` and `_CentralDialogState` (the dialog itself), `_FeedbackCardState` (the changing part of the card). TALA Central, where the opinion finally goes, is outside this map.
