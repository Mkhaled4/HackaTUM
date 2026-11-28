# Code quality report: irl
Analysed commit `6c5318c591`.

## Fix first

### 1. record/EventTypeGenerator.xtend: hotspot, knowledge risk, untested churn
Dimensions: change_risk, knowledge · bug-fix commits: 12

`EventTypeGenerator.xtend` is a high-churn, complex hotspot: it has 33 commits and 671 lines of churn, and `createSizeConstant` has complexity 11 (`kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/EventTypeGenerator.xtend:234-251`). One author accounts for 94% of commits, while only 15% of commits included tests.

**Why it matters:** The low test co-change rate provides limited evidence that behavior was checked alongside frequent changes to this file.
**Suggested action:** Add focused tests for `createSizeConstant` covering its base-type and enumeration mappings in `kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/EventTypeGenerator.xtend:234-251`.

Evidence:
- `kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/EventTypeGenerator.xtend` lines 234-251: most complex function EventTypeGenerator::createSizeConstant (complexity 11)
- `kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/record/EventTypeGenerator.xtend` lines 1-1: single maintainer

### 2. visualization/KiekerArchitectureExecutionDiagramSynthesis.xtend: hotspot, knowledge risk, untested churn
Dimensions: change_risk, knowledge · bug-fix commits: 11

`KiekerArchitectureExecutionDiagramSynthesis.xtend` is a hotspot, with 28 commits, 2,417 lines of churn, and 11 bugfixes; its most complex function, `createLinkInterComponentDataflowStorage`, is at lines 441–476. The file has three authors, with one responsible for 86% of changes, and only 4% of its changes occurred alongside test changes.

**Why it matters:** The combination of concentrated maintenance and churn rarely accompanied by test changes makes regressions in this 539-NLOC file harder to detect and maintain.
**Suggested action:** Add or update focused tests for the read and write flow connection paths in `createLinkInterComponentDataflowStorage` (lines 441–476).

Evidence:
- `kieker.architecture.visualization/src/kieker/architecture/visualization/KiekerArchitectureExecutionDiagramSynthesis.xtend` lines 441-476: most complex function KiekerArchitectureExecutionDiagramSynthesis::createLinkInterComponentDataflowStorage (complexity 8)
- `kieker.architecture.visualization/src/kieker/architecture/visualization/KiekerArchitectureExecutionDiagramSynthesis.xtend` lines 1-1: single maintainer

### 3. visualization/AbstractKiekerArchitectureDiagramSynthesis.xtend: hotspot, knowledge risk, untested churn
Dimensions: change_risk, knowledge · bug-fix commits: 9

`AbstractKiekerArchitectureDiagramSynthesis.xtend` is a hotspot, with 22 commits, 937 lines of churn, 9 bugfixes, and total CCN 78; its `lookupColor` function has complexity 11 (lines 432–453). One author accounts for 91% of its commits, and only 5% of its changes included tests.

**Why it matters:** The combination of complex, frequently changed code and limited test coverage increases the risk that future changes will introduce regressions that are difficult to catch.
**Suggested action:** Add focused tests for `lookupColor` in `AbstractKiekerArchitectureDiagramSynthesis.xtend` (lines 432–453), covering its default-color and mapping branches.

Evidence:
- `kieker.architecture.visualization/src/kieker/architecture/visualization/AbstractKiekerArchitectureDiagramSynthesis.xtend` lines 432-453: most complex function AbstractKiekerArchitectureDiagramSynthesis::lookupColor (complexity 11)
- `kieker.architecture.visualization/src/kieker/architecture/visualization/AbstractKiekerArchitectureDiagramSynthesis.xtend` lines 1-1: single maintainer

### 4. jar/JarModelResource.xtend: hotspot, knowledge risk
Dimensions: change_risk, knowledge · bug-fix commits: 6

`JarModelResource.xtend` is a hotspot: it has 13 commits, 6 bugfixes, 316 lines of churn, and a total cyclomatic complexity of 68; its most complex function, `createAttributes`, branches between constant and property creation (`kieker.develop.rl/src/kieker/develop/rl/typing/jar/JarModelResource.xtend:328-363`). All 13 commits came from one author, indicating a knowledge-concentration risk (`kieker.develop.rl/src/kieker/develop/rl/typing/jar/JarModelResource.xtend:1`).

