# Code quality report: artemis
Analysed commit `1bb1f31906`.

## Fix first

### 1. service/ExamService.java: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 9

`ExamService.java` is a 1,258-line file with 65 functions and is a change hotspot: it has 65 commits, 2,273 churn, and 18 authors. In `getStatsForChecklist` (`src/main/java/de/tum/cit/aet/artemis/exam/service/ExamService.java:1405-1453`), the method gathers multiple categories of statistics through per-exercise repository calls, illustrating the service’s broad responsibilities.

**Why it matters:** A large, frequently changed, complex service concentrates maintenance effort and makes changes more likely to interact with existing responsibilities.
**Suggested action:** Extract checklist-statistics collection from `ExamService` into a dedicated service, keeping `getStatsForChecklist` as a delegating entry point.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/exam/service/ExamService.java` lines 1405-1528: largest complexity in ExamService::getStatsForChecklist

### 2. service/ParticipationService.java: hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 8

`ParticipationService.java` is a maintenance hotspot: the supplied history reports 55 commits, 8 bug fixes, and 2,214 lines of churn, and identifies it as a dependency hub with fan-in 20 and fan-out 52. Its `mapToManagementDTO` method has complexity 28 and handles participant, submission, result, duration, and programming-participation data (`src/main/java/de/tum/cit/aet/artemis/exercise/service/ParticipationService.java:1282-1341`).

**Why it matters:** Changes in a frequently modified dependency hub can affect many callers, while the complex mapping method concentrates several responsibilities in one place.
**Suggested action:** Refactor `mapToManagementDTO` into smaller focused mapping methods, preserving its current behavior (`src/main/java/de/tum/cit/aet/artemis/exercise/service/ParticipationService.java:1282-1341`).

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/exercise/service/ParticipationService.java` lines 1282-1352: most complex function ParticipationService::mapToManagementDTO (complexity 28)
- `src/main/java/de/tum/cit/aet/artemis/exercise/service/ParticipationService.java` lines 1-1: imported by and importing many files

### 3. update/programming-exercise-update.component.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 4

`programming-exercise-update.component.ts` is a 1,435-line file with 165 functions, and its history shows 66 commits and 1,827 lines of churn. The excerpt at lines 1541–1598 shows package-name validation handling multiple languages, project types, and import/edit states within the component.

**Why it matters:** The file’s size and change history make it a concentrated maintenance hotspot.
**Suggested action:** Extract package-name validation from `programming-exercise-update.component.ts` into a dedicated validator and add tests for its language and project-type branches.

Evidence:
- `src/main/webapp/app/programming/manage/update/programming-exercise-update.component.ts` lines 1541-1598: largest complexity in validateExercisePackageName

### 4. base-chatbot/iris-base-chatbot.component.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 4

`iris-base-chatbot.component.ts` is a high-priority maintainability hotspot: it has 1,216 lines and 191 functions, with 65 commits, 3,348 lines of churn, 17 authors, and total CCN 451. Its effect at `src/main/webapp/app/iris/overview/base-chatbot/iris-base-chatbot.component.ts:580-627` coordinates draft finalization, anchoring, scrolling, and timer cleanup through multiple branches.

**Why it matters:** Frequently changing, complex behavior concentrated in this large component is harder to isolate and review.
**Suggested action:** Extract the message-finalization and scroll-handling logic in `src/main/webapp/app/iris/overview/base-chatbot/iris-base-chatbot.component.ts:580-627` into a dedicated helper while preserving its existing behavior.

Evidence:
- `src/main/webapp/app/iris/overview/base-chatbot/iris-base-chatbot.component.ts` lines 580-647: largest complexity in (anonymous)

### 5. services/iris-chat.service.ts: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 4

Static and history analysis identifies `iris-chat.service.ts` as a 1,038-line, 140-function hotspot with 53 commits and high dependency fan-in and fan-out. The point-out handling at `src/main/webapp/app/iris/overview/services/iris-chat.service.ts:1299-1326` combines version checks, acknowledgments, alerts, and navigation.

