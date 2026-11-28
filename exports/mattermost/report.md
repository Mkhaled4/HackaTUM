# Code quality report: mattermost
Analysed commit `bb89977228`.

## Fix first

### 1. [P1] app/post.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 32 (high-impact: 27; by type: {'security': 17, 'data': 9, 'concurrency': 1, 'ui': 3, 'other': 2})

Treat `server/channels/app/post.go` as a P1 maintenance hotspot: it is 3,629 lines with 156 functions, and its history includes 109 commits and 12 bug fixes. `CreatePost` illustrates the concentration of responsibilities, handling validation, deduplication, and pending-ID cache cleanup in lines 174–220.

**Why it matters:** The file combines substantial complexity with a history of fixes across security, data, concurrency, and UI categories, making focused changes harder to assess.
**Suggested action:** Extract the pending-post-ID cache lifecycle at `server/channels/app/post.go:201–220` into a helper and add focused tests for its success and error paths.

Evidence:
- `server/channels/app/post.go` lines 174-622: Split the file by responsibility; start by moving CreatePost into its own class or module

### 2. [P1] app/user.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 30 (high-impact: 26; by type: {'security': 15, 'crash': 2, 'data': 7, 'concurrency': 2, 'performance': 2, 'ui': 1, 'other': 1})

`server/channels/app/user.go` is a 2,781-line file with 170 functions, and its history shows 77 commits, 1,580 lines of churn, and six bug-fix commits (analysis facts). `UpdateUser` is identified as the largest complexity hotspot; the shown code combines account lookup, username checks, email-domain validation, and email-verification handling (`server/channels/app/user.go:1566-1623`).

**Why it matters:** Concentrating complex validation in a frequently changed file makes this code a priority for maintainability work, and the history records two high-impact bugs (analysis facts).
**Suggested action:** Refactor `UpdateUser` by extracting its username and email validation blocks into focused helper functions (`server/channels/app/user.go:1582-1623`).

Evidence:
- `server/channels/app/user.go` lines 1566-1707: Split the file by responsibility; start by moving UpdateUser into its own class or module

### 3. [P1] app/channel.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 27 (high-impact: 20; by type: {'security': 12, 'crash': 1, 'data': 6, 'concurrency': 1, 'performance': 2, 'ui': 2, 'other': 3})

`server/channels/app/channel.go` is a P1 hotspot: it has 4,083 lines, 173 functions, and has seen 97 commits with 3,183 lines of churn. `SetChannelMembers` illustrates the concentration of responsibilities, handling membership differences, validation, and batched removals (`server/channels/app/channel.go:4992-5051`).

**Why it matters:** The file’s size, complexity, and history of bug-fix changes make it a higher-risk area to modify.
**Suggested action:** Refactor `SetChannelMembers` into focused helpers for calculating membership changes, validating the request, and processing batches.

Evidence:
- `server/channels/app/channel.go` lines 4992-5191: Split the file by responsibility; start by moving SetChannelMembers into its own class or module

### 4. [P1] model/config.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 23 (high-impact: 15; by type: {'security': 10, 'crash': 3, 'data': 2, 'performance': 3, 'ui': 1, 'other': 4})

`server/public/model/config.go` is a substantial maintenance hotspot: it has 4,864 lines, 127 functions, and 16 long functions, against a 1,326-line threshold. Its history records 176 commits, 9 bug fixes, and 6 high-impact bugs; `SetDefaults` spans lines 549–1127, with default-setting logic visible at lines 549–608.

**Why it matters:** The file’s size and change history, including security and crash bug fixes, make it a high-priority candidate for maintainability work.
**Suggested action:** Extract the default assignments in `ServiceSettings.SetDefaults` (`server/public/model/config.go:549–608`) into focused helper functions, preserving the existing behavior.

Evidence:
- `server/public/model/config.go` lines 549-1127: Split the file by responsibility; start by moving SetDefaults into its own class or module

### 5. [P1] api4/channel.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 15 (high-impact: 15; by type: {'security': 12, 'crash': 1, 'data': 2})

`server/channels/api4/channel.go` is a 2,910-line file with 73 functions, and history identifies it as a frequent-change hotspot (70 commits, 3 bug fixes). Its `patchChannel` handler combines request parsing, auditing, change detection, feature checks, and permission checks in one flow (`server/channels/api4/channel.go:550-609`).

