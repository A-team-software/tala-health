---
paths:
  - "docs/diagrams/**"
---

# UML Design Rules for Coding Projects

*Extracted from Martin Fowler’s **UML Distilled, Third Edition (OMG UML 2.0)**.*

---

## 1. Core Principles & Process Rules

1. **Default to Sketch Mode (Selectivity Over Completeness):**
   - Use UML to communicate important design decisions, not to catalog every class or method.
   - Forward sketches explore code you are about to write; reverse sketches explain existing code.
   - Treat sketches as disposable first cuts—if coding reveals a better design, update the design.
   - Reserve *Blueprint mode* mainly for subsystem interfaces.
   - Only enforce strict metamodel legality when generating or compiling executable code from UML; otherwise, *a good design with minor notation bends beats a poor design in strictly legal UML*.

2. **Separate Perspective:**
   - **Conceptual perspective** (requirements / domain): model domain vocabulary, keep software details out, omit navigability arrows, and use operations only to summarize responsibilities.
   - **Software perspective** (design / docs): emphasize **interfaces over implementation**.

3. **The Suppression Rule:**
   - Any detail may be omitted from a diagram.
   - **Never infer meaning from absence.** A missing multiplicity does *not* imply `[1]` (even though `[1]` is the metamodel default). Explicitly write `[1]` whenever it matters.

4. **Never Model Structure Without Behavior:**
   - Always pair Class diagrams with behavioral views (Sequence diagrams, State Machine diagrams, Activity diagrams, or CRC cards).

5. **UML Is Not Enough:**
   - Use non-UML artifacts whenever they communicate better:
     - **Decision tables** for complex multi-condition branching.
     - **Screen flow diagrams** for UI navigation.
     - **CRC cards** (Class / Responsibility / Collaborators) to rapidly explore interaction alternatives before drawing Sequence diagrams.

6. **Lightweight Documentation:**
   - Pair short prose memos with selective diagrams: a package roadmap, optional deployment view, key-class summary per package, and a few core interaction diagrams.
   - **Document rejected design alternatives and why they were rejected.**
   - Generate detailed reference docs from code (docstrings / API docs), and ideally generate package dependency diagrams directly from the codebase.

7. **Start With the Vital Few:**
   - Prioritize **Class** and **Sequence** diagrams. Add other diagram types only when they add clear value.

### Diagram Selection Matrix

| Need | Best Diagram / Artifact |
|---|---|
| Domain vocabulary or static code structure | Class diagram (essentials first) |
| How multiple objects collaborate in one scenario | Sequence diagram (or CRC cards first) |
| Emphasizing object links over call order | Communication diagram |
| Concrete instance examples of complex structures | Object diagram |
| Compile-time modules & dependency control | Package diagram |
| Physical hosts, containers, artifacts, protocols | Deployment diagram |
| Functional requirements / user goals | **Textual Use Cases** (diagram is just a ToC) |
| Lifecycle of one object with complex state behavior | State Machine diagram |
| Workflows, business processes, parallel execution | Activity diagram |
| Runtime internal decomposition of a component/class | Composite Structure diagram |
| Independently deployable/upgradeable units & interfaces | Component diagram |
| Real-time timing constraints across state changes | Timing diagram |
| Mix of activity + sequence *(avoid)* | Pick Activity **or** Sequence instead of Interaction Overview |

---

## 2. Class Diagram Rules

### Essentials (Use 90% of the Time)

- **Attributes vs. Associations:**
  - Both represent *properties*.
  - Use **attributes** (`visibility name: type multiplicity = default {property-string}`) for small/value types (primitives, dates, strings, Booleans) and less central details.
  - Use **associations** for major classes and when showing multiplicities at both ends.
  - Place property name and multiplicity at the **target** end.