**Why it matters:** Frequent changes and bugfixes in a complex file maintained by one author may make its behavior harder for other developers to review and maintain.
**Suggested action:** Have a second maintainer review and document the constant/property handling in `createAttributes` (`kieker.develop.rl/src/kieker/develop/rl/typing/jar/JarModelResource.xtend:328-363`).

Evidence:
- `kieker.develop.rl/src/kieker/develop/rl/typing/jar/JarModelResource.xtend` lines 328-363: most complex function JarModelResource::createAttributes (complexity 12)
- `kieker.develop.rl/src/kieker/develop/rl/typing/jar/JarModelResource.xtend` lines 1-1: single maintainer

### 5. generator/AspectLangGenerator.xtend: hotspot, knowledge risk, untested churn
Dimensions: change_risk, knowledge · bug-fix commits: 5

`AspectLangGenerator.xtend` is a hotspot, with 16 commits, 5 bug fixes, and 1,004 lines of churn; its `runGenerators` method coordinates model creation and two generator-processing paths (lines 77–108). The file has one author, and only 19% of its commits were made alongside tests.

**Why it matters:** Changes to this coordination logic carry concentrated maintainer and test-coverage risk.
**Suggested action:** Add tests for `runGenerators` covering active and inactive advice and configuration generators, plus the missing-model path (lines 89–106).

Evidence:
- `kieker.develop.al/src/kieker/develop/al/generator/AspectLangGenerator.xtend` lines 77-108: most complex function AspectLangGenerator::runGenerators (complexity 6)
- `kieker.develop.al/src/kieker/develop/al/generator/AspectLangGenerator.xtend` lines 1-1: single maintainer

### 6. generator/RecordLangGenerator.xtend: hotspot, knowledge risk
Dimensions: change_risk, knowledge · bug-fix commits: 5

`RecordLangGenerator.xtend` is a hotspot, with 21 commits, 5 bugfixes, 389 lines of churn, and a maximum CCN of 5; its most complex function is `runGenerators` (lines 66–108). History attributes all 21 commits to one author, indicating concentrated maintenance knowledge (line 1).

**Why it matters:** The combination of frequent changes and single-author maintenance creates the knowledge risk identified for this generator.
**Suggested action:** Have a second maintainer review and document `runGenerators` (lines 66–108).

Evidence:
- `kieker.develop.rl/src/kieker/develop/rl/generator/RecordLangGenerator.xtend` lines 66-108: most complex function RecordLangGenerator::runGenerators (complexity 5)
- `kieker.develop.rl/src/kieker/develop/rl/generator/RecordLangGenerator.xtend` lines 1-1: single maintainer

### 7. main/EventTypeGenerator.xtend: hotspot, knowledge risk, untested churn
Dimensions: change_risk, knowledge · bug-fix commits: 4

`kieker.develop.rl.generator.c/src/kieker/develop/rl/generator/c/main/EventTypeGenerator.xtend` is a review hotspot: history shows 12 commits, 126 lines of churn, four bug fixes, and total complexity of 13; its most complex function maps classifier types to serializer names (lines 105–122). One author made all 12 commits, and only 17% included tests.

**Why it matters:** The type-to-serializer mapping is complex and frequently changed, while its history shows limited test accompaniment and knowledge concentrated in one author.
**Suggested action:** Add focused tests for each base-type mapping, enumeration handling, and the unsupported-type error in `EventTypeGenerator.xtend` (lines 105–122).

Evidence:
- `kieker.develop.rl.generator.c/src/kieker/develop/rl/generator/c/main/EventTypeGenerator.xtend` lines 105-122: most complex function EventTypeGenerator::valueSerializerName (complexity 10)
- `kieker.develop.rl.generator.c/src/kieker/develop/rl/generator/c/main/EventTypeGenerator.xtend` lines 1-1: single maintainer

