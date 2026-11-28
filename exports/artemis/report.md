# Code quality report: artemis
Analysed commit `1bb1f31906`.

## Fix first

### 1. [P1] service/ExamService.java: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 9 (high-impact: 9; by type: {'security': 1, 'data': 7, 'concurrency': 1})

`src/main/java/de/tum/cit/aet/artemis/exam/service/ExamService.java` is a P1 hotspot: it has 1,258 NLOC and 65 functions, with 65 commits and 2,273 lines of churn. In `getStatsForChecklist`, lines 1416–1453 collect several repository counts inside an exercise loop.

**Why it matters:** The file’s size and change history, including 9 bug fixes and 2 high-impact bugs, make this a concentrated maintenance hotspot.
**Suggested action:** Extract the per-exercise statistics collection from `getStatsForChecklist` (lines 1416–1453) into a dedicated service.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/exam/service/ExamService.java` lines 1405-1528: Split the file by responsibility; start by moving ExamService::getStatsForChecklist into its own class or module

### 2. [P1] artemis/core and artemis/exercise depend on each other
Dimensions: structure · bug-fix commits: 12 (high-impact: 7; by type: {'security': 5, 'crash': 6, 'data': 15, 'concurrency': 2, 'performance': 3, 'ui': 5, 'other': 7})

The reported dependency cycle between `artemis/core` and `artemis/exercise` has 290 imports in the main direction and 22 in the reverse direction. `MetricsBean` imports `ExerciseType`, `ExerciseTypeMetricsEntry`, and `ExerciseRepository` (`src/main/java/de/tum/cit/aet/artemis/core/config/MetricsBean.java:57-59`), providing concrete core-to-exercise dependencies.

**Why it matters:** The cycle couples the core and exercise modules in both directions, making their boundaries harder to maintain.
**Suggested action:** Move exercise-specific metrics collection out of `MetricsBean` and have core depend on an abstraction rather than exercise types and repositories.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/core/config/MetricsBean.java` lines 57-57: Remove this import so artemis/core no longer depends on artemis/exercise; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/config/MetricsBean.java` lines 58-58: Remove this import so artemis/core no longer depends on artemis/exercise; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/config/MetricsBean.java` lines 59-59: Remove this import so artemis/core no longer depends on artemis/exercise; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/config/MetricsBean.java` lines 60-60: Remove this import so artemis/core no longer depends on artemis/exercise; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/security/websocket/WebsocketTopicRegistry.java` lines 40-40: Remove this import so artemis/core no longer depends on artemis/exercise; move what it needs into artemis/core or a shared module

### 3. [P1] artemis/core and artemis/lecture depend on each other
Dimensions: structure · bug-fix commits: 12 (high-impact: 7; by type: {'security': 4, 'crash': 2, 'data': 5, 'concurrency': 2, 'performance': 1, 'ui': 3, 'other': 6})

The dependency analysis identifies a cycle between `artemis/core` and `artemis/lecture`, with 201 imports in the main direction and 18 in the reverse direction. Examples closing the cycle are imports from `MigrationEntry20260907_175735.java:16-17` and `AuthorizationCheckService.java:41` into lecture types.

**Why it matters:** The mutual dependency prevents these modules from having a one-way dependency boundary.
**Suggested action:** Replace the listed core-to-lecture imports with core-owned interfaces or abstractions, starting with the imports in `AuthorizationCheckService.java:41`.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/core/config/migration/entries/MigrationEntry20260907_175735.java` lines 16-16: Remove this import so artemis/core no longer depends on artemis/lecture; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/config/migration/entries/MigrationEntry20260907_175735.java` lines 17-17: Remove this import so artemis/core no longer depends on artemis/lecture; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/service/AuthorizationCheckService.java` lines 41-41: Remove this import so artemis/core no longer depends on artemis/lecture; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/service/AuthorizationCheckService.java` lines 42-42: Remove this import so artemis/core no longer depends on artemis/lecture; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/service/ScheduleService.java` lines 44-44: Remove this import so artemis/core no longer depends on artemis/lecture; move what it needs into artemis/core or a shared module

### 4. [P1] artemis/core and artemis/exam depend on each other
Dimensions: structure · bug-fix commits: 12 (high-impact: 7; by type: {'security': 5, 'crash': 5, 'data': 2, 'concurrency': 2, 'ui': 3, 'other': 3})

The dependency analysis finds a cycle between `artemis/core` and `artemis/exam`, with 235 imports in the main direction and 7 back. `MetricsBean` imports exam types at `src/main/java/de/tum/cit/aet/artemis/core/config/MetricsBean.java:55-56`, and `AuthorizationCheckService` imports `Exam` at `src/main/java/de/tum/cit/aet/artemis/core/service/AuthorizationCheckService.java:35`.

**Why it matters:** The cycle means core directly depends on exam types, undermining separation between the two modules.
**Suggested action:** Break the `MetricsBean`-to-exam dependency by moving exam metric collection behind a core-owned interface.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/core/config/MetricsBean.java` lines 55-55: Remove this import so artemis/core no longer depends on artemis/exam; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/config/MetricsBean.java` lines 56-56: Remove this import so artemis/core no longer depends on artemis/exam; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/service/AuthorizationCheckService.java` lines 35-35: Remove this import so artemis/core no longer depends on artemis/exam; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/web/FileResource.java` lines 71-71: Remove this import so artemis/core no longer depends on artemis/exam; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/web/FileResource.java` lines 72-72: Remove this import so artemis/core no longer depends on artemis/exam; move what it needs into artemis/core or a shared module