- **Multiplicity:**
  - Use `1`, `0..1`, `*` (`0..*`), or `m..n`.
  - Do **not** use discontinuous multiplicities (e.g., `2, 4`—removed in UML 2).
  - Name multivalued properties in the **plural**.
  - Default semantics are unordered and unique (set); explicitly add `{ordered}` if order matters or `{nonunique}` / `{bag}` if duplicates are allowed.

- **Code Mapping for Properties:**
  - Never model transient method parameters or local variables as properties or associations.
  - Do **not** draw standard collection classes (`List`, `Set`, `Array`) on normal class diagrams; multiplicity implies the collection.
  - Control collection membership: return unmodifiable/read-only wrappers plus `addX()` / `removeX()` methods rather than raw mutable collections.
  - Avoid anemic data classes (fields + getters/setters only); move behavior to the class holding the data.
  - Clients must not depend on whether a property is stored or computed.

- **Bidirectional Associations:**
  - Show double-headed arrows (`<-->`) explicitly; unarrowed lines are ambiguous.
  - Name associations only when it adds clarity—prefer **property names** over vague verb phrases (`has`, `is related to`).
  - In code, assign **one side** (single-valued if possible) as master to keep inverse links synchronized.

- **Operations:**
  - Omit trivial getters/setters.
  - Syntax: `visibility name(dir name: type = default): return-type {property-string}` (`dir` = `in` [default], `out`, `inout`).
  - Distinguish side-effect-free **queries** (mark `{query}`) from state-changing **modifiers/commands** (Command–Query Separation: avoid returning values from modifiers).
  - Remember: an *operation* is the declaration; a *method* is the body/implementation.

- **Generalization:**
  - Must satisfy **substitutability** (Liskov Substitution Principle: *every instance of Subtype is an instance of Supertype*).
  - Beware loose "is a" wording.
  - Distinguish *subtyping* (interface inheritance) from *subclassing* (implementation inheritance); prefer interfaces/composition when inheritance drags in unwanted baggage.

- **Dependencies (`Client ---> Supplier`):**
  - Dashed arrow meaning a change to Supplier’s interface may force a change to Client.
  - Enforce layered direction (e.g., Presentation → Domain, never reverse; insulate Domain behind Data Gateways).
  - Dependencies are **not transitive**.
  - **Minimize dependencies and avoid cycles**, especially across layers and packages.
  - Be selective—do not draw every dependency.
  - Standard dependency keywords: `«call»`, `«create»`, `«derive»`, `«instantiate»`, `«permit»`, `«realize»`, `«refine»`, `«substitute»`, `«trace»`, `«use»`.

- **Constraints & Design by Contract:**
  - Wrap constraints in `{...}` (optionally `{name: description}`).
  - Prefer plain natural language over OCL unless readers know predicate calculus.
  - Apply Design by Contract assertions:
    - **Pre-conditions:** caller’s responsibility before invoking.
    - **Post-conditions:** guarantee after execution.
    - **Invariants:** always true for an object when externally observable.
    - An **exception** occurs when a pre-condition is satisfied but the post-condition cannot be met.
  - **Subclassing rule:** subtypes may *weaken* pre-conditions and *strengthen* post-conditions/invariants—never the reverse.

- **Notes & Comments:**
  - Folded-corner box with dashed link (optional tiny open circle at target end for an exact anchor).
  - Inline comments inside compartments use `--`.

### Advanced Concepts (Use Only When Needed)