**Why it matters:** Concentrating frequently changed behavior in a large dependency hub makes changes harder to isolate and maintain.
**Suggested action:** Extract point-out version validation and rejection handling from `src/main/webapp/app/iris/overview/services/iris-chat.service.ts:1299-1326` into a dedicated service.

Evidence:
- `src/main/webapp/app/iris/overview/services/iris-chat.service.ts` lines 1299-1326: largest complexity in next
- `src/main/webapp/app/iris/overview/services/iris-chat.service.ts` lines 1-1: imported by and importing many files

### 6. service/QuizExerciseService.java: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 4

Prioritize `QuizExerciseService.java`: it is a 1,039-line file with 54 functions, and history shows 42 commits, 2,118 lines of churn, and 4 bug fixes. Its `applyShortAnswerSolutionsFromDTOs` method (lines 364–423) combines input validation, solution matching, mutation, and recalculation tracking.

**Why it matters:** The file’s size, complexity, and change history make it a concentrated maintenance hotspot.
**Suggested action:** Extract short-answer solution validation and update logic from `applyShortAnswerSolutionsFromDTOs` into a focused service or helper.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/quiz/service/QuizExerciseService.java` lines 364-436: largest complexity in QuizExerciseService::applyShortAnswerSolutionsFromDTOs

### 7. participation/quiz-participation.component.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 4

`quiz-participation.component.ts` is a hotspot: it has 919 lines of code and 104 functions, with 1,262 churn across 41 commits by 14 authors. The live-header logic at lines 1229–1252 also contains several nested conditions, illustrating some of the component’s decision complexity.

**Why it matters:** The file’s size and change history indicate that changes are concentrated in a large, complex component.
**Suggested action:** Extract the live-header decision logic from `updateLiveHeaderInfo` (lines 1229–1252) into a focused helper.

Evidence:
- `src/main/webapp/app/quiz/overview/participation/quiz-participation.component.ts` lines 1229-1253: largest complexity in updateLiveHeaderInfo

### 8. web/ExamResource.java: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 4

`src/main/java/de/tum/cit/aet/artemis/exam/web/ExamResource.java` is a 999-line file with 58 functions, and history shows 61 commits, 1,318 churn, and 15 authors. Its `updateExam` method (lines 305–364) combines validation, persistence, audit logging, and follow-up scheduling work, making it a concrete candidate for decomposition.

**Why it matters:** The file’s size, complexity, and change history indicate that modifications may be difficult to isolate and review.
**Suggested action:** Extract the post-save audit and follow-up scheduling logic from `updateExam` (lines 345–364) into a focused service method.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/exam/web/ExamResource.java` lines 305-406: largest complexity in ExamResource::updateExam

### 9. exam-participation/exam-participation.component.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 3

`src/main/webapp/app/exam/overview/exam-participation/exam-participation.component.ts` is a refactoring priority: it has 1,002 lines and 140 functions, and its history shows 43 commits with 1,297 lines of churn. The `examStarted` method illustrates the concentration of setup work, including date initialization, submission-state handling, and programming-exercise subscriptions (lines 518–577).

**Why it matters:** High size, complexity, and change activity make this component a concentrated maintenance hotspot.
**Suggested action:** Extract the submission initialization and programming-subscription setup from `examStarted` (lines 544–575) into a focused method or service.

Evidence:
- `src/main/webapp/app/exam/overview/exam-participation/exam-participation.component.ts` lines 518-594: largest complexity in examStarted

### 10. navbar/navbar.component.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 2

`src/main/webapp/app/core/navbar/navbar.component.ts` is a substantial hotspot: it has 904 lines and 62 functions, with 1,179 lines of churn across 60 commits by 20 authors. Its breadcrumb handler contains multiple route-specific branches (`src/main/webapp/app/core/navbar/navbar.component.ts:565-624`), consistent with the reported complexity.