### 5. [P1] artemis/core and artemis/course depend on each other
Dimensions: structure · bug-fix commits: 12 (high-impact: 7; by type: {'security': 5, 'crash': 5, 'data': 2, 'concurrency': 1, 'ui': 3, 'other': 3})

The analysis reports a dependency cycle between `artemis/core` and `artemis/course`, with 202 imports in one direction and 13 in the other. The code shows examples of core importing course types in `MetricsBean.java:53-54` and `UserCourseAssociation.java:12`.

**Why it matters:** The cycle means these modules do not have a one-way dependency boundary.
**Suggested action:** Refactor the listed core-to-course dependencies so `artemis/core` no longer imports types from `artemis/course`.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/core/config/MetricsBean.java` lines 53-53: Remove this import so artemis/core no longer depends on artemis/course; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/config/MetricsBean.java` lines 54-54: Remove this import so artemis/core no longer depends on artemis/course; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/domain/UserCourseAssociation.java` lines 12-12: Remove this import so artemis/core no longer depends on artemis/course; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/domain/UserCourseRole.java` lines 15-15: Remove this import so artemis/core no longer depends on artemis/course; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/dto/UserPublicInfoDTO.java` lines 10-10: Remove this import so artemis/core no longer depends on artemis/course; move what it needs into artemis/core or a shared module

### 6. [P1] artemis/core and artemis/quiz depend on each other
Dimensions: structure · bug-fix commits: 12 (high-impact: 7; by type: {'security': 3, 'crash': 2, 'data': 3, 'concurrency': 2, 'performance': 1, 'ui': 3, 'other': 7})

The dependency analysis reports a cycle between `artemis/core` and `artemis/quiz`, with 190 imports in the main direction and 6 in the reverse direction. The listed reverse dependencies include `ScheduleService.java:48-49` and `InstanceMessageReceiveService.java:29`, which import quiz classes.

**Why it matters:** This cycle couples core services to quiz-specific types and makes the module boundary harder to maintain.
**Suggested action:** Remove the six listed core-to-quiz dependencies by moving quiz-specific integration out of core.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/core/service/ScheduleService.java` lines 48-48: Remove this import so artemis/core no longer depends on artemis/quiz; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/service/ScheduleService.java` lines 49-49: Remove this import so artemis/core no longer depends on artemis/quiz; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/service/messaging/InstanceMessageReceiveService.java` lines 29-29: Remove this import so artemis/core no longer depends on artemis/quiz; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/web/FileResource.java` lines 89-89: Remove this import so artemis/core no longer depends on artemis/quiz; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/web/FileResource.java` lines 90-90: Remove this import so artemis/core no longer depends on artemis/quiz; move what it needs into artemis/core or a shared module

### 7. [P1] Service layer depends on web layer (28 imports)
Dimensions: rules · bug-fix commits: 9 (high-impact: 7; by type: {'security': 3, 'crash': 4, 'data': 20, 'concurrency': 3, 'performance': 1, 'ui': 2, 'other': 1})

The reported 28 imports show service-layer classes depending on web-layer classes. Examples include `AccountService.java` importing `AccountResource` at line 21 and `PublicAccountResource` at line 28, and `AssessmentService.java` importing `ResultWebsocketService` at line 31.