- **Keywords & Abbreviations:** Use `«keyword»` (guillemets) for classifiers/relationships and `{keyword}` (braces) for property/constraint modifiers. If using shorthand (`«I»`, `{A}`), add a legend.
- **Classification vs. Generalization:** Generalization is transitive; classification (instance-of) is not. Use `«instantiate»` dependency—not generalization—for instance-of links.
- **Multiple & Dynamic Classification:** Default to **single, static classification** in software diagrams; reserve multiple/dynamic classification (labeled *generalization sets*, disjoint by default) for conceptual models.
- **Association Class:** Implies **at most one instance per pair** of linked objects. If the same pair can have multiple link records (e.g., multiple `Role`s for one Company–Contract pair), promote it to a regular class. In code, expose navigation helpers on linked classes and enforce uniqueness on creation. Use non-normative `«temporal»` for time-varying links when a full history class adds clutter.
- **Templates (Generics):** Dashed corner box for type parameter(s) `T`. Bind via `Set<T::Employee>` (or `Set<Employee>`) or `«bind»` arrow. Bound classes cannot add new features—subclass to add features.
- **Enumerations:** `«enumeration»` box listing symbolic values only (no properties).
- **Active Class:** Double vertical sidebars (UML 2) for objects owning an independent thread of control.
- **Visibility:** `+` public, `-` private, `#` protected, `~` package. **Omit by default** unless visibility is the point; always follow the target programming language's rules.
- **Messages on Class Diagrams:** Non-normative arrows alongside associations showing unnumbered cross-use-case calls.
- **Responsibilities Compartment:** Optional compartment with short `--` statements describing CRC responsibilities.
- **Static Features:** Underline static attributes/operations.
- **Aggregation vs. Composition:**
  - **Do not use aggregation (hollow diamond)**—it has no agreed semantics ("modeling placebo").
  - Use **composition (filled diamond)** strictly for exclusive single-owner containment ("no sharing") and cascading deletion, especially for value objects.
- **Derived Properties:** Prefix with `/` (e.g., `/length: Integer`) and state the invariant constraint (`{length = start - end}`). Works on both attributes and associations.
- **Interfaces & Abstract Classes:**
  - Italicize abstract classes/operations (or mark `{abstract}`).
  - **Program to the interface**, not the concrete class (a single `new Concrete()` call during initialization is acceptable).
  - Prefer compact UML 2 **ball-and-socket notation** (lollipop = provided, socket = required).
- **Read-Only vs. Frozen:** `{readOnly}` = clients cannot mutate (may change internally). `{frozen}` (non-normative in UML 2) = immutable for the object's lifetime; retain by convention when helpful.
- **Reference vs. Value Objects:** *Reference objects* rely on identity; *value objects* compare by value and **must be immutable** to prevent aliasing bugs (mark with composition or `«value»` / `«struct»`).
- **Qualified Associations:** Qualifier box represents a map/dictionary key. Target multiplicity is **per qualifier key** (e.g., `0..1` LineItem per Product in an Order).

---

## 3. Sequence Diagram Rules

- **Scope:** Show object collaboration for a **single scenario / use case**.
- **Participant Naming:** Format `name : Class` (either part optional; keep `:` if showing only class). **Do NOT underline participant names** (underlining is UML 1 / Object diagrams).
- **Found Messages:** Start from a solid black circle when the initiating caller is outside the diagram.
- **Lifelines & Activation Bars:** Activation bars are optional—show them when they clarify call stacks; omit for trivial calls or whiteboard sketches.
- **Returns:** Use dashed open arrows for returns **only when they add information** (e.g., binding a returned variable name).
- **Favor Distributed Control:** Avoid central "god" objects pulling raw data via getters to compute everything. Push behavior into the objects that own the data to localize change and enable polymorphism.
- **Creation & Deletion:**
  - Creation arrow targets the participant box directly (label `new`).
  - Deletion ends at a large **`X`** (external arrow into `X` = deleted by another; `X` alone = self-deletion). Use `X` even in GC languages for `close()` / `dispose()` end-of-life.
- **Branching & Loops:**
  - Sequence diagrams are weak at algorithms—prefer **Activity diagrams or code/pseudocode** for complex logic.
  - When needed, use UML 2 **interaction frames**:
    - `alt` — mutually exclusive conditional fragments
    - `opt` — single optional fragment
    - `loop` — iteration with guard
    - `par` — parallel fragments
    - `region` — critical region (single thread)
    - `neg` — invalid interaction
    - `ref` — reference to another interaction diagram
    - `sd` — frame surrounding the entire diagram
  - Legacy UML 1 `*` / `[guard]` message prefixes are dropped in UML 2 sequence diagrams (still legal on Communication diagrams).
  - Non-normative alternative: pseudomessages (self-call bar without arrow) can reduce visual clutter.
