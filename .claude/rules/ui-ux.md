---
paths:
  - "client/lib/**/*.dart"
  - "client/test/**/*.dart"
  - "client/assets/**"
  - "central/src/app/**/*.{tsx,css}"
  - "central/src/components/**/*.tsx"
---

# UI and UX rules

For clinicians who are busy, sometimes on an old computer with a small screen, and for whom a misread result can harm a patient. The sources are
[Nielsen's ten heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/) and [WCAG 2.2](https://www.w3.org/TR/WCAG22/), level AA.

## A result is never misread

- **UI-1. The app assists; it does not diagnose.** No sentence says or suggests that a patient has, or does not have, cancer. An exam without a suspicious sign never reads as an all-clear.
  *Check:* `a missed cancer: never reads as an all-clear` in `client/test/home_screen_test.dart`; the same kind of test for a new result.
- **UI-2. A percentage comes with where it was measured and what it means for this patient**, on the same screen. Figures come from the server, never from the app's code.
- **UI-3. What is missing is said next to the result**: a view, a breast, an unreadable file, an exam that could not be kept.
- **UI-4. The right breast is on the left, and the side is written**, as mammograms are hung.
- **UI-5. The logo's amber (`alert`) means one thing**: what the model asks to look at. It is always beside words that say the same, as it is hard to see on a light ground, where text uses `alertInk`.

## Nielsen's heuristics, here

- **UI-6. Show what is happening.** Anything longer than a second shows that it is working, and a long one says how long it usually takes. A button cannot start the same work twice.
- **UI-7. Speak the user's language.** Plain French, no AI or computer jargon, no code or English message. Shared wording is in `client/lib/core/wording.dart`. Dates are 17/12/2026, decimals
  have a comma.
- **UI-8. Leave a way out.** Every dialog can be cancelled, every screen left, and what was typed is not lost because of an error.
- **UI-9. Be consistent.** Colours, titles and spacing come from `client/lib/core/theme.dart` or `central/src/app/globals.css`, the same in both. Reuse a widget before making another. The same
  thing has the same name everywhere. Only the logo and what surrounds a mammogram (black, white, grey) have their own colours.
- **UI-10. Prevent mistakes.** What cannot be undone asks first, says exactly what will be lost, and its button names the action ("Supprimer", not "OK"). Neither Enter nor the focus chooses it alone.
- **UI-11. Recognise rather than remember.** Choices, units and expected formats are visible. A field keeps its label once filled.
- **UI-12. Few steps for daily work.** The first field has the focus, Enter goes to the next one, and the main action is reached without the mouse.
- **UI-13. Only what helps the decision.** One main action on a screen. A detail that few people need is behind a click.
- **UI-14. An error says what happened and what to do**, in one or two sentences, next to where it happened. Never "Erreur inconnue" alone.
- **UI-15. Help is where the question arises**, and works offline.

## Accessible to everyone

- **UI-16. Contrast**: 4.5 to 1 for text, 3 to 1 for large text and for a drawing or an icon that carries a meaning, in light **and** dark.
- **UI-17. Never colour alone.** A state also has a word, an icon or a position.
- **UI-18. Everything works with the keyboard**, in a logical order, with a visible focus.
- **UI-19. Everything has a name for a screen reader**: `tooltip` on a button with only an icon, `Semantics` on a drawing that carries a meaning, `ExcludeSemantics` on decoration; `label` and `alt` on
  the web.
- **UI-20. Text of 12 pixels at least**, and targets of 24 by 24 pixels at least.
- **UI-21. Nothing is cut or hidden** in a small window, with a long name, or with larger text. A list that can be empty says so.
  *Check:* a test such as `lays out in a narrow window`. Larger text has not been tried on the existing screens.

## Offline and private

- **UI-22. Fonts, images and help are in the app**: nothing is loaded from the internet.
- **UI-23. A patient's details appear only where they are needed**, never in a window's title, a notification or an error to send to someone. Signing out clears them from the screen.

*Before a change is accepted:* `make client-test`, or `make central-test`; the screen was looked at in light, in dark and in a small window. The pull request shows it, without any patient's data, or
says "not seen" and why.