**Why it matters:** The file’s size and change history, alongside the branching in `patchChannel` (`server/channels/api4/channel.go:575-607`), make this a high-priority maintainability target.
**Suggested action:** Refactor `patchChannel` into focused helpers for change validation and discoverability checks, keeping behavior unchanged.

Evidence:
- `server/channels/api4/channel.go` lines 550-750: Split the file by responsibility; start by moving patchChannel into its own class or module

### 6. [P2] api4/post.go: hotspot
Dimensions: change_risk · bug-fix commits: 17 (high-impact: 17; by type: {'security': 13, 'crash': 1, 'data': 3})

`server/channels/api4/post.go` is a P2 hotspot: it has 65 commits, 1,725 lines of churn, and 6 bug-fix commits, while the file contains 1,660 NLOC. Its most complex function, `getPostThread` (complexity 36), handles several query-parameter validation branches in `server/channels/api4/post.go:905-961`.

**Why it matters:** The combination of frequent changes and high complexity makes this function a useful maintenance target, though the supplied evidence does not identify a specific defect in it.
**Suggested action:** Extract the query-parameter parsing and validation in `server/channels/api4/post.go:911-961` into a helper and add tests for its validation cases.

Evidence:
- `server/channels/api4/post.go` lines 905-1061: Split getPostThread into smaller functions and add tests before the next change

### 7. [P2] model/config.go and src/config.ts change together without an import
Dimensions: change_risk · bug-fix commits: 23 (high-impact: 15; by type: {'security': 11, 'crash': 3, 'data': 2, 'performance': 5, 'ui': 2, 'other': 5})

Git history reports that `server/public/model/config.go` and `webapp/platform/types/src/config.ts` changed together 60 times. Static analysis found no dependency between them, and the provided excerpts contain only copyright headers (both at line 1), so they do not show what links the changes.

**Why it matters:** Repeated coordinated changes without a detected dependency may indicate a relationship that is not explicit in the code.
**Suggested action:** Review representative commits that changed both files to identify and document the shared contract, if one exists.

Evidence:
- `server/public/model/config.go` lines 1-1: Changed together 60 times without importing each other: look for duplicated logic or an implicit contract with config.ts and extract it
- `webapp/platform/types/src/config.ts` lines 1-1: Changed together 60 times without importing each other: look for duplicated logic or an implicit contract with config.go and extract it

### 8. [P2] api4/user.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 18 (high-impact: 14; by type: {'security': 12, 'data': 2, 'performance': 1, 'ui': 3})

`server/channels/api4/user.go` is a substantial maintenance hotspot: it has 3,551 lines and 87 functions, with 77 commits and 1,911 lines of churn. The `getUsers` handler alone validates many query-parameter combinations (`server/channels/api4/user.go:852-910`), illustrating the complexity concentrated in the file.

**Why it matters:** Frequent changes across a large, complex file can make future modifications harder to isolate and review.
**Suggested action:** Extract `getUsers` query parsing and sort-parameter validation from `server/channels/api4/user.go:852-910` into focused helper functions.

Evidence:
- `server/channels/api4/user.go` lines 852-1184: Split the file by responsibility; start by moving getUsers into its own class or module

### 9. [P2] sqlstore/post_store.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 16 (high-impact: 14; by type: {'security': 1, 'crash': 1, 'data': 12, 'performance': 2})

`server/channels/store/sqlstore/post_store.go` is a 3,006-line file with 122 functions, and its history shows 50 commits, 2,672 lines of churn, and 9 bug fixes. `SaveMultiple` contains validation, burn-on-read handling, and per-channel aggregation logic in its opening section (lines 188–247), making it a concrete candidate for decomposition.

**Why it matters:** The file is both large and frequently changed, with 9 recorded bug fixes, so concentrated complexity can make future changes harder to review.
**Suggested action:** Extract the input-validation and burn-on-read handling in `SaveMultiple` into a helper in `server/channels/store/sqlstore/post_store.go` (lines 196–229).

Evidence:
- `server/channels/store/sqlstore/post_store.go` lines 188-368: Split the file by responsibility; start by moving SaveMultiple into its own class or module

### 10. [P2] sqlstore/channel_store.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 18 (high-impact: 13; by type: {'security': 1, 'data': 11, 'concurrency': 1, 'performance': 4, 'other': 1})

