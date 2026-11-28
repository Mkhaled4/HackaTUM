# Code quality report: mattermost
Analysed commit `bb89977228`.

## Fix first

### 1. app/post.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 13

`server/channels/app/post.go` is a substantial maintenance hotspot: the findings report 3,629 lines, 156 functions, 109 commits, and 13 bugfixes. `CreatePost` is identified as its most complex function; lines 174–233 already show several distinct checks and deduplication/cache handling.

**Why it matters:** The file’s size, complexity, and change history make it a priority for focused maintenance, though the supplied evidence does not establish a specific defect.
**Suggested action:** Extract one cohesive responsibility from `CreatePost` (lines 174–233) into a separately named helper and add or retain tests for that behavior.

Evidence:
- `server/channels/app/post.go` lines 174-622: largest complexity in CreatePost

### 2. app/channel.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 9

`server/channels/app/channel.go` is a 4,083-line file with 173 functions, including 14 long functions (god-file finding). It is also a hotspot with 97 commits, 9 bug-fix commits, and total cyclomatic complexity of 1,035; `SetChannelMembers` contains member diffing, validation, and batched removal logic at lines 4992–5051.

**Why it matters:** The file’s size and change history, together with the complexity concentrated in `SetChannelMembers`, make it a clear maintenance hotspot.
**Suggested action:** Extract the member-diffing and batch-processing logic from `SetChannelMembers` into focused helper functions in `server/channels/app/channel.go`.

Evidence:
- `server/channels/app/channel.go` lines 4992-5191: largest complexity in SetChannelMembers

### 3. model/config.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 9

`server/public/model/config.go` is a substantial hotspot: it has 4,864 lines and 127 functions, and its history records 176 commits, including 9 bug fixes, by 38 authors. `ServiceSettings.SetDefaults` (lines 549–1127) is identified as the largest-complexity area and contains many sequential defaulting branches.

**Why it matters:** The file’s size, complexity, and change history make it a high-value target for reducing the scope of future changes.
**Suggested action:** Split `SetDefaults` into focused helper functions for groups of related settings, preserving the existing defaults.

Evidence:
- `server/public/model/config.go` lines 549-1127: largest complexity in SetDefaults

### 4. sqlstore/post_store.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 9

`server/channels/store/sqlstore/post_store.go` is a 3,006-line file with 122 functions and a history of 50 commits, including 9 bug-fix commits. In `SaveMultiple` (lines 188–247), validation, burn-on-read handling, and per-channel bookkeeping are interleaved; the file has aggregate cyclomatic complexity 592, with a maximum of 41.

**Why it matters:** The file’s size, complexity, and history of frequent changes make it a concentrated maintenance hotspot.
**Suggested action:** Extract post validation and burn-on-read handling from `SaveMultiple` (`server/channels/store/sqlstore/post_store.go`, lines 196–229) into focused helper functions.

Evidence:
- `server/channels/store/sqlstore/post_store.go` lines 188-368: largest complexity in SaveMultiple

### 5. app/user.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 6

`server/channels/app/user.go` is 2,781 lines with 170 functions; its history records 77 commits, 1,580 churn, 30 authors, and six bugfixes. `UpdateUser` at lines 1566–1625 handles user retrieval and error mapping, username checks, domain restrictions, and email verification.

**Why it matters:** The file combines substantial size and change history with a complex update path that handles several distinct checks.
**Suggested action:** Extract the username, domain, and email validation blocks in `server/channels/app/user.go:1582–1623` into focused helper functions.

Evidence:
- `server/channels/app/user.go` lines 1566-1707: largest complexity in UpdateUser

### 6. sqlstore/channel_store.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 5

`server/channels/store/sqlstore/channel_store.go` is a 3,996-line file with 166 functions, and its history shows 64 commits and 3,023 lines of churn. The `channelSearchQuery` function combines count selection, deletion filters, pagination, and policy joins (lines 3787–3835), illustrating the complexity concentrated in this file.

**Why it matters:** The file’s size, complexity, and frequent changes make it a concentrated maintenance hotspot.
**Suggested action:** Move `channelSearchQuery` into a focused source file, keeping its behavior unchanged.

