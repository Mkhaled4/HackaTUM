# Code quality report: irl
Analysed commit `6c5318c591`.

## Fix first

### 1. [P2] jar/JarModelResource.xtend: hotspot
Dimensions: change_risk · bug-fix commits: 6 (high-impact: 4; by type: {'data': 4, 'other': 2})

`kieker.develop.rl/src/kieker/develop/rl/typing/jar/JarModelResource.xtend` is a maintenance hotspot: it had 13 commits, 316 lines of churn, and 6 bug fixes, while `createAttributes` has complexity 12 (lines 328–363). The method branches between constant and property creation and handles null types with errors (lines 330–360); the history reports no high-impact bugs.

**Why it matters:** Frequent changes and bug fixes in this complex method make it a reasonable target for focused review, even though the reported high-impact bug count is zero.
**Suggested action:** Add focused tests for `createAttributes` covering its constant/property selection and null-type error paths (lines 330–360).

Evidence:
- `kieker.develop.rl/src/kieker/develop/rl/typing/jar/JarModelResource.xtend` lines 328-363: Split JarModelResource::createAttributes into smaller functions and add tests before the next change

### 2. [P2] visualization/KiekerArchitectureExecutionDiagramSynthesis.xtend: hotspot, knowledge risk, untested churn
Dimensions: change_risk, knowledge · bug-fix commits: 11 (high-impact: 3; by type: {'crash': 1, 'data': 2, 'ui': 8})

Treat `kieker.architecture.visualization/src/kieker/architecture/visualization/KiekerArchitectureExecutionDiagramSynthesis.xtend` as a P2 review target: it has 28 commits, 2,417 lines of churn, and 10 bug fixes, while 88% of focused commits came from one author and only 4% changed tests. In `createLinkInterComponentDataflowStorage`, lines 452–455 check `requiredPort` for null before creating a connection, but lines 471–473 do not.

**Why it matters:** Frequent, largely untested changes to this hotspot increase the chance that defects in its dataflow connection logic go unnoticed.
**Suggested action:** Add a regression test for the read-flow path where no matching `requiredPort` exists, and guard the `createConnection` call at line 473 accordingly.

Evidence:
- `kieker.architecture.visualization/src/kieker/architecture/visualization/KiekerArchitectureExecutionDiagramSynthesis.xtend` lines 441-476: Split KiekerArchitectureExecutionDiagramSynthesis::createLinkInterComponentDataflowStorage into smaller functions and add tests before the next change
- `kieker.architecture.visualization/src/kieker/architecture/visualization/KiekerArchitectureExecutionDiagramSynthesis.xtend` lines 1-1: Have a second person review or pair on the next changes to this file

### 3. [P2] record/EventTypeGenerator.xtend: hotspot, knowledge risk, untested churn
Dimensions: change_risk, knowledge · bug-fix commits: 10 (high-impact: 3; by type: {'crash': 1, 'data': 2, 'other': 7})

`record/EventTypeGenerator.xtend` is a P2 hotspot: its history shows 33 commits, 11 bug fixes, and 671 lines of churn, while `createSizeConstant` has complexity 11 (`kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/EventTypeGenerator.xtend:234-251`). The file is mostly maintained by one author, and only 15% of its changes include tests.

**Why it matters:** Frequent fixes and limited test coverage increase the risk that changes to this complex generator function introduce regressions.
**Suggested action:** Add unit tests for `createSizeConstant` covering each supported base type and enumerations (`kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/EventTypeGenerator.xtend:234-250`).

Evidence:
- `kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/EventTypeGenerator.xtend` lines 234-251: Split EventTypeGenerator::createSizeConstant into smaller functions and add tests before the next change
- `kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/EventTypeGenerator.xtend` lines 1-1: Have a second person review or pair on the next changes to this file

### 4. [P2] visualization/AbstractKiekerArchitectureDiagramSynthesis.xtend: hotspot, knowledge risk, untested churn
Dimensions: change_risk, knowledge · bug-fix commits: 9 (high-impact: 3; by type: {'crash': 1, 'data': 2, 'ui': 6})