`server/channels/store/sqlstore/channel_store.go` is a P2 hotspot: it has 3,996 lines, 166 functions, and 64 commits, including 5 bug fixes. In `channelSearchQuery` (lines 3778–3837), one function builds the select, joins, pagination, and policy filters, illustrating the file’s concentrated responsibilities.

**Why it matters:** The file’s size, complexity, and history of bug fixes make it a high-risk area for future changes.
**Suggested action:** Extract the policy-filter and pagination logic from `channelSearchQuery` into focused helper functions.

Evidence:
- `server/channels/store/sqlstore/channel_store.go` lines 3778-3910: Split the file by responsibility; start by moving channelSearchQuery into its own class or module

## Quick wins

### src/utils and components/post_view depend on each other
The dependency graph contains a cycle between `src/utils` and `components/post_view`. The import in `webapp/channels/src/utils/message_html_to_component.tsx:22` is identified as the edge that closes it; the graph has 79 imports in the main direction and one in the back direction.

**Suggested action:** Refactor `message_html_to_component.tsx` to remove its import of `PostEditedIndicator` from `components/post_view/post_edited_indicator` at line 22.

Evidence:
- `webapp/channels/src/utils/message_html_to_component.tsx` line 22: Remove this import so src/utils no longer depends on components/post_view; move what it needs into src/utils or a shared module

### src/utils and actions/views depend on each other
`src/utils` and `actions/views` form a dependency cycle, with 31 imports in one direction and one in the reverse direction. The reverse dependency is `channel_utils.tsx:15`, which imports `openModal` from `actions/views/modals`.

**Suggested action:** Remove or restructure the `openModal` dependency at `webapp/channels/src/utils/channel_utils.tsx:15` to break the cycle.

Evidence:
- `webapp/channels/src/utils/channel_utils.tsx` line 15: Remove this import so src/utils no longer depends on actions/views; move what it needs into src/utils or a shared module

### channels/jobs and channels/app depend on each other
`server/channels/jobs/import_process` imports `server/channels/app/imports` (line 1), closing a dependency cycle between `channels/jobs` and `channels/app`. The evidence reports 29 imports in the main direction and one in the reverse direction.

**Suggested action:** Remove or redirect the import from `server/channels/jobs/import_process` to `server/channels/app/imports`.

Evidence:
- `server/channels/jobs/import_process` line 1: Remove this import so channels/jobs no longer depends on channels/app; move what it needs into channels/jobs or a shared module

### types/store and src/actions depend on each other
`types/store` and `src/actions` form a dependency cycle, with 28 imports in one direction and one in the other. The cycle-closing import is `NewPostMessageProps` in `webapp/channels/src/types/store/plugins.ts:23`, which imports from `actions/new_post`.

**Suggested action:** Move `NewPostMessageProps` to a shared types module and update `webapp/channels/src/types/store/plugins.ts:23` to import it from there.

Evidence:
- `webapp/channels/src/types/store/plugins.ts` line 23: Remove this import so types/store no longer depends on src/actions; move what it needs into types/store or a shared module

### src/utils and components/widgets depend on each other
The reported dependency cycle is primarily from `src/utils` to `components/widgets` (21 imports versus 1 back-direction import). `webapp/channels/src/utils/notification_sounds.tsx:9` closes the cycle by importing `SelectOption` from `react_select_item.tsx`.

**Suggested action:** Move `SelectOption` to a module that does not depend on widgets, then update the import at `webapp/channels/src/utils/notification_sounds.tsx:9`.

Evidence:
- `webapp/channels/src/utils/notification_sounds.tsx` line 9: Remove this import so src/utils no longer depends on components/widgets; move what it needs into src/utils or a shared module

## Sections