**Why it matters:** Frequent changes in a large, complex component make this area a focused maintainability concern.
**Suggested action:** Extract `addBreadcrumbForUrlSegment` and its route-specific cases into a dedicated breadcrumb service.

Evidence:
- `src/main/webapp/app/core/navbar/navbar.component.ts` lines 565-642: largest complexity in addBreadcrumbForUrlSegment

## Quick wins

### app/foundation and app/exam depend on each other
The dependency cycle is strongly asymmetric: `app/exam` imports `app/foundation` 295 times, while `app/foundation` imports `app/exam` once. The import at `src/main/webapp/app/foundation/types/sidebar.ts:7` of `StudentExam` from `src/main/webapp/app/exam/shared/entities/student-exam.model.ts` closes the cycle.

**Suggested action:** Remove or replace the `StudentExam` import at `src/main/webapp/app/foundation/types/sidebar.ts:7` to break the cycle.

Evidence:
- `src/main/webapp/app/foundation/types/sidebar.ts` line 7: imports student-exam.model.ts, closing the cycle

### app/foundation and app/admin depend on each other
The dependency cycle is highly asymmetric: `app/foundation` imports `app/admin` 216 times, while the reverse direction occurs once. The back-edge is `src/main/webapp/app/foundation/service/base-api-http.service.ts:1`, which imports `HttpMethod` from `src/main/webapp/app/admin/metrics/metrics.model.ts` and is identified as the edge to cut.

**Suggested action:** Remove the back-edge by moving `HttpMethod` out of `app/admin/metrics/metrics.model.ts` and updating the import at `src/main/webapp/app/foundation/service/base-api-http.service.ts:1`.

Evidence:
- `src/main/webapp/app/foundation/service/base-api-http.service.ts` line 1: imports metrics.model.ts, closing the cycle

### app/foundation and app/course depend on each other
Static analysis reports a dependency cycle between `app/foundation` and `app/course`, with 333 imports in the main direction and 2 in the reverse direction. The cycle is closed by imports of `Course` in `src/main/webapp/app/foundation/util/course.util.ts:1` and `src/main/webapp/app/foundation/util/utils.ts:4`.

**Suggested action:** Remove those two imports by moving the shared `Course` dependency out of `app/course`.

Evidence:
- `src/main/webapp/app/foundation/util/course.util.ts` line 1: imports course.model.ts, closing the cycle
- `src/main/webapp/app/foundation/util/utils.ts` line 4: imports course.model.ts, closing the cycle

### app/foundation and app/programming depend on each other
The dependency cycle between `app/foundation` and `app/programming` is heavily asymmetric: the evidence reports 310 imports in one direction and 2 in the other. Two imports close the cycle: `file.service.ts:6` imports from `programming-exercise.model.ts`, and `navigation.utils.ts:6` imports from `code-editor.model.ts`.

**Suggested action:** Move the types used by these two foundation files into a module that neither area depends on, then update the imports.

Evidence:
- `src/main/webapp/app/foundation/service/file.service.ts` line 6: imports programming-exercise.model.ts, closing the cycle
- `src/main/webapp/app/foundation/util/navigation.utils.ts` line 6: imports code-editor.model.ts, closing the cycle

### artemis/core and artemis/assessment depend on each other
`artemis/core` and `artemis/assessment` form a dependency cycle: the main direction has 284 imports and the back direction has 4. The cycle-closing imports shown are in `AgentProgrammingTimelinePatchDeserializer.java:12`, `StaticCodeAnalysisConfigurer.java:8`, and `AuthorizationCheckService.java:26`.