This file is a maintenance hotspot: it has 22 commits, 937 lines of churn, 8 bug fixes, and aggregate complexity of 78 (maximum 11) across 368 NLOC; its most complex function, `lookupColor`, contains nested fallback and rule-selection branches (lines 432–453). Work is concentrated in one author (95% of focused commits), and only 5% of the file’s 22 commits touched tests.

**Why it matters:** Frequent changes with limited test changes and concentrated ownership increase the maintenance burden for this code.
**Suggested action:** Add focused tests for `lookupColor`’s source, rules, and mapping fallbacks and its odd/even color results, covering the branches in lines 432–453.

Evidence:
- `kieker.architecture.visualization/src/kieker/architecture/visualization/AbstractKiekerArchitectureDiagramSynthesis.xtend` lines 432-453: Split AbstractKiekerArchitectureDiagramSynthesis::lookupColor into smaller functions and add tests before the next change
- `kieker.architecture.visualization/src/kieker/architecture/visualization/AbstractKiekerArchitectureDiagramSynthesis.xtend` lines 1-1: Have a second person review or pair on the next changes to this file

### 5. [P2] main/EventTypeGenerator.xtend: hotspot, untested churn
Dimensions: change_risk · bug-fix commits: 4 (high-impact: 3; by type: {'data': 3, 'other': 1})

`kieker.develop.rl.generator.c/src/kieker/develop/rl/generator/c/main/EventTypeGenerator.xtend` is a change hotspot: it had 12 commits, 126 lines of churn, and 4 bug-fix commits; its most complex function, `valueSerializerName`, has complexity 10 (lines 105–122). Only 17% of its changes were shared with tests, so this warrants focused review but does not establish a specific defect.

**Why it matters:** The type-to-serializer mapping in `valueSerializerName` (lines 107–121) handles multiple base types and enumerations, while the history indicates limited test changes alongside frequent edits.
**Suggested action:** Add or update tests covering each base-type and enumeration branch in `valueSerializerName` (lines 107–121).

Evidence:
- `kieker.develop.rl.generator.c/src/kieker/develop/rl/generator/c/main/EventTypeGenerator.xtend` lines 105-122: Split EventTypeGenerator::valueSerializerName into smaller functions and add tests before the next change

### 6. [P2] display/DisplayModelComponentCreator.xtend: hotspot
Dimensions: change_risk · bug-fix commits: 3 (high-impact: 2; by type: {'crash': 1, 'data': 1, 'ui': 1})

`DisplayModelComponentCreator.xtend` is a P2 hotspot, with 9 commits, 210 lines of churn, and 2 bug fixes; no high-impact bugs are recorded. Its most complex function, `createProvidedPorts4Operation2OperationDataflows`, has complexity 8 and filters operations before creating or updating ports (`DisplayModelComponentCreator.xtend:145-173`).

**Why it matters:** The function combines operation filtering with port mutation, so its repeated changes and recorded bug fixes make this logic worth targeted review.
**Suggested action:** Add focused tests for the existing-port update and new-port creation branches at `DisplayModelComponentCreator.xtend:163-172`.

Evidence:
- `kieker.architecture.visualization/src/kieker/architecture/visualization/display/DisplayModelComponentCreator.xtend` lines 145-176: Split DisplayModelComponentCreator::createProvidedPorts4Operation2OperationDataflows into smaller functions and add tests before the next change

### 7. [P2] record/GenericDeserializationConstructorTemplate.xtend: hotspot
Dimensions: change_risk · bug-fix commits: 3 (high-impact: 2; by type: {'data': 2, 'other': 1})

Treat `GenericDeserializationConstructorTemplate.xtend` as a P2 maintenance hotspot: it has 286 lines of churn across 9 commits, and 3 commits were bug fixes. Its most complex function, `createDefaultValue`, has complexity 10 and selects defaults for base types and the first enum literal (lines 158–172).

**Why it matters:** The combination of repeated changes and concentrated complexity makes this file a reasonable target for focused review, although the findings report no high-impact bugs.
**Suggested action:** Add focused tests for `createDefaultValue` covering each base type and enum default selection in `kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/GenericDeserializationConstructorTemplate.xtend`.