**Why it matters:** This coupling makes the service layer depend on the web layer, contrary to the stated architectural rule.
**Suggested action:** Refactor the service-to-web dependencies behind a lower-layer interface or component, starting with the imports in `AccountService.java` and `AssessmentService.java`.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/account/service/AccountService.java` lines 21-21: Breaks 'Service layer depends on web layer': remove this import or move the code to an allowed layer
- `src/main/java/de/tum/cit/aet/artemis/account/service/AccountService.java` lines 28-28: Breaks 'Service layer depends on web layer': remove this import or move the code to an allowed layer
- `src/main/java/de/tum/cit/aet/artemis/assessment/service/AssessmentService.java` lines 31-31: Breaks 'Service layer depends on web layer': remove this import or move the code to an allowed layer
- `src/main/java/de/tum/cit/aet/artemis/assessment/service/AssessmentUploadResultService.java` lines 30-30: Breaks 'Service layer depends on web layer': remove this import or move the code to an allowed layer
- `src/main/java/de/tum/cit/aet/artemis/assessment/service/AthenaFeedbackScheduler.java` lines 11-11: Breaks 'Service layer depends on web layer': remove this import or move the code to an allowed layer

### 8. [P2] service/ParticipationService.java: hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 11 (high-impact: 6; by type: {'security': 2, 'crash': 1, 'data': 2, 'concurrency': 1, 'performance': 2, 'ui': 2, 'other': 1})

ParticipationService.java is a P2 maintenance hotspot: history records 55 commits, 8 bug fixes, and 2 high-impact bugs, while its most complex function has complexity 28 (ParticipationService.java:1282-1341). It is also a dependency hub, with fan-in 21 and fan-out 53; the imports at lines 34-60 show dependencies across multiple modules (ParticipationService.java:34-60).

**Why it matters:** Frequent changes, substantial complexity, and many dependencies make this service an important place to reduce maintenance risk.
**Suggested action:** Extract the DTO-mapping logic from mapToManagementDTO into a focused helper and add or update tests for its student, team, and submission-result cases.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/exercise/service/ParticipationService.java` lines 1282-1352: Split ParticipationService::mapToManagementDTO into smaller functions and add tests before the next change
- `src/main/java/de/tum/cit/aet/artemis/exercise/service/ParticipationService.java` lines 1-85: 21 files import it and it imports 53: split it by responsibility, starting with the imports that are only used by one part

### 9. [P2] domain/Exercise.java: hub
Dimensions: structure · bug-fix commits: 8 (high-impact: 6; by type: {'crash': 1, 'data': 5, 'performance': 1, 'ui': 1})

`Exercise.java` is a dependency hub, with reported fan-in of 293 and fan-out of 31, both above the stated thresholds. Its imports span account, assessment, atlas, core, course, and exam domains (`src/main/java/de/tum/cit/aet/artemis/exercise/domain/Exercise.java`, lines 47–60).

**Why it matters:** With 293 dependents, changes to this class can affect many parts of the codebase.
**Suggested action:** Map the class’s responsibilities and dependencies, then identify one cohesive responsibility to extract from `Exercise.java`.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/exercise/domain/Exercise.java` lines 1-70: 293 files import it and it imports 31: split it by responsibility, starting with the imports that are only used by one part

### 10. [P2] artemis/exercise and artemis/programming depend on each other
Dimensions: structure · bug-fix commits: 8 (high-impact: 6; by type: {'crash': 2, 'data': 10, 'performance': 1, 'ui': 1, 'other': 1})

The exercise and programming packages have a dependency cycle: `Exercise.java` imports `ProgrammingExercise` at line 68, and `ExerciseLifecycle.java` and `ExerciseType.java` do so at line 5 and line 9, respectively. The analysis identifies 212 imports in one direction and 134 in the other.

**Why it matters:** The cycle couples the exercise and programming packages in both directions.
**Suggested action:** Break the cycle by removing the exercise-to-programming imports identified in the findings, starting with the imports in `Exercise.java`, `ExerciseLifecycle.java`, and `ExerciseType.java`.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/exercise/domain/Exercise.java` lines 68-68: Remove this import so artemis/exercise no longer depends on artemis/programming; move what it needs into artemis/exercise or a shared module
- `src/main/java/de/tum/cit/aet/artemis/exercise/domain/ExerciseLifecycle.java` lines 5-5: Remove this import so artemis/exercise no longer depends on artemis/programming; move what it needs into artemis/exercise or a shared module
- `src/main/java/de/tum/cit/aet/artemis/exercise/domain/ExerciseType.java` lines 9-9: Remove this import so artemis/exercise no longer depends on artemis/programming; move what it needs into artemis/exercise or a shared module
- `src/main/java/de/tum/cit/aet/artemis/exercise/domain/Submission.java` lines 46-46: Remove this import so artemis/exercise no longer depends on artemis/programming; move what it needs into artemis/exercise or a shared module
- `src/main/java/de/tum/cit/aet/artemis/exercise/domain/participation/Participation.java` lines 39-39: Remove this import so artemis/exercise no longer depends on artemis/programming; move what it needs into artemis/exercise or a shared module