- **Synchronous vs. Asynchronous Arrows:**
  - UML 2: **filled arrowhead = synchronous**, **open stick arrowhead = asynchronous**.
  - Because the visual difference is subtle (and flipped from UML 1.3), make asynchrony explicit via note/legend or legacy half-stick arrowhead when it matters.

---

## 4. Package, Object, & Deployment Diagram Rules

### Package Diagrams (Compile-Time Structure)
- Group classes using **Common Closure Principle** (change for the same reason) and **Common Reuse Principle** (reused together).
- Use fully qualified names with `::`.
- Shrink package APIs with **Facades** (hide internal classes as package-private).
- Follow:
  - **Acyclic Dependency Principle:** localize cycles; eliminate cycles across layers/packages.
  - **Stable Dependencies Principle:** heavily depended-on packages need stable interfaces.
  - **Stable Abstractions Principle:** stable packages contain more interfaces/abstract classes.
- Dependencies are **not transitive**.
- Use `«global»` keyword on ubiquitous utilities to avoid tangled lines.
- Apply **Separated Interface**: define the required interface inside the client package so external packages realize it.
- Separate *layers* from *subject areas* into two non-normative aspect views when one diagram gets muddy.
- Ideally generate package dependency diagrams directly from the codebase.

### Object Diagrams (Example Snapshots)
- **Underline** every instance specification name (`name : Class`).
- Show concrete attribute values and links (no messages) to illustrate tricky class-diagram configurations.

### Deployment Diagrams (Physical Layout)
- Distinguish:
  - **Device nodes** (hardware)
  - **Execution environment nodes** (OS / containers / VMs)
  - **Artifacts** (physical files, binaries, JARs, configs). *Never model physical files as Components.*
- Use tagged values for metadata (`{OS = ...}`, `{number deployed = N}`).
- Label communication paths with exact protocols (e.g., `http/LAN`, `JDBC`).

---

## 5. Use Case, State Machine, & Activity Diagram Rules

### Use Cases (Functional Requirements)
- **Put effort into text, not the diagram.** Almost all value lies in the textual use case.
- Structure text with:
  - **Goal Level:** *sea level* (default), *fish* (included sub-use case), or *kite* (business context).
  - **Primary Actor** (and secondary actors if relevant).
  - Optional: **Pre-condition**, **Guarantees** (success & minimal), **Trigger**.
  - **Main Success Scenario (MSS):** numbered simple steps.
  - **Extensions:** labeled by step (`3a`, `.1`, `.2`) with condition, steps, and return point.
- Each step expresses **actor intent, not UI mechanics**. Keep concise (<= ~2 pages).
- Avoid deep functional decomposition into sub-sub-use cases.
- On Use Case diagrams: draw system boundary, actors (human roles or external systems), use cases, and **`«include»` only**. **Ignore `«extend»`** and other relationship stereotypes.
- External view only—do not expect 1:1 mapping to internal classes.

### State Machine Diagrams (Single-Object Lifecycle)
- Draw **only** for classes with genuinely interesting/complex state lifecycles (often UI/controllers).
- Model only events the object directly observes or fires.
- Transition syntax: `trigger-signature [guard] / activity` (all parts optional).
- Multiple transitions from one state on the same event **must have mutually exclusive guards**.
- **Internal activities** (`entry/`, `exit/`, `event [guard] / activity`) do *not* trigger `entry`/`exit` (unlike self-transitions).
- **Do-activities** (`do/`) represent interruptible, finite-duration work (distinct from instantaneous transition activities).
- Use **superstates** to factor shared transitions (e.g., `cancel`), **orthogonal regions** (dashed dividers) for concurrent independent state dimensions, and **`(H)` history pseudostates** to restore prior substates.
- A final state implies termination/deletion of the object.
- **Implementation:** Avoid sprawling nested `switch` blocks; prefer the **State pattern** (class per state) or a **state table** (data-driven / generated).