Evidence:
- `server/channels/store/sqlstore/channel_store.go` lines 3778-3910: largest complexity in channelSearchQuery

### 7. src/client4.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 5

`src/client4.ts` is 4,751 lines—well above the 1,326-line threshold—with 692 functions; its history shows 139 commits and 3,063 lines of churn. In `doFetchWithResponse` (`src/client4.ts:4996-5055`), fetching, response parsing, version and cluster updates, and error handling are handled in one function.

**Why it matters:** The file combines high change activity with substantial complexity, making it a priority for targeted maintenance.
**Suggested action:** Extract response-body parsing from `doFetchWithResponse` (`src/client4.ts:5000-5022`) into a separate helper.

Evidence:
- `webapp/platform/client/src/client4.ts` lines 4996-5060: largest complexity in async

### 8. app/team.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 5

server/channels/app/team.go is a 1,976-line file with 106 functions; its history shows 41 commits, 1,018 lines of churn, and 20 authors. The shown leaveTeam function (server/channels/app/team.go:1264-1318) handles membership and channel lookup, policy-removal audit setup, and channel-removal iteration.

**Why it matters:** The file’s size, churn, and high complexity (total CCN 515, maximum 24) make changes harder to isolate and review.
**Suggested action:** Extract the policy-removal audit setup and deferred logging from leaveTeam into a focused helper, preserving its current behavior.

Evidence:
- `server/channels/app/team.go` lines 1264-1381: largest complexity in leaveTeam

### 9. actions/websocket_actions.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 5

`webapp/channels/src/actions/websocket_actions.ts` is a substantial maintenance hotspot: it has 2,244 lines and 183 functions, and its `handleEvent` dispatcher spans lines 461–827. It has also seen 38 commits, including 5 bug fixes, with 1,649 lines of churn and a maximum function complexity of 97.

**Why it matters:** The file’s size, complexity, and repeated changes make it a focused area for maintenance attention (`webapp/channels/src/actions/websocket_actions.ts:461-827`).
**Suggested action:** Extract event-specific handling from `handleEvent` into smaller modules, starting with one event group from the switch at `webapp/channels/src/actions/websocket_actions.ts:461-520`.

Evidence:
- `webapp/channels/src/actions/websocket_actions.ts` lines 461-827: largest complexity in handleEvent

### 10. model/client4.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 4

Static and history analysis flags `server/public/model/client4.go` as a large, frequently changed hotspot (7,068 lines, 812 functions, 123 commits). `GetUsersForReporting` builds many optional query parameters in one function (`server/public/model/client4.go:2088-2139`), illustrating one area to consider when addressing maintainability.

**Why it matters:** The file’s size and change history make it a reasonable refactoring priority, while the shown function offers a bounded place to start.
**Suggested action:** Extract the optional query-parameter construction in `GetUsersForReporting` into a helper and preserve its current request behavior.

Evidence:
- `server/public/model/client4.go` lines 2088-2139: largest complexity in GetUsersForReporting

## Quick wins

### src/utils and components/post_view depend on each other
`src/utils` and `components/post_view` depend on each other, with 79 imports in the main direction and one in the reverse direction. The reverse dependency is closed by the import of `PostEditedIndicator` in `webapp/channels/src/utils/message_html_to_component.tsx:22`.

**Suggested action:** Decouple `message_html_to_component.tsx` from `PostEditedIndicator` to break the cycle.

Evidence:
- `webapp/channels/src/utils/message_html_to_component.tsx` line 22: imports index.ts, closing the cycle

### src/utils and actions/views depend on each other
The dependency cycle is asymmetric: 31 imports run in one direction and one returns. The return edge is `webapp/channels/src/utils/channel_utils.tsx:15`, which imports `openModal` from `actions/views/modals` and is identified as the edge to cut.

**Suggested action:** Remove or relocate the `openModal` dependency at `webapp/channels/src/utils/channel_utils.tsx:15` to break the cycle.

Evidence:
- `webapp/channels/src/utils/channel_utils.tsx` line 15: imports modals.ts, closing the cycle