## Quick wins

### app/foundation and app/exam depend on each other
`app/foundation` and `app/exam` have a dependency cycle: imports go 295 ways from foundation to exam and once in the reverse direction. The back-edge is `src/main/webapp/app/foundation/types/sidebar.ts:7`, which imports `StudentExam` from `src/main/webapp/app/exam/shared/entities/student-exam.model`.

**Suggested action:** Break the back-edge by removing the `StudentExam` import from `src/main/webapp/app/foundation/types/sidebar.ts:7`.

Evidence:
- `src/main/webapp/app/foundation/types/sidebar.ts` line 7: Remove this import so app/foundation no longer depends on app/exam; move what it needs into app/foundation or a shared module

### app/foundation and app/admin depend on each other
`app/foundation` and `app/admin` form a dependency cycle; the reported import counts are 216 in one direction and 1 in the other. The cycle-closing import is `HttpMethod` from `app/admin/metrics/metrics.model` in `src/main/webapp/app/foundation/service/base-api-http.service.ts:1`.

**Suggested action:** Move `HttpMethod` to a module that does not depend on either side of the cycle, then update the import in `base-api-http.service.ts:1`.

Evidence:
- `src/main/webapp/app/foundation/service/base-api-http.service.ts` line 1: Remove this import so app/foundation no longer depends on app/admin; move what it needs into app/foundation or a shared module

### app/foundation and app/course depend on each other
`app/foundation` and `app/course` depend on each other: `course.util.ts` imports `Course` from `app/course` at line 1, and `utils.ts` does the same at line 4. The findings identify these two imports as the edges to cut in the cycle.

**Suggested action:** Remove the two imports by moving the `Course` type to a module that both areas can depend on.

Evidence:
- `src/main/webapp/app/foundation/util/course.util.ts` line 1: Remove this import so app/foundation no longer depends on app/course; move what it needs into app/foundation or a shared module
- `src/main/webapp/app/foundation/util/utils.ts` line 4: Remove this import so app/foundation no longer depends on app/course; move what it needs into app/foundation or a shared module

### app/foundation and app/programming depend on each other
There is a dependency cycle between `app/foundation` and `app/programming`: the reported directions contain 310 imports one way and 2 the other. `file.service.ts:6` and `navigation.utils.ts:6` contain imports from `app/programming` that the findings identify as closing the cycle.

**Suggested action:** Review the imports at `file.service.ts:6` and `navigation.utils.ts:6` and move the shared types they use into a module that does not depend on either area.

Evidence:
- `src/main/webapp/app/foundation/service/file.service.ts` line 6: Remove this import so app/foundation no longer depends on app/programming; move what it needs into app/foundation or a shared module
- `src/main/webapp/app/foundation/util/navigation.utils.ts` line 6: Remove this import so app/foundation no longer depends on app/programming; move what it needs into app/foundation or a shared module

### artemis/core and artemis/assessment depend on each other
`artemis/core` and `artemis/assessment` form a dependency cycle: the main direction has 284 imports and the back direction has 4. The cycle-closing imports include `AssessmentType` in `AgentProgrammingTimelinePatchDeserializer.java:12`, `CategoryState` in `StaticCodeAnalysisConfigurer.java:8`, and `Result` in `AuthorizationCheckService.java:26`.

