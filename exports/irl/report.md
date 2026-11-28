# Code quality report: irl
Analysed commit `6c5318c591`.

## Fix first

### 1. record/EventTypeGenerator.xtend: hotspot, knowledge risk, untested churn
Dimensions: change_risk, knowledge · bug-fix commits: 11

`EventTypeGenerator.xtend` is a churn hotspot (33 commits, 671 lines of churn, and 11 bugfixes), and its most complex function, `createSizeConstant`, has complexity 11 (lines 234–251). One author accounts for 93% of focused commits, and only 15% of the file’s commits also changed tests.

**Why it matters:** Frequent, complex changes concentrated in one maintainer’s work and rarely accompanied by test changes make this file a clear maintenance and verification risk.
**Suggested action:** Add or update tests covering `createSizeConstant` for each supported base type and enumeration before the next change to `EventTypeGenerator.xtend`.

Evidence:
- `kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/EventTypeGenerator.xtend` lines 234-251: most complex function EventTypeGenerator::createSizeConstant (complexity 11)
- `kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/EventTypeGenerator.xtend` lines 1-1: single maintainer

### 2. visualization/KiekerArchitectureExecutionDiagramSynthesis.xtend: hotspot, knowledge risk, untested churn
Dimensions: change_risk, knowledge · bug-fix commits: 10

`KiekerArchitectureExecutionDiagramSynthesis.xtend` has substantial churn (2,417 lines across 28 commits), 81 total complexity points, and 88% of focused commits came from one author. Its most complex function, `createLinkInterComponentDataflowStorage`, handles read and write flow connections at lines 441–476, while only 4% of file-changing commits included tests.

**Why it matters:** The combination of frequent, complex changes, concentrated ownership, and little test-associated churn increases the risk that changes to this visualization logic are difficult to review and verify.
**Suggested action:** Add focused tests for the read- and write-flow connection behavior in `createLinkInterComponentDataflowStorage` (lines 441–476).

Evidence:
- `kieker.architecture.visualization/src/kieker/architecture/visualization/KiekerArchitectureExecutionDiagramSynthesis.xtend` lines 441-476: most complex function KiekerArchitectureExecutionDiagramSynthesis::createLinkInterComponentDataflowStorage (complexity 8)
- `kieker.architecture.visualization/src/kieker/architecture/visualization/KiekerArchitectureExecutionDiagramSynthesis.xtend` lines 1-1: single maintainer

### 3. visualization/AbstractKiekerArchitectureDiagramSynthesis.xtend: hotspot, knowledge risk, untested churn
Dimensions: change_risk, knowledge · bug-fix commits: 8

`AbstractKiekerArchitectureDiagramSynthesis.xtend` is a maintenance hotspot: it has 22 commits, 937 lines of churn, and 8 bug fixes; its `lookupColor` function has complexity 11 (lines 432–453). History also shows 95% of focused commits came from one author and only 5% of changes included tests.

**Why it matters:** Frequent, complex changes with concentrated ownership and little test coverage make regressions harder to catch and maintain.
**Suggested action:** Add focused tests for `lookupColor` in the visualization test suite, covering its default-color and matching-rule branches (lines 432–453).

Evidence:
- `kieker.architecture.visualization/src/kieker/architecture/visualization/AbstractKiekerArchitectureDiagramSynthesis.xtend` lines 432-453: most complex function AbstractKiekerArchitectureDiagramSynthesis::lookupColor (complexity 11)
- `kieker.architecture.visualization/src/kieker/architecture/visualization/AbstractKiekerArchitectureDiagramSynthesis.xtend` lines 1-1: single maintainer

### 4. jar/JarModelResource.xtend: hotspot
Dimensions: change_risk · bug-fix commits: 6

JarModelResource.xtend is a hotspot, with 13 commits, 6 bugfixes, and 316 lines of churn; it has 324 NLOC, 20 functions, and total CCN 68. Its most complex function is createAttributes (CCN 12), which branches between constant and property creation and handles null types separately (JarModelResource.xtend:328–363).

**Why it matters:** The repeated changes and concentrated branching make createAttributes a specific, evidence-backed place to review for maintainability.
**Suggested action:** Refactor createAttributes (JarModelResource.xtend:328–363) into separate helpers for constant and property creation.

Evidence:
- `kieker.develop.rl/src/kieker/develop/rl/typing/jar/JarModelResource.xtend` lines 328-363: most complex function JarModelResource::createAttributes (complexity 12)

### 5. preferences/AbstractFieldEditorOverlayPage.java and generator/RecordLangGenerator.xtend change together without an import
Dimensions: change_risk · bug-fix commits: 6

`AbstractFieldEditorOverlayPage.java` and `RecordLangGenerator.xtend` were changed together six times, but static analysis found no dependency between them. The available excerpts show only their headers at line 1, so the evidence suggests possible hidden coupling but does not establish it.

**Why it matters:** Repeated co-changes may indicate a relationship that static dependency analysis does not capture, though the reported confidence is 0.67.
**Suggested action:** Review the six paired changes to these files and determine whether they reflect a shared behavior that should be documented or tested.

Evidence:
- `kieker.develop.rl.ui/src/kieker/develop/rl/ui/preferences/AbstractFieldEditorOverlayPage.java` lines 1-1: co-changed 6 times
- `kieker.develop.rl/src/kieker/develop/rl/generator/RecordLangGenerator.xtend` lines 1-1: co-changed 6 times

