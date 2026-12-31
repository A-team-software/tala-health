---
paths:
  - "client/lib/**/*.dart"
  - "client/test/**/*.dart"
  - "client/assets/**"
  - "central/src/app/**/*.{tsx,css}"
  - "central/src/components/**/*.tsx"
---

# UI and UX rules

Principles that are well known in the profession, true for any product. They do not describe how the app looks today: a screen that exists is not a reason to break one, and the app may
be redesigned with them. Sources: [Nielsen's ten heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/), [the laws of UX](https://lawsofux.com/),
Gestalt psychology, Don Norman's *The Design of Everyday Things*, [WCAG 2.2](https://www.w3.org/TR/WCAG22/) level AA, and
[Microsoft's guidelines for human-AI interaction](https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/).

## Usability: Nielsen's ten heuristics

- **UI-1. Visibility of the system's status.** People always know what is happening, soon after they act. Under 0.1 second feels immediate; after 1 second, show that it is working; after 10
  seconds, show the progress or the time left.
- **UI-2. Match with the real world.** The words, order and symbols are those of the user, not of the system. Dates, numbers and units follow their language and country.
- **UI-3. Control and freedom.** There is always a clear way out: cancel, go back, undo. Undo is better than a question before each action.
- **UI-4. Consistency and standards.** The same thing has the same name, look and place everywhere, and follows the conventions of the platform.
- **UI-5. Error prevention.** Make the mistake impossible, or hard, before writing a message about it: good defaults, limits, suggestions. What cannot be undone asks first and says what will be lost.
- **UI-6. Recognition rather than recall.** Choices and needed information are visible. Nobody has to remember something from another screen.
- **UI-7. Flexibility and efficiency.** Simple for a beginner, fast for a daily user: shortcuts, last choices kept, few steps for what is done often.
- **UI-8. Simple, minimalist design.** Everything on a screen helps its purpose. What does not takes attention from what does.
- **UI-9. Help with errors.** A message says in plain words what happened and what to do next, near the place concerned. No code, no blame, and what was typed is kept.
- **UI-10. Help and documentation.** The best screen needs none. Otherwise help is short, concrete, and found where the question arises.

## How people decide and act: the laws of UX

- **UI-11. Fitts's law.** What is used often is large and close to where the person already is. A dangerous action is not next to a common one.
- **UI-12. Hick's law.** More choices take longer. Show few at a time, and point to the recommended one.
- **UI-13. Jakob's law.** People spend most of their time in other products, and expect yours to work the same way. Follow the known pattern, including those of their profession; a new one needs a proven gain.
- **UI-14. Small groups (Miller).** Memory holds little at once: cut long content, forms and numbers into groups with a meaning.
- **UI-15. Tesler's law.** Some complexity cannot be removed. The product carries it, not the person: never ask for what it can find or calculate.
- **UI-16. Progressive disclosure.** The essential first, the details on request. What matters for a decision is never the hidden part.
- **UI-17. Affordance and feedback (Norman).** What can be clicked looks so, what cannot does not, and every action has a visible effect.

## Visual design

- **UI-18. Hierarchy.** Size, weight, contrast and place show what to read first. One main action on a screen; if everything stands out, nothing does.
- **UI-19. Gestalt: proximity, similarity, common region.** What goes together is close, or in the same frame; what looks the same acts the same. More space between groups than inside them.
- **UI-20. Alignment and spacing.** Elements follow a grid, and spaces come from one scale, not from values chosen one by one.
- **UI-21. Typography.** Few sizes and weights, from one scale. Lines of about 45 to 75 characters for reading, with enough space between them. No long text in capitals.
- **UI-22. Colour has a role.** A small palette where each colour keeps one meaning. Strong colours are for what needs attention. Light and dark modes are each designed, not only inverted.
- **UI-23. Motion explains.** An animation shows where something comes from or goes, is short, never delays the work, and respects the system's setting for reduced motion.

## Accessibility: WCAG 2.2, level AA

- **UI-24. Contrast.** At least 4.5 to 1 for text; 3 to 1 for large text, and for the parts of controls and drawings that carry a meaning.
- **UI-25. Never colour alone.** A state also has a word, an icon or a shape.
- **UI-26. Everything works with the keyboard**, in a logical order, with a focus that is visible and not covered, and no trap. Dragging always has another way.
- **UI-27. Everything has a name and a role for a screen reader.** Images have a text, decoration is ignored, a change of state is announced.
- **UI-28. Text can be enlarged to 200%**, and the window made narrow, without losing content or functions.
- **UI-29. Targets measure at least 24 by 24 pixels**, or have the space around them. More for a finger: about 44.
- **UI-30. Forms.** Each field has a label that stays visible, an example is not a label, and an error names the field in words. Do not ask twice for the same thing. A password can be pasted.
- **UI-31. Nothing flashes** more than three times a second.

## Every state, every person

- **UI-32. Every state is designed**: empty, loading, partial, error, no connection, too much data, very long text. An empty screen says why, and what to do.
- **UI-33. Designed for the real conditions of use**: interruptions, a hurry, an old computer, a small screen, a poor connection.
- **UI-34. Privacy.** Show personal information only where it is needed, and to whom it is needed.
- **UI-35. Honest design.** No trick, no hidden consequence, no pressure: a refusal is as easy as an acceptance.
- **UI-36. Tested with users.** An opinion is not a proof. An important screen is tried by people who will use it, and what is not yet tried is said.

## When the screen shows the answer of an AI, or a medical result

- **UI-37. Say what the system can do, and how well.** Its limits and how often it is wrong are understandable, and near the result.
- **UI-38. The person decides.** The screen supports their judgement and never presents an estimate as a certainty or a diagnosis. The absence of an alert never reads as "all is well".
- **UI-39. Show why.** What led to the answer can be seen, so that it can be checked, and it is easy to disagree or to correct.
- **UI-40. Missing or doubtful information is said next to the result**, not in another place, nor silently left out.
- **UI-41. What is critical cannot be missed or confused**: which patient, which side, which date, which unit. They are written in full, close to the result.

*Before a change is accepted:* the tests of the part that changed pass, and the screen was looked at in its different states, in light, in dark, in a small window and with the keyboard only. The pull request shows
it, without any patient's data, or says "not seen" and why.