**Suggested action:** Remove the core-to-assessment dependency by moving the shared types or functionality out of `artemis/assessment`, starting with the imports cited above.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/core/config/AgentProgrammingTimelinePatchDeserializer.java` line 12: Remove this import so artemis/core no longer depends on artemis/assessment; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/config/StaticCodeAnalysisConfigurer.java` line 8: Remove this import so artemis/core no longer depends on artemis/assessment; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/service/AuthorizationCheckService.java` line 26: Remove this import so artemis/core no longer depends on artemis/assessment; move what it needs into artemis/core or a shared module
- `src/main/java/de/tum/cit/aet/artemis/core/service/messaging/InstanceMessageReceiveService.java` line 18: Remove this import so artemis/core no longer depends on artemis/assessment; move what it needs into artemis/core or a shared module

## Sections

| Module | Files | Bug fixes | Structure | Change risk | Knowledge | Rules |
|---|---|---|---|---|---|---|
| `src/main/java/de/tum/cit/aet/artemis/core` | 531 | 129 | 12 | 3 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/exercise` | 248 | 100 | 10 | 1 | 0 | 3 |
| `src/main/webapp/app/programming` | 195 | 74 | 5 | 7 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/exam` | 201 | 59 | 4 | 4 | 1 | 2 |
| `src/main/java/de/tum/cit/aet/artemis/programming` | 269 | 124 | 5 | 2 | 0 | 3 |
| `src/main/webapp/app/foundation` | 112 | 22 | 7 | 1 | 0 | 0 |
| `src/main/webapp/app/exam` | 139 | 35 | 5 | 2 | 0 | 0 |
| `src/main/webapp/app/iris` | 56 | 19 | 4 | 3 | 0 | 0 |
| `src/main/webapp/app/course` | 157 | 47 | 4 | 2 | 0 | 0 |
| `src/main/webapp/app/text` | 36 | 17 | 1 | 5 | 0 | 0 |
| `src/main/webapp/app/modeling` | 40 | 15 | 1 | 5 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/assessment` | 216 | 73 | 2 | 0 | 0 | 3 |
| `src/main/webapp/app/exercise` | 204 | 73 | 5 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/quiz` | 215 | 55 | 3 | 1 | 0 | 1 |
| `src/main/webapp/app/quiz` | 115 | 42 | 2 | 3 | 0 | 0 |
| `src/main/webapp/app/core` | 119 | 28 | 3 | 2 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/account` | 150 | 27 | 3 | 0 | 0 | 2 |
| `src/main/webapp/app/fileupload` | 18 | 5 | 1 | 4 | 0 | 0 |
| `src/main/webapp/app/communication` | 119 | 68 | 2 | 2 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/iris` | 261 | 53 | 1 | 1 | 0 | 2 |
| `src/main/java/de/tum/cit/aet/artemis/hyperion` | 411 | 50 | 3 | 1 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/localvc` | 78 | 49 | 1 | 0 | 2 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/course` | 148 | 15 | 3 | 1 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/lecture` | 149 | 91 | 2 | 0 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/atlas` | 216 | 70 | 2 | 0 | 0 | 1 |
| `src/main/webapp/app/lecture` | 81 | 43 | 3 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/plagiarism` | 71 | 19 | 1 | 1 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/modeling` | 49 | 17 | 1 | 1 | 0 | 1 |
| `src/main/webapp/app/assessment` | 71 | 15 | 2 | 1 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/localci` | 101 | 14 | 2 | 0 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/admin` | 144 | 13 | 3 | 0 | 0 | 0 |
| `src/main/webapp/app` | 5 | 12 | 2 | 1 | 0 | 0 |
| `src/main/webapp/app/hyperion` | 64 | 3 | 3 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/communication` | 152 | 86 | 2 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/buildagent` | 55 | 40 | 1 | 1 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/notification` | 164 | 25 | 2 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/text` | 55 | 23 | 1 | 1 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/globalsearch` | 103 | 17 | 2 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/tutorialgroup` | 54 | 16 | 1 | 0 | 0 | 1 |
| `src/main/webapp/app/admin` | 127 | 12 | 2 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/fileupload` | 39 | 10 | 1 | 0 | 0 | 1 |
| `src/main/webapp/app/editor` | 70 | 5 | 2 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/videosource` | 32 | 0 | 1 | 0 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/lti` | 46 | 49 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/atlas` | 85 | 18 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/shared-ui` | 108 | 17 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/tutorialgroup` | 56 | 12 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/jenkins` | 18 | 9 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/account` | 96 | 9 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/athena` | 31 | 7 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/notification` | 21 | 5 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/plagiarism` | 36 | 5 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/calendar` | 10 | 4 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/localci` | 28 | 4 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis` | 2 | 3 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/calendar` | 17 | 2 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/lti` | 12 | 2 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/aiworker` | 45 | 1 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/config` | 1 | 0 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/deimos` | 38 | 0 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/aiworker` | 1 | 0 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/logos` | 4 | 0 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/presentation` | 23 | 0 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/shared` | 2 | 0 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/sharing` | 3 | 0 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/videosource` | 5 | 0 | 1 | 0 | 0 | 0 |