| Module | Files | Bug fixes | Structure | Change risk | Knowledge | Rules |
|---|---|---|---|---|---|---|
| `server/channels/app` | 366 | 190 | 9 | 13 | 1 | 0 |
| `webapp/channels/src/utils` | 90 | 33 | 13 | 2 | 1 | 0 |
| `webapp/channels/src/components/admin_console` | 601 | 132 | 9 | 3 | 1 | 0 |
| `server/channels/store` | 120 | 58 | 6 | 6 | 0 | 1 |
| `server/public/model` | 222 | 50 | 3 | 9 | 0 | 0 |
| `webapp/channels/src/actions` | 27 | 15 | 9 | 2 | 0 | 0 |
| `webapp/channels/src/packages/mattermost-redux` | 226 | 56 | 8 | 0 | 0 | 0 |
| `webapp/platform/types/src` | 64 | 10 | 1 | 6 | 1 | 0 |
| `server/channels/api4` | 102 | 81 | 2 | 3 | 1 | 0 |
| `webapp/channels/src/actions/views` | 23 | 9 | 5 | 0 | 0 | 0 |
| `webapp/channels/src/components/widgets` | 139 | 28 | 4 | 0 | 0 | 0 |
| `webapp/channels/src/selectors` | 22 | 8 | 4 | 0 | 0 | 0 |
| `webapp/channels/src/types/store` | 8 | 2 | 4 | 0 | 0 | 0 |
| `webapp/channels/src/components/post_view` | 106 | 35 | 3 | 0 | 0 | 0 |
| `server/platform/services` | 49 | 26 | 1 | 2 | 0 | 0 |
| `webapp/channels/src/components` | 52 | 18 | 3 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_settings_modal` | 16 | 13 | 2 | 0 | 1 | 0 |
| `webapp/platform/client/src` | 8 | 12 | 1 | 2 | 0 | 0 |
| `webapp/channels/src/components/common` | 136 | 7 | 3 | 0 | 0 | 0 |
| `webapp/channels/src/components/user_settings` | 61 | 19 | 1 | 1 | 0 | 0 |
| `server/channels/jobs` | 60 | 16 | 2 | 0 | 0 | 0 |
| `webapp/channels/src/components/team_settings` | 19 | 13 | 1 | 1 | 0 | 0 |
| `webapp/channels/src/components/integrations` | 59 | 11 | 2 | 0 | 0 | 0 |
| `webapp/channels/src/components/apps_form` | 18 | 10 | 1 | 1 | 0 | 0 |
| `webapp/channels/src/components/post` | 7 | 10 | 2 | 0 | 0 | 0 |
| `webapp/channels/src/components/profile_popover` | 27 | 8 | 1 | 1 | 0 | 0 |
| `server/config` | 14 | 5 | 0 | 2 | 0 | 0 |
| `server/public/plugin` | 31 | 4 | 2 | 0 | 0 | 0 |
| `webapp/channels/src/components/property_fields` | 24 | 4 | 2 | 0 | 0 | 0 |
| `server/enterprise/metrics` | 3 | 2 | 1 | 1 | 0 | 0 |
| `webapp/channels/src/components/backstage` | 8 | 2 | 2 | 0 | 0 | 0 |
| `webapp/channels/src/plugins` | 15 | 2 | 1 | 1 | 0 | 0 |
| `webapp/channels/src/utils/performance_telemetry` | 5 | 2 | 1 | 1 | 0 | 0 |
| `webapp/channels/src/reducers/plugins` | 1 | 1 | 1 | 1 | 0 | 0 |
| `webapp/channels/src/hooks` | 13 | 0 | 2 | 0 | 0 | 0 |
| `webapp/channels/src/components/advanced_text_editor` | 58 | 46 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/sidebar` | 48 | 23 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/threading` | 39 | 20 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/suggestion` | 33 | 17 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/new_search` | 11 | 16 | 1 | 0 | 0 | 0 |
| `server/enterprise/elasticsearch` | 25 | 15 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/drafts` | 28 | 12 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_attributes` | 15 | 11 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/invitation_modal` | 10 | 11 | 1 | 0 | 0 | 0 |
| `server/public/shared` | 36 | 10 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/view_user_group_modal` | 8 | 9 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_bookmarks` | 20 | 8 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/menu` | 13 | 8 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/emoji_picker` | 19 | 7 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/file_preview_modal` | 12 | 7 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/user_groups_modal` | 7 | 7 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_header` | 11 | 6 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/file_attachment_list` | 10 | 6 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/post_markdown` | 3 | 6 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/announcement_bar` | 28 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_invite_modal` | 6 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_view` | 5 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/dialog_router` | 3 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/dot_menu` | 3 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/properties_card_view` | 12 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/selectors/views` | 17 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/utils/markdown` | 9 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/add_users_to_group_modal` | 2 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/file_attachment` | 5 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/login` | 4 | 4 | 0 | 1 | 0 | 0 |
| `webapp/channels/src/components/markdown` | 2 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/more_direct_channels` | 9 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/onboarding_tasks` | 6 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/search` | 3 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/team_sidebar` | 4 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/unreads_status_handler` | 2 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/user_group_popover` | 6 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/actions_menu` | 8 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/add_groups_to_team_modal` | 2 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/advanced_create_post` | 3 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_header_menu` | 27 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/edit_post` | 2 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/emoji` | 10 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/file_search_results` | 2 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/forward_post_modal` | 4 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/move_thread_modal` | 2 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/new_channel_modal` | 1 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/search_results` | 11 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/team_members_modal` | 2 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/utils/popouts` | 6 | 3 | 1 | 0 | 0 | 0 |
| `webapp/channels/src` | 3 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/about_build_modal` | 3 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/add_user_to_channel_modal` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/app_bar` | 5 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/browse_channels` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_banner` | 1 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_notifications_modal` | 4 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_selector_modal` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/create_user_groups_modal` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/date_picker` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/datetime_input` | 1 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/delete_channel_modal` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/file_preview` | 3 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/file_upload` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/msg_typing` | 3 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/multiselect` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/permalink_view` | 3 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/post_priority` | 5 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/post_reminder_custom_time_picker_modal` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/product_rail` | 3 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/profile_picture` | 1 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/quick_switch_modal` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/settings_sidebar` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/start_trial_form_modal` | 3 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/unarchive_channel_modal` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/user_account_menu` | 13 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/youtube_video` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/plugins/call_button` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/plugins/pluggable` | 3 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/add_groups_to_channel_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/add_user_to_group_multiselect` | 3 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/add_users_to_team_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/at_mention` | 3 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_name_form_field` | 1 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/commercial_support_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/custom_status` | 6 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/date_time_picker_modal` | 1 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/delete_post_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/dnd_custom_time_picker_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/edit_category_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/edit_channel_header_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/edit_channel_purpose_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/edit_scheduled_post` | 3 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/keyboard_shortcuts` | 4 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/leave_team_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/markdown_image` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/member_list_team` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/plugin_link_tooltip` | 1 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/plugin_marketplace` | 8 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/reset_status_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/resizable_sidebar` | 5 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/scroll_to_bottom_toast` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/search_bar` | 1 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/search_results_header` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/signup` | 1 | 1 | 0 | 1 | 0 | 0 |
| `webapp/channels/src/components/single_image_view` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/team_groups_manage_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/team_members_dropdown` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/team_selector_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/team_settings_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/toast_wrapper` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/tours` | 14 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/update_user_group_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/plugins/channel_header_plug` | 2 | 1 | 1 | 0 | 0 | 0 |
| `server/public/utils` | 7 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/audio_video_preview` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/audit_table` | 10 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/block_renderer` | 20 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/burn_on_read` | 5 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/burn_on_read_confirmation_modal` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/call_options_menu` | 5 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/center_message_lock` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_groups_manage_modal` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_intro_renderer` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_move_to_sub_menu` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_select` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_type_icon` | 7 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/cloud_fetch_error` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/code_block` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/confirm_modal_redux` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/convert_gm_to_channel_modal` | 5 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/data_prefetch` | 3 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/entity_mention` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/external_image` | 3 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/feature_restricted_modal` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/file_info_preview` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/flag_message_modal` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/get_public_link_modal` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/global_classification_banner` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/global_header` | 32 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/hint-toast` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/inline_action_button` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/inline_entity_link` | 4 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/latex_block` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/learn_more_trial_modal` | 3 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/leave_channel_modal` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/markdown_image_expand` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/markdown_phone_link` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/markdown_view_toggle` | 3 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/modal_controller` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/new_replies_banner` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/no_results_indicator` | 3 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/notify_admin_cta` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/payment_form` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/permissions_gates` | 5 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/post_attributes` | 14 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/post_emoji` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/post_profile_picture` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/remove_flagged_message_confirmation_modal` | 14 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/request_join_channel_modal` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/rhs_search_popout` | 3 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/root_post_divider` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/search_hint` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/searchable_user_list` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/shortcut_sequence` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/system_notice` | 4 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/textbox` | 3 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/thread_popout` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/three_days_left_trial_modal` | 3 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/timestamp` | 4 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/toast` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/trial_benefits_modal` | 3 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/user_list_row` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/user_profile` | 3 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/plugins/settings_schema` | 4 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/reducers` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/reducers/views` | 24 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/store` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/stores` | 4 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/types/plugins` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/utils/plugins` | 3 | 0 | 1 | 0 | 0 | 0 |