### channels/jobs and channels/app depend on each other
A dependency cycle exists between `server/channels/jobs` and `server/channels/app`. `server/channels/jobs/import_process` imports `server/channels/app/imports` at line 1; the analysis reports 29 imports in the main direction and one in the reverse direction.

**Suggested action:** Remove or redirect the import from `server/channels/jobs/import_process` to `server/channels/app/imports` at line 1.

Evidence:
- `server/channels/jobs/import_process` line 1: imports imports, closing the cycle

### types/store and src/actions depend on each other
The dependency graph has a cycle between `webapp/channels/src/types/store` and `webapp/channels/src/actions`, with 28 imports in the main direction and one in the reverse direction. The identified edge closing the cycle is the type-only import in `webapp/channels/src/types/store/plugins.ts:23`.

**Suggested action:** Remove or replace the import of `NewPostMessageProps` from `actions/new_post` in `webapp/channels/src/types/store/plugins.ts:23`.

Evidence:
- `webapp/channels/src/types/store/plugins.ts` line 23: imports new_post.ts, closing the cycle

### src/utils and components/widgets depend on each other
There is a dependency cycle between `src/utils` and `components/widgets`, with 21 imports in the main direction and one in the reverse direction. The identified back-edge is the type-only import at `webapp/channels/src/utils/notification_sounds.tsx:9` from `react_select_item.tsx`.

**Suggested action:** Move `SelectOption` to a shared module outside these areas and update the import at `webapp/channels/src/utils/notification_sounds.tsx:9`.

Evidence:
- `webapp/channels/src/utils/notification_sounds.tsx` line 9: imports react_select_item.tsx, closing the cycle

## Sections