Evidence:
- `kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/GenericDeserializationConstructorTemplate.xtend` lines 158-173: Split GenericDeserializationConstructorTemplate::createDefaultValue into smaller functions and add tests before the next change

### 8. [P2] typing/PropertyResolution.xtend: hotspot
Dimensions: change_risk · bug-fix commits: 2 (high-impact: 2; by type: {'data': 2})

`kieker.develop.rl/src/kieker/develop/rl/typing/PropertyResolution.xtend` is a P2 hotspot with 7 commits, 250 lines of churn, and 2 bug fixes. Its `containsProperty` function returns true only when both property names and type names match (lines 200–206).

**Why it matters:** Changes to this matching condition can affect whether a property is considered present (`PropertyResolution.xtend`, lines 201–205).
**Suggested action:** Add or review tests for `containsProperty` covering matching and differing property names and type names.

Evidence:
- `kieker.develop.rl/src/kieker/develop/rl/typing/PropertyResolution.xtend` lines 200-206: Split PropertyResolution::containsProperty into smaller functions and add tests before the next change

### 9. [P2] generator/RecordLangGenerator.xtend: hotspot
Dimensions: change_risk · bug-fix commits: 4 (high-impact: 1; by type: {'data': 1, 'ui': 1, 'other': 2})

`RecordLangGenerator.xtend` is a maintenance hotspot: it changed in 21 commits with 389 lines of churn, including 4 bug fixes, and `runGenerators` has complexity 5 (lines 66–108). The function handles active configurations, builds a type list, and dispatches generation (lines 77–105).

**Why it matters:** Repeated changes and bug fixes in this function make it a reasonable P2 candidate for focused maintenance, although the analysis reports no high-impact bugs.
**Suggested action:** Refactor `runGenerators` by extracting type-list construction from generator dispatch in `kieker.develop.rl/src/kieker/develop/rl/generator/RecordLangGenerator.xtend` (lines 91–105).

Evidence:
- `kieker.develop.rl/src/kieker/develop/rl/generator/RecordLangGenerator.xtend` lines 66-108: Split RecordLangGenerator::runGenerators into smaller functions and add tests before the next change

### 10. [P2] generator/AbstractTypeGenerator.xtend: hotspot
Dimensions: change_risk · bug-fix commits: 3 (high-impact: 1; by type: {'crash': 1, 'other': 2})

`kieker.develop.rl/src/kieker/develop/rl/generator/AbstractTypeGenerator.xtend` is a P2 hotspot: it had 14 commits, 294 lines of churn, and 3 bug fixes (21.4% of commits), with one author. Its most complex function, `isSupported` (lines 53–87), handles open and closed version ranges with branching logic; the history reports no high-impact bugs.

**Why it matters:** Frequent changes and branching range parsing make `isSupported` a focused area to check for regressions when version-range behavior changes.
**Suggested action:** Add focused tests for `isSupported` covering open-ended ranges, closed ranges, and malformed ranges.

Evidence:
- `kieker.develop.rl/src/kieker/develop/rl/generator/AbstractTypeGenerator.xtend` lines 53-87: Split AbstractTypeGenerator::isSupported into smaller functions and add tests before the next change

## Quick wins

## Sections

| Module | Files | Bug fixes | Structure | Change risk | Knowledge | Rules |
|---|---|---|---|---|---|---|
| `kieker.develop.rl.generator.java` | 34 | 63 | 0 | 7 | 2 | 0 |
| `kieker.architecture.visualization` | 22 | 33 | 0 | 7 | 2 | 0 |
| `kieker.develop.rl` | 56 | 42 | 0 | 5 | 0 | 0 |
| `kieker.develop.al` | 24 | 13 | 0 | 3 | 0 | 0 |
| `kieker.develop.rl.generator.c` | 10 | 12 | 0 | 2 | 0 | 0 |
| `kieker.develop.rl.generator.python` | 9 | 5 | 0 | 2 | 0 | 0 |
| `kieker.develop.rl.ui` | 27 | 6 | 0 | 1 | 0 | 0 |
| `kieker.develop.rl.cli` | 4 | 3 | 0 | 1 | 0 | 0 |
