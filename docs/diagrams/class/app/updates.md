# How does the app offer a new version?

**Drawn from:** commit `7f9107f`, 2027-01-01
**Sources:** `client/lib/features/updates`

One card on the home screen does it all. It asks the server now and then whether there is a new version of the app or of the model. An administrator allows it; then each person chooses when to install. Nothing installs itself. The rules are in the
server, in [`updates`](../server/updates.md).

## The parts

```mermaid
classDiagram
    class UpdateCard {
        <<widget>>
        isAdministrator: bool
        busy: bool
        start(path)
    }
    class UpdateState {
        version: String [0..1]
        notes: String
        approved: bool
        ready: bool
        installable: bool
        progress: double
        arriving: bool
    }
    class ModelEvaluation {
        sensitivity: double
        specificity: double
        breasts: int
        africanPatients: bool
        text: String
    }
    class update_card["update_card.dart"] {
        <<module>>
        startInstaller(path)
    }
    class TalaApi["breast : TalaApi"]
    UpdateCard --> "1" TalaApi : api
    UpdateCard --> "0..1" UpdateState : state
    UpdateCard ..> update_card : start, by default
    UpdateState --> "0..1" ModelEvaluation : evaluation
    UpdateState --> "0..1" UpdateState : model
```

An `UpdateState` is about the app; its `model`, another `UpdateState`, says the same about the model. `ModelEvaluation` is what the administrator reads before allowing a model.

**What happens:** [when a new version of the app is installed](../../sequence/app/updates.md)

## Not shown

Classes left out: `_UpdateCardState` (the changing part of the card, which keeps the `UpdateState`), `_Box` (its frame).
