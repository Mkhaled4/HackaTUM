# Code quality report: artemis
Analysed commit `1bb1f31906`.

## Fix first

### 1. service/ExamService.java: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 11

`src/main/java/de/tum/cit/aet/artemis/exam/service/ExamService.java` is a 1,258-line, 65-function file and a hotspot, with 65 commits, 11 bug fixes, and 2,273 churn. Its `getStatsForChecklist` method contains substantial counting and aggregation logic (lines 1405–1528).

**Why it matters:** The file’s size, complexity, and change history concentrate maintenance work in one service.
**Suggested action:** Extract per-exercise statistics collection from `getStatsForChecklist` into a focused method or service.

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

### 3. service/QuizExerciseService.java: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 6

`QuizExerciseService.java` is a 1,039-line file with 54 functions and is a hotspot with 42 commits, 2,118 churn, and total CCN of 236. Its `applyShortAnswerSolutionsFromDTOs` method combines validation, removal, and addition of solutions while tracking recalculation at lines 364–423.

**Why it matters:** The file’s size and change history, alongside this method’s multiple responsibilities, make it a clear candidate for focused maintenance.
**Suggested action:** Extract the solution DTO validation and solution-update logic from `applyShortAnswerSolutionsFromDTOs` (lines 364–423) into a dedicated helper or service.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/quiz/service/QuizExerciseService.java` lines 364-436: largest complexity in QuizExerciseService::applyShortAnswerSolutionsFromDTOs

### 4. base-chatbot/iris-base-chatbot.component.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 5

`src/main/webapp/app/iris/overview/base-chatbot/iris-base-chatbot.component.ts` is a god file at 1,216 lines and 191 functions, and its history shows 65 commits with 3,348 lines of churn. The message-handling effect alone contains branching for draft finalization, anchoring, scrolling, and animation (`iris-base-chatbot.component.ts:580-647`).

**Why it matters:** The file’s size, complexity, and repeated changes make this concentrated area difficult to maintain and a likely focus for future fixes.
**Suggested action:** Extract the message-handling effect at `iris-base-chatbot.component.ts:580-647` into a focused unit and test its draft-finalization and scroll branches.

Evidence:
- `src/main/webapp/app/iris/overview/base-chatbot/iris-base-chatbot.component.ts` lines 580-647: largest complexity in (anonymous)

### 5. services/iris-chat.service.ts: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 5

`src/main/webapp/app/iris/overview/services/iris-chat.service.ts` is a 1,038-line file with 140 functions, 53 commits, and 1,895 lines of churn; it is also a dependency hub with fan-in 19 and fan-out 29. Its `next` callback contains several validation and outcome branches (lines 1299–1325), consistent with the reported complexity hotspot.

**Why it matters:** The file’s size, change history, complexity, and dependency connections make it a concentrated maintenance hotspot.
**Suggested action:** Extract the point-out version validation and outcome handling from the `next` callback at lines 1299–1325 into a focused helper.

Evidence:
- `src/main/webapp/app/iris/overview/services/iris-chat.service.ts` lines 1299-1326: largest complexity in next
- `src/main/webapp/app/iris/overview/services/iris-chat.service.ts` lines 1-1: imported by and importing many files

### 6. exam-participation/exam-participation.component.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 5

`src/main/webapp/app/exam/overview/exam-participation/exam-participation.component.ts` is a 1,002-line file with 140 functions, exceeding the 800-line threshold. It is also a hotspot: 43 commits, 1,297 lines of churn, and five bug fixes; `examStarted` handles layout, dates, submission state, and programming subscriptions (lines 518–575).

**Why it matters:** The file’s size and change history make it a concentrated maintenance area, and `examStarted` combines several initialization tasks in one method.
**Suggested action:** Extract submission initialization and programming-subscription setup from `examStarted` (lines 543–575) into a focused helper, preserving the `resumedFromFailedSave` behavior.

Evidence:
- `src/main/webapp/app/exam/overview/exam-participation/exam-participation.component.ts` lines 518-594: largest complexity in examStarted

### 7. participation/quiz-participation.component.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 5

`src/main/webapp/app/quiz/overview/participation/quiz-participation.component.ts` is a refactoring candidate: it has 919 lines and 104 functions, and its history shows 41 commits and 1,262 lines of churn. The nested conditions in `updateLiveHeaderInfo` illustrate decision logic concentrated in the component (`src/main/webapp/app/quiz/overview/participation/quiz-participation.component.ts:1229-1253`).

**Why it matters:** Its size, complexity, and change history make this component a concentrated maintenance hotspot.
**Suggested action:** Extract the live-header decision logic from `updateLiveHeaderInfo` into a focused helper.

Evidence:
- `src/main/webapp/app/quiz/overview/participation/quiz-participation.component.ts` lines 1229-1253: largest complexity in updateLiveHeaderInfo

### 8. web/ExamResource.java: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 5

`src/main/java/de/tum/cit/aet/artemis/exam/web/ExamResource.java` is a 999-line file with 58 functions and a hotspot history of 61 commits, 1,318 churn, and 15 authors. Its `updateExam` method spans validation, persistence, auditing, and follow-up work (lines 305–364), illustrating the responsibilities concentrated in the resource.

**Why it matters:** The file’s size, complexity, and frequent changes make it a clear maintenance hotspot.
**Suggested action:** Extract the post-save audit and exam follow-up work from `updateExam` (lines 345–364) into a focused service method.

Evidence:
- `src/main/java/de/tum/cit/aet/artemis/exam/web/ExamResource.java` lines 305-406: largest complexity in ExamResource::updateExam

### 9. update/programming-exercise-update.component.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 4

`programming-exercise-update.component.ts` is a 1,435-line file with 165 functions, and its history shows 66 commits and 1,827 lines of churn. The excerpt at lines 1541–1598 shows package-name validation handling multiple languages, project types, and import/edit states within the component.

**Why it matters:** The file’s size and change history make it a concentrated maintenance hotspot.
**Suggested action:** Extract package-name validation from `programming-exercise-update.component.ts` into a dedicated validator and add tests for its language and project-type branches.

Evidence:
- `src/main/webapp/app/programming/manage/update/programming-exercise-update.component.ts` lines 1541-1598: largest complexity in validateExercisePackageName

### 10. instructor-and-editor-container/code-editor-instructor-and-editor-container.component.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 2

`code-editor-instructor-and-editor-container.component.ts` is a 914-line component with 103 functions; it has also seen 41 commits and 4,929 lines of churn. Its `navigateToLocation` method handles multiple location types and repository-switch cases (lines 978–1037), adding to the case for focused refactoring.

**Why it matters:** The component combines substantial size and complexity with frequent changes, making it a high-priority place to reduce maintenance burden.
**Suggested action:** Extract the location-specific navigation and repository-switch logic from `navigateToLocation` into a dedicated service or helper.

Evidence:
- `src/main/webapp/app/programming/manage/code-editor/instructor-and-editor-container/code-editor-instructor-and-editor-container.component.ts` lines 978-1053: largest complexity in navigateToLocation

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
| `src/main/java/de/tum/cit/aet/artemis/core` | 531 | 158 | 13 | 2 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/exercise` | 248 | 125 | 11 | 1 | 0 | 3 |
| `src/main/webapp/app/programming` | 195 | 140 | 5 | 7 | 1 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/programming` | 269 | 162 | 5 | 1 | 2 | 3 |
| `src/main/webapp/app/iris` | 56 | 29 | 4 | 6 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/account` | 150 | 35 | 3 | 0 | 4 | 2 |
| `src/main/webapp/app/course` | 157 | 95 | 4 | 4 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/exam` | 201 | 82 | 4 | 2 | 0 | 2 |
| `src/main/webapp/app/exercise` | 204 | 119 | 5 | 0 | 2 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/iris` | 261 | 64 | 1 | 4 | 0 | 2 |
| `src/main/webapp/app/foundation` | 112 | 44 | 7 | 0 | 0 | 0 |
| `src/main/webapp/app/modeling` | 40 | 23 | 1 | 6 | 0 | 0 |
| `src/main/webapp/app/communication` | 119 | 110 | 2 | 2 | 2 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/assessment` | 216 | 89 | 2 | 0 | 1 | 3 |
| `src/main/webapp/app/exam` | 139 | 72 | 5 | 1 | 0 | 0 |
| `src/main/webapp/app/text` | 36 | 27 | 1 | 5 | 0 | 0 |
| `src/main/webapp/app/fileupload` | 18 | 10 | 1 | 5 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/quiz` | 215 | 71 | 3 | 1 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/course` | 148 | 20 | 3 | 2 | 0 | 0 |
| `src/main/webapp/app/core` | 119 | 68 | 3 | 1 | 0 | 0 |
| `src/main/webapp/app/quiz` | 115 | 60 | 2 | 2 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/localvc` | 78 | 55 | 1 | 0 | 2 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/modeling` | 49 | 22 | 1 | 2 | 0 | 1 |
| `src/main/webapp/app` | 5 | 14 | 2 | 2 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/fileupload` | 39 | 12 | 1 | 1 | 1 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/communication` | 152 | 104 | 3 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/lecture` | 149 | 92 | 2 | 0 | 0 | 1 |
| `src/main/java/de/tum/cit/aet/artemis/atlas` | 216 | 79 | 2 | 0 | 0 | 1 |
| `src/main/webapp/app/lecture` | 81 | 71 | 3 | 0 | 0 | 0 |
| `src/main/webapp/app/admin` | 127 | 41 | 2 | 0 | 1 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/plagiarism` | 71 | 28 | 1 | 0 | 1 | 1 |
| `src/main/webapp/app/assessment` | 71 | 25 | 2 | 1 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/admin` | 144 | 19 | 3 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/localci` | 101 | 19 | 2 | 0 | 0 | 1 |
| `src/main/webapp/app/localci` | 28 | 9 | 1 | 0 | 2 | 0 |
| `src/main/webapp/app/hyperion` | 64 | 5 | 3 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/hyperion` | 411 | 69 | 2 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/lti` | 46 | 51 | 1 | 0 | 1 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/buildagent` | 55 | 50 | 1 | 1 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/text` | 55 | 26 | 1 | 1 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/globalsearch` | 103 | 21 | 2 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/tutorialgroup` | 54 | 18 | 1 | 0 | 0 | 1 |
| `src/main/webapp/app/editor` | 70 | 9 | 2 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/videosource` | 32 | 1 | 1 | 0 | 0 | 1 |
| `src/main/webapp/app/atlas` | 85 | 62 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/shared-ui` | 108 | 32 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/notification` | 164 | 31 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/tutorialgroup` | 56 | 30 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/account` | 96 | 19 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/jenkins` | 18 | 10 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/notification` | 21 | 10 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/plagiarism` | 36 | 10 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/athena` | 31 | 7 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/aiworker` | 45 | 5 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis` | 2 | 4 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/calendar` | 10 | 4 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/calendar` | 17 | 4 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/lti` | 12 | 3 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/deimos` | 38 | 1 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/logos` | 4 | 1 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/sharing` | 3 | 1 | 1 | 0 | 0 | 0 |
| `src/main/java/de/tum/cit/aet/artemis/config` | 1 | 0 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/aiworker` | 1 | 0 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/presentation` | 23 | 0 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/shared` | 2 | 0 | 1 | 0 | 0 | 0 |
| `src/main/webapp/app/videosource` | 5 | 0 | 1 | 0 | 0 | 0 |