### 6. generator/AspectLangGenerator.xtend: hotspot, untested churn
Dimensions: change_risk · bug-fix commits: 5

`kieker.develop.al/src/kieker/develop/al/generator/AspectLangGenerator.xtend` is a hotspot: history records 16 commits, 5 bugfixes, and 1004 lines of churn, while only 19% of commits were shared with tests. In `runGenerators` (lines 77–108), the code builds an intermediate model and dispatches advice and pointcut generators based on preferences (lines 82–104).

**Why it matters:** Frequent changes with limited test overlap in code that coordinates multiple generation paths make regressions harder to detect.
**Suggested action:** Add tests for `runGenerators` covering a missing aspect model and enabled versus disabled advice and configuration generators.

Evidence:
- `kieker.develop.al/src/kieker/develop/al/generator/AspectLangGenerator.xtend` lines 77-108: most complex function AspectLangGenerator::runGenerators (complexity 6)

### 7. main/EventTypeGenerator.xtend: hotspot, untested churn
Dimensions: change_risk · bug-fix commits: 4

`main/EventTypeGenerator.xtend` is a change hotspot, with 12 commits, 4 bugfixes, and 126 lines of churn; its three functions have a total CCN of 13 and maximum CCN of 10. Only 17% of its changes were shared with tests, and `valueSerializerName` is the most complex function (complexity 10; lines 105–122).

**Why it matters:** Frequent, complex changes with little accompanying test activity make this file a focused area for review and verification.
**Suggested action:** Add or update tests covering each type-to-serializer mapping in `valueSerializerName` at `main/EventTypeGenerator.xtend:105–122`.

Evidence:
- `kieker.develop.rl.generator.c/src/kieker/develop/rl/generator/c/main/EventTypeGenerator.xtend` lines 105-122: most complex function EventTypeGenerator::valueSerializerName (complexity 10)

### 8. generator/RecordLangGenerator.xtend: hotspot
Dimensions: change_risk · bug-fix commits: 4

`kieker.develop.rl/src/kieker/develop/rl/generator/RecordLangGenerator.xtend` is a maintenance hotspot: history records 21 commits, 4 bugfixes, and 389 lines of churn. Its `runGenerators` function has complexity 5 and handles preference and header setup, type collection, and generator dispatch (lines 66–105).

**Why it matters:** Frequent changes and bugfixes in this function make it a focused area for careful review when modifying generation behavior.
**Suggested action:** Add focused tests for `runGenerators` that verify active outlet configurations receive the expected types, header, and version parameters.

Evidence:
- `kieker.develop.rl/src/kieker/develop/rl/generator/RecordLangGenerator.xtend` lines 66-108: most complex function RecordLangGenerator::runGenerators (complexity 5)

### 9. record/ConstantConstructionTemplates.xtend: hotspot
Dimensions: change_risk · bug-fix commits: 4

`record/ConstantConstructionTemplates.xtend` is a maintenance hotspot: it has 9 commits, 4 bugfixes, and 95 lines of churn. In `createDefaultConstants` (lines 53–66), the code filters properties by value or string type and size, then emits constants; its complexity is 4.

**Why it matters:** The repeated changes and bugfixes make this template a reasonable focus for preventing regressions in default-constant generation.
**Suggested action:** Add focused tests for `createDefaultConstants` covering valued properties, unsized strings, and properties that should be excluded.

Evidence:
- `kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/ConstantConstructionTemplates.xtend` lines 53-66: most complex function ConstantConstructionTemplates::createDefaultConstants (complexity 4)

### 10. generator/AbstractTypeGenerator.xtend: hotspot
Dimensions: change_risk · bug-fix commits: 3

`kieker.develop.rl/src/kieker/develop/rl/generator/AbstractTypeGenerator.xtend` is a maintenance hotspot: it has 14 commits, 3 bugfixes, 294 lines of churn, and aggregate CCN 27 (maximum 8) across 107 NLOC and 7 functions. Its most complex function, `isSupported` (lines 53–87), handles malformed, open-ended, and bounded version ranges through multiple branches.

**Why it matters:** Changes to this version-range logic may be harder to review because `isSupported` has the file’s highest reported complexity and the file has a history of bugfixes.
**Suggested action:** Add focused tests for malformed ranges, open-ended ranges, bounded ranges, and version-boundary comparisons in `isSupported`.

Evidence:
- `kieker.develop.rl/src/kieker/develop/rl/generator/AbstractTypeGenerator.xtend` lines 53-87: most complex function AbstractTypeGenerator::isSupported (complexity 8)

## Quick wins

## Sections

| Module | Files | Bug fixes | Structure | Change risk | Knowledge | Rules |
|---|---|---|---|---|---|---|
| `kieker.develop.rl.generator.java` | 34 | 63 | 0 | 7 | 2 | 0 |
| `kieker.architecture.visualization` | 22 | 33 | 0 | 7 | 2 | 0 |
| `kieker.develop.rl` | 56 | 42 | 0 | 6 | 0 | 0 |
| `kieker.develop.al` | 24 | 13 | 0 | 3 | 0 | 0 |
| `kieker.develop.rl.generator.c` | 10 | 12 | 0 | 2 | 0 | 0 |
| `kieker.develop.rl.ui` | 27 | 6 | 0 | 2 | 0 | 0 |
| `kieker.develop.rl.generator.python` | 9 | 5 | 0 | 2 | 0 | 0 |
| `kieker.develop.rl.cli` | 4 | 3 | 0 | 1 | 0 | 0 |