**Suggested action:** Refactor the four listed core-to-assessment references, starting with the imports at `AgentProgrammingTimelinePatchDeserializer.java:12`, `StaticCodeAnalysisConfigurer.java:8`, and `AuthorizationCheckService.java:26`.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/core/config/AgentProgrammingTimelinePatchDeserializer.java` line 12: imports AssessmentType.java, closing the cycle
- `src/main/java/de/tum/cit/aet/artemis/core/config/StaticCodeAnalysisConfigurer.java` line 8: imports CategoryState.java, closing the cycle
- `src/main/java/de/tum/cit/aet/artemis/core/service/AuthorizationCheckService.java` line 26: imports Result.java, closing the cycle
- `src/main/java/de/tum/cit/aet/artemis/core/service/messaging/InstanceMessageReceiveService.java` line 18: imports ParticipantScoreScheduleService.java, closing the cycle

## Sections

| Module | Files | Bug fixes | Structure | Change risk | Knowledge | Rules |
|---|---|---|---|---|---|---|
| `src/main/java/de/tum/cit/aet/artemis/core` | 531 | 129 | 13 | 2 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/exercise` | 248 | 100 | 11 | 1 | 0 | 3 |
| `src/main/webapp/app/programming` | 195 | 74 | 5 | 7 | 0 | 0 |
| `src/main/webapp/app/iris` | 56 | 19 | 4 | 6 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/programming` | 269 | 124 | 5 | 1 | 0 | 3 |
| `src/main/java/de/tum/cit/aet/artemis/exam` | 201 | 59 | 4 | 2 | 1 | 2 |
| `src/main/webapp/app/course` | 157 | 47 | 4 | 4 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/iris` | 261 | 53 | 1 | 4 | 0 | 2 |
| `src/main/webapp/app/foundation` | 112 | 22 | 7 | 0 | 0 | 0 |
| `src/main/webapp/app/modeling` | 40 | 15 | 1 | 6 | 0 | 0 |
| `src/main/webapp/app/exam` | 139 | 35 | 5 | 1 | 0 | 0 |
| `src/main/webapp/app/text` | 36 | 17 | 1 | 5 | 0 | 0 |
| `src/main/webapp/app/fileupload` | 18 | 5 | 1 | 5 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/assessment` | 216 | 73 | 2 | 0 | 0 | 3 |
| `src/main/webapp/app/exercise` | 204 | 73 | 5 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/quiz` | 215 | 55 | 3 | 1 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/account` | 150 | 27 | 3 | 0 | 0 | 2 |
| `src/main/java/de/tum/cit/aet/artemis/course` | 148 | 15 | 3 | 2 | 0 | 0 |
| `src/main/webapp/app/communication` | 119 | 68 | 2 | 2 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/localvc` | 78 | 49 | 1 | 0 | 2 | 1 |
| `src/main/webapp/app/quiz` | 115 | 42 | 2 | 2 | 0 | 0 |
| `src/main/webapp/app/core` | 119 | 28 | 3 | 1 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/modeling` | 49 | 17 | 1 | 2 | 0 | 1 |
| `src/main/webapp/app` | 5 | 12 | 2 | 2 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/lecture` | 149 | 91 | 2 | 0 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/communication` | 152 | 86 | 3 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/atlas` | 216 | 70 | 2 | 0 | 0 | 1 |
| `src/main/webapp/app/lecture` | 81 | 43 | 3 | 0 | 0 | 0 |
| `src/main/webapp/app/assessment` | 71 | 15 | 2 | 1 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/localci` | 101 | 14 | 2 | 0 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/admin` | 144 | 13 | 3 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/fileupload` | 39 | 10 | 1 | 1 | 0 | 1 |
| `src/main/webapp/app/hyperion` | 64 | 3 | 3 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/hyperion` | 411 | 50 | 2 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/buildagent` | 55 | 40 | 1 | 1 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/text` | 55 | 23 | 1 | 1 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/plagiarism` | 71 | 19 | 1 | 0 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/globalsearch` | 103 | 17 | 2 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/tutorialgroup` | 54 | 16 | 1 | 0 | 0 | 1 |
| `src/main/webapp/app/admin` | 127 | 12 | 2 | 0 | 0 | 0 |
| `src/main/webapp/app/editor` | 70 | 5 | 2 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/videosource` | 32 | 0 | 1 | 0 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/lti` | 46 | 49 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/notification` | 164 | 25 | 1 | 0 | 0 | 0 |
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