| Module | Files | Bug fixes | Structure | Change risk | Knowledge | Rules |
|---|---|---|---|---|---|---|
| `server/channels/app` | 366 | 206 | 9 | 13 | 1 | 0 |
| `webapp/channels/src/utils` | 90 | 33 | 13 | 4 | 2 | 0 |
| `webapp/channels/src/packages/mattermost-redux` | 226 | 57 | 8 | 6 | 0 | 0 |
| `server/public/model` | 222 | 54 | 3 | 9 | 0 | 0 |
| `server/channels/store` | 120 | 58 | 6 | 4 | 0 | 1 |
| `webapp/channels/src/actions` | 27 | 16 | 9 | 2 | 0 | 0 |
| `webapp/channels/src/components/admin_console` | 601 | 157 | 9 | 1 | 0 | 0 |
| `server/channels/api4` | 102 | 84 | 2 | 3 | 0 | 0 |
| `webapp/platform/client/src` | 8 | 12 | 1 | 4 | 0 | 0 |
| `webapp/channels/src/components/apps_form` | 18 | 10 | 1 | 3 | 1 | 0 |
| `webapp/platform/types/src` | 64 | 10 | 1 | 4 | 0 | 0 |
| `webapp/channels/src/actions/views` | 23 | 9 | 5 | 0 | 0 | 0 |
| `webapp/channels/src/types/store` | 8 | 2 | 4 | 1 | 0 | 0 |
| `webapp/channels/src/components/post_view` | 106 | 35 | 3 | 0 | 1 | 0 |
| `webapp/channels/src/components/widgets` | 139 | 29 | 4 | 0 | 0 | 0 |
| `webapp/channels/src/selectors` | 22 | 8 | 4 | 0 | 0 | 0 |
| `webapp/channels/src/components` | 52 | 21 | 3 | 0 | 0 | 0 |
| `webapp/channels/src/components/common` | 136 | 7 | 3 | 0 | 0 | 0 |
| `server/channels/jobs` | 60 | 16 | 2 | 0 | 0 | 0 |
| `webapp/channels/src/components/integrations` | 59 | 16 | 2 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_settings_modal` | 16 | 14 | 2 | 0 | 0 | 0 |
| `webapp/channels/src/components/post` | 7 | 10 | 2 | 0 | 0 | 0 |
| `server/config` | 14 | 6 | 0 | 2 | 0 | 0 |
| `server/public/plugin` | 31 | 6 | 2 | 0 | 0 | 0 |
| `webapp/channels/src/components/dialog_router` | 3 | 5 | 1 | 1 | 0 | 0 |
| `webapp/channels/src/components/property_fields` | 24 | 4 | 2 | 0 | 0 | 0 |
| `server/enterprise/metrics` | 3 | 2 | 1 | 1 | 0 | 0 |
| `webapp/channels/src/components/backstage` | 8 | 2 | 2 | 0 | 0 | 0 |
| `webapp/channels/src/plugins` | 15 | 2 | 1 | 1 | 0 | 0 |
| `webapp/channels/src/reducers/plugins` | 1 | 1 | 1 | 1 | 0 | 0 |
| `webapp/channels/src/hooks` | 13 | 0 | 2 | 0 | 0 | 0 |
| `webapp/channels/src/components/advanced_text_editor` | 58 | 50 | 1 | 0 | 0 | 0 |
| `server/platform/services` | 49 | 26 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/sidebar` | 48 | 23 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/threading` | 39 | 22 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/user_settings` | 61 | 20 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/new_search` | 11 | 18 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/suggestion` | 33 | 18 | 1 | 0 | 0 | 0 |
| `server/enterprise/elasticsearch` | 25 | 16 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/drafts` | 28 | 14 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/team_settings` | 19 | 14 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/invitation_modal` | 10 | 12 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_attributes` | 15 | 11 | 1 | 0 | 0 | 0 |
| `server/public/shared` | 36 | 10 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/view_user_group_modal` | 8 | 9 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_bookmarks` | 20 | 8 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/menu` | 13 | 8 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/profile_popover` | 27 | 8 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/emoji_picker` | 19 | 7 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/file_preview_modal` | 12 | 7 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/user_groups_modal` | 7 | 7 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_header` | 11 | 6 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/file_attachment_list` | 10 | 6 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/post_markdown` | 3 | 6 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/announcement_bar` | 28 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_invite_modal` | 6 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/channel_view` | 5 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/dot_menu` | 3 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/properties_card_view` | 12 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/selectors/views` | 17 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/utils/markdown` | 9 | 5 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/add_users_to_group_modal` | 2 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/file_attachment` | 5 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/markdown` | 2 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/more_direct_channels` | 9 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/new_channel_modal` | 1 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/onboarding_tasks` | 6 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/search` | 3 | 4 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/search_results` | 11 | 4 | 1 | 0 | 0 | 0 |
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
| `webapp/channels/src/components/keyboard_shortcuts` | 4 | 2 | 1 | 0 | 0 | 0 |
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
| `webapp/channels/src/components/update_user_group_modal` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/user_account_menu` | 13 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/youtube_video` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/plugins/call_button` | 2 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/plugins/pluggable` | 3 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/utils/performance_telemetry` | 5 | 2 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/add_groups_to_channel_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/add_user_to_group_multiselect` | 3 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/add_users_to_team_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/at_mention` | 3 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/audit_table` | 10 | 1 | 1 | 0 | 0 | 0 |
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
| `webapp/channels/src/components/latex_block` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/leave_team_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/markdown_image` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/member_list_team` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/no_results_indicator` | 3 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/plugin_link_tooltip` | 1 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/plugin_marketplace` | 8 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/reset_status_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/resizable_sidebar` | 5 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/scroll_to_bottom_toast` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/search_bar` | 1 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/search_results_header` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/single_image_view` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/team_groups_manage_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/team_members_dropdown` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/team_selector_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/team_settings_modal` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/toast_wrapper` | 2 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/tours` | 14 | 1 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/plugins/channel_header_plug` | 2 | 1 | 1 | 0 | 0 | 0 |
| `server/public/utils` | 7 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/audio_video_preview` | 2 | 0 | 1 | 0 | 0 | 0 |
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
| `webapp/channels/src/components/learn_more_trial_modal` | 3 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/leave_channel_modal` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/markdown_image_expand` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/markdown_phone_link` | 1 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/markdown_view_toggle` | 3 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/modal_controller` | 2 | 0 | 1 | 0 | 0 | 0 |
| `webapp/channels/src/components/new_replies_banner` | 2 | 0 | 1 | 0 | 0 | 0 |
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