### Activity Diagrams (Workflow & Concurrency)
- **Critical UML 2 Rule:** Multiple incoming flows to an action mean an **implicit join** (not merge!). Always give every action **one incoming and one outgoing flow**, and draw **all merges and joins explicitly** (except when using pins).
- Decisions require mutually exclusive `[guard]` labels plus `[else]`.
- Use **flow final** (circle with `X`) to terminate one token/flow without ending the whole activity (activity final = bullseye).
- Use **partitions (swimlanes)** (1D or 2D) to assign responsibility.
- Decompose complex actions via **rake symbol** (sub-activity) or `Class::method` syntax.
- Use **signals**: time signal (hourglass), accept signal (concave pentagon), send signal (convex pentagon).
- Use **pins + `«transformation»`** (side-effect-free queries) for typed data flows. Avoid connector circles `(A)` unless routing is impossible.
- Use **expansion regions** (`«concurrent»` default, or iterative) with collection pins for per-item processing; pair with flow final to filter items.
- Use **join specifications** (`{joinSpec = ...}`) when a join needs a custom Boolean rule.
- If non-technical domain experts struggle with activity diagrams, switch back to textual use cases.

---

## 6. Secondary Diagrams (Use Sparingly)

- **Communication Diagrams:** Emphasize links over timeline order. Legal UML 2 uses nested decimal numbering (`1.1`, `1.5.1`) to disambiguate self-calls; flat numbering is non-normative. Thread letters (`A5`, `B2`) indicate concurrency.
- **Composite Structures:** *Runtime* breakdown into **bold** (not underlined!) parts (`name : class`), delegating connectors, and **ports** grouping provided/required interfaces. (Packages = compile-time; Composite Structures = runtime.)
- **Component Diagrams:** Independently replaceable/upgradeable units (beware overly fine-grained fragmentation). Use UML 2 corner icon or `«component»` keyword + ball-and-socket interfaces.
- **Collaborations:** Rarely used; prefer Erich Gamma’s non-normative `pattern:role` tags on class diagrams to indicate design patterns.
- **Interaction Overview Diagrams:** Generally skip—choose either an Activity diagram or a Sequence diagram.
- **Timing Diagrams:** State-vs-time with `{duration}` constraints; line form for few states, area form for many. Use mainly for real-time/hardware constraints.

---

## 7. UML 1 → UML 2 Quick-Fix Table

| Topic | UML 1 (Outdated) | UML 2 (Current Rule) |
|---|---|---|
| Sequence participant names | Underlined | **Not underlined** (only Object diagram instances are underlined) |
| Activity multiple incoming flows | Implicit merge | **Implicit join** → draw explicit merge/join diamonds/bars |
| Sequence loops/conditionals | `*` and `[guard]` on messages | Interaction frames (`loop`, `alt`, `opt`, etc.) |
| Asynchronous arrow | Half-stick (≤1.3) | Open stick arrow (filled = sync) — add note if ambiguous |
| Active class | Thick border | Double vertical sidebars |
| Physical files (JAR, EXE, DLL) | Components | **Artifacts** on Deployment diagrams |
| Discontinuous multiplicities (`2, 4`) | Allowed | Removed |
| Stereotypes vs. keywords | Everything called stereotype | Use *keyword* in `«...»` for general markers |
| Collaboration diagrams | Called Collaboration | Renamed **Communication diagrams** |
| `{frozen}`, `«parameter»`, `«local»`, `«global»` | Normative | Dropped from normative spec (still fine conventionally if explained) |