### 8. generator/AbstractTypeGenerator.xtend: hotspot, knowledge risk
Dimensions: change_risk, knowledge · bug-fix commits: 3

`kieker.develop.rl/src/kieker/develop/rl/generator/AbstractTypeGenerator.xtend` is a maintenance hotspot: its `isSupported` function has complexity 8 across lines 53–87, and history records 14 commits, 3 bugfixes, and 294 lines of churn. History also attributes all 14 commits to one author, indicating a knowledge-concentration risk.

**Why it matters:** Frequent changes and bug fixes in complex code maintained by one person can make future changes harder to review and sustain.
**Suggested action:** Have another maintainer review and document the version-range cases handled by `isSupported` at lines 53–87.

Evidence:
- `kieker.develop.rl/src/kieker/develop/rl/generator/AbstractTypeGenerator.xtend` lines 53-87: most complex function AbstractTypeGenerator::isSupported (complexity 8)
- `kieker.develop.rl/src/kieker/develop/rl/generator/AbstractTypeGenerator.xtend` lines 1-1: single maintainer

### 9. junit/EventTypeGenerator.xtend: hotspot, knowledge risk
Dimensions: change_risk, knowledge · bug-fix commits: 3

`kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/junit/EventTypeGenerator.xtend` is a change hotspot, with 13 commits, 348 lines of churn, and 3 bug fixes. All 13 commits are attributed to one author; the listed `accepts` function has complexity 3 and is shown at lines 49–54.

**Why it matters:** Frequent changes and sole-author history make this file a knowledge-concentration concern for future maintenance.
**Suggested action:** Have another maintainer review the file and document its behavior, including the `accepts` condition at lines 49–54.

Evidence:
- `kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/junit/EventTypeGenerator.xtend` lines 49-54: most complex function EventTypeGenerator::accepts (complexity 3)
- `kieker.develop.rl.generator.java/src/kieker/develop/rl/generator/java/junit/EventTypeGenerator.xtend` lines 1-1: single maintainer

### 10. validation/RecordLangValidator.xtend: hotspot, knowledge risk
Dimensions: change_risk, knowledge · bug-fix commits: 2

`RecordLangValidator.xtend` is a hotspot, with 11 commits, 174 lines of churn, and total complexity of 88; its most complex function has complexity 23 (`RecordLangValidator.xtend`, lines 289–336). The analysis attributes all 11 commits to one author, indicating a knowledge-concentration risk (`RecordLangValidator.xtend`, line 1).

**Why it matters:** Frequent changes to complex validation logic maintained by one person may make future changes harder to review and maintain.
**Suggested action:** Have another developer review `checkTypeEquivalenceSet` and document its type-and-literal cases (`RecordLangValidator.xtend`, lines 289–336).

Evidence:
- `kieker.develop.rl/src/kieker/develop/rl/validation/RecordLangValidator.xtend` lines 289-336: most complex function RecordLangValidator::checkTypeEquivalenceSet (complexity 23)
- `kieker.develop.rl/src/kieker/develop/rl/validation/RecordLangValidator.xtend` lines 1-1: single maintainer

## Quick wins

## Sections

| Module | Files | Bug fixes | Structure | Change risk | Knowledge | Rules |
|---|---|---|---|---|---|---|
| `kieker.develop.rl.generator.java` | 34 | 70 | 0 | 7 | 7 | 0 |
| `kieker.develop.rl` | 56 | 46 | 0 | 6 | 4 | 0 |
| `kieker.architecture.visualization` | 22 | 36 | 0 | 7 | 2 | 0 |
| `kieker.develop.al` | 24 | 13 | 0 | 3 | 1 | 0 |
| `kieker.develop.rl.generator.c` | 10 | 12 | 0 | 2 | 1 | 0 |
| `kieker.develop.rl.ui` | 27 | 6 | 0 | 2 | 1 | 0 |
| `kieker.develop.rl.generator.python` | 9 | 8 | 0 | 2 | 0 | 0 |
| `kieker.develop.rl.cli` | 4 | 3 | 0 | 1 | 0 | 0 |
