# Code quality report: superset
Analysed commit `7810ec116b`.

## Fix first

### 1. models/helpers.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 125

`superset/models/helpers.py` is a 5,500-line, 245-function file and a high-churn hotspot, with 180 commits, 125 bugfixes, and 8,814 lines of churn. It is also a dependency hub (fan-in 56, fan-out 32); its most complex method, `get_sqla_query`, spans lines 6970–8595 and has complexity-related lint suppressions at line 6970.

**Why it matters:** Frequent bug-fix activity and many dependencies make changes in this complex file more consequential to maintain.
**Suggested action:** Begin by extracting focused helper functions from `get_sqla_query` in `superset/models/helpers.py` (lines 6970–8595).

Evidence:
- `superset/models/helpers.py` lines 6970-8595: largest complexity in get_sqla_query
- `superset/models/helpers.py` lines 1-1: imported by and importing many files

### 2. security/manager.py: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 100

`superset/security/manager.py` is a maintenance hotspot: it has 4,648 NLOC and 241 functions, and its largest-complexity method, `raise_for_access`, spans many resource types and policy options (`superset/security/manager.py:5829-5888`). The method’s `C901` and multiple “too many” suppressions at lines 5829-5830 reinforce the complexity finding.

**Why it matters:** Concentrating access checks for several resource types and policy options makes authorization changes harder to isolate and review.
**Suggested action:** Extract the resource-specific access-check branches from `raise_for_access` into focused helper methods, starting with the branches handled by that method.

Evidence:
- `superset/security/manager.py` lines 5829-6616: largest complexity in raise_for_access

### 3. sql/parse.py: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 68

`superset/sql/parse.py` is a 2,433-line file with 193 functions; its history shows 110 commits, 68 bugfixes, 6,324 lines of churn, and 34 authors. The code identifies `tokenize_kql` as the largest-complexity area, where string-state transitions, termination checks, and token emission are handled together (`superset/sql/parse.py:3254–3312`).

**Why it matters:** The file’s size, complexity, and change history make it a concentrated maintenance hotspot.
**Suggested action:** Extract the KQL scanning logic from `tokenize_kql` into a dedicated module.

Evidence:
- `superset/sql/parse.py` lines 3254-3312: largest complexity in tokenize_kql

### 4. chart/schemas.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 66

`superset/mcp_service/chart/schemas.py` is a substantial maintenance hotspot: it has 6,243 lines, 157 functions, and the history analysis records 130 commits and 66 bug fixes. The supplied code shows `adapt_native_form_data` handling several kinds of normalization and validation in one method (`superset/mcp_service/chart/schemas.py:5238-5297`), while the dependency analysis identifies the file as a hub with fan-in 60 and fan-out 20.

**Why it matters:** Changes to a large, frequently modified dependency hub may require careful regression testing because many parts of the repository depend on it.
**Suggested action:** Extract the key-normalization loops at `superset/mcp_service/chart/schemas.py:5276-5297` into a focused helper and add or retain tests for their behavior.

Evidence:
- `superset/mcp_service/chart/schemas.py` lines 5238-5513: largest complexity in adapt_native_form_data
- `superset/mcp_service/chart/schemas.py` lines 1-1: imported by and importing many files

### 5. sqla/models.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 66

Treat `superset/connectors/sqla/models.py` as a high-priority maintainability target: the supplied analysis reports 2,527 lines, 153 functions, 123 commits, 66 bugfixes, and fan-in/fan-out of 135/24. Its `data_for_slices` method gathers metric and column dependencies across multiple form-data paths (`superset/connectors/sqla/models.py:943-1002`).

**Why it matters:** The file’s reported dependency-hub status and change history make it a concentrated maintenance concern, while changes to it may affect many dependents.
**Suggested action:** Refactor `data_for_slices` into focused helper methods, keeping its behavior covered by tests.

Evidence:
- `superset/connectors/sqla/models.py` lines 943-1082: largest complexity in data_for_slices
- `superset/connectors/sqla/models.py` lines 1-1: imported by and importing many files

### 6. db_engine_specs/base.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 66

`superset/db_engine_specs/base.py` is a 2,117-line file with 156 functions, and its history shows 128 commits, 66 bug fixes, and 3,058 lines of churn. `fetch_data` handles cursor setup, result-set checks, fetching, value normalization, and exception mapping in one method (lines 1806–1849).

**Why it matters:** With 89 incoming dependencies and 20 outgoing dependencies, changes to this frequently modified file can affect many parts of the codebase.
**Suggested action:** Extract the column-mutator normalization block from `fetch_data` (lines 1826–1845) into a separate helper.

Evidence:
- `superset/db_engine_specs/base.py` lines 1806-1849: largest complexity in fetch_data
- `superset/db_engine_specs/base.py` lines 1-1: imported by and importing many files

### 7. dashboards/api.py: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 59

`superset/dashboards/api.py` is 2,127 lines with 53 functions; its history records 105 commits, 59 bugfixes, and 3,600 lines of churn. Its largest-complexity function, `cache_dashboard_screenshot`, spans lines 2398–2819 and is marked `noqa: C901`.

**Why it matters:** The large, frequently changed module contains a 422-line high-complexity endpoint, concentrating maintenance risk in one file.
**Suggested action:** Extract the screenshot-caching logic from `cache_dashboard_screenshot` (`superset/dashboards/api.py:2398–2819`) into a dedicated service module while preserving endpoint behavior.

Evidence:
- `superset/dashboards/api.py` lines 2398-2819: largest complexity in cache_dashboard_screenshot

### 8. Timeseries/transformProps.ts: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 58

`superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts` is a large, complex hotspot: it has 1,819 lines and 90 functions, with 95 commits and 58 bug-fix commits. The main `transformProps` function spans lines 373–2278, and the analysis reports a maximum function complexity of 185.

**Why it matters:** Its size and history of frequent changes make this file a concentrated maintenance concern.
**Suggested action:** Extract cohesive parts of `transformProps` (lines 373–2278) into focused helper modules.

Evidence:
- `superset-frontend/plugins/plugin-chart-echarts/src/Timeseries/transformProps.ts` lines 373-2278: largest complexity in transformProps

### 9. dashboard/schemas.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 44

Static and history findings identify `superset/mcp_service/dashboard/schemas.py` as a 3,237-line, 78-function file with 86 commits, 44 bugfixes, and fan-in/fan-out of 22/23. The `redact_filter_state_data_model_metadata` function at lines 2360–2452 illustrates the file’s complexity, with multiple validation and filtering branches.

**Why it matters:** The file’s size, change history, and dependency counts make it a strong candidate for focused maintainability work.
**Suggested action:** Extract `redact_filter_state_data_model_metadata` and its supporting logic from `superset/mcp_service/dashboard/schemas.py` into a dedicated module, preserving its existing interface.

Evidence:
- `superset/mcp_service/dashboard/schemas.py` lines 2360-2452: largest complexity in redact_filter_state_data_model_metadata
- `superset/mcp_service/dashboard/schemas.py` lines 1-1: imported by and importing many files

### 10. models/core.py: hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 44

`superset/models/core.py` is a high-churn, bugfix-heavy dependency hub (103 commits, 44 bugfixes, fan-in 140). Its most complex function, `_get_sqla_engine` (complexity 20), combines engine setup with embedded-guest and OAuth handling (`superset/models/core.py:1153-1205`).

**Why it matters:** Changes in this central, frequently modified code can affect many dependents, so the function’s branching deserves focused review.
**Suggested action:** Extract the embedded-guest/OAuth handling at `superset/models/core.py:1186-1205` into a dedicated helper.

Evidence:
- `superset/models/core.py` lines 1153-1348: most complex function _get_sqla_engine (complexity 20)
- `superset/models/core.py` lines 1-1: imported by and importing many files

## Quick wins

### superset/models and superset/commands depend on each other
The findings report a dependency cycle between `superset/models` and `superset/commands`, with 132 imports in one direction and 1 in the other, and identify `superset/models/core.py -> superset/commands/database/exceptions.py` as the edge to cut. However, the supplied `core.py` line 67 imports `marshmallow.exceptions.ValidationError`, so the provided code does not show that edge.

**Suggested action:** Verify the actual import in `superset/models/core.py` that targets `superset/commands/database/exceptions.py` before making a change.

Evidence:
- `superset/models/core.py` line 67: imports exceptions.py, closing the cycle

### superset and superset/views depend on each other
The analysis reports a dependency cycle between `superset` and `superset/views`, with 83 imports in one direction and 1 in the other. However, its proposed cut (`superset/jinja_context.py` → `superset/views/utils.py`) does not match the supplied code at `superset/jinja_context.py:42`, which imports `superset.common.utils.time_range_utils`.

**Suggested action:** Verify the imports in `superset/jinja_context.py` and confirm whether it directly imports `superset/views/utils.py` before changing the dependency.

Evidence:
- `superset/jinja_context.py` line 42: imports utils.py, closing the cycle

### src/components and src/pages depend on each other
The reported cycle is strongly asymmetric: there are 80 imports from `src/components` to `src/pages` and one in the reverse direction. The identified edge is `src/components/MobileRouteGuard/index.tsx:21`, which imports `src/pages/MobileUnsupported`.

**Suggested action:** Remove the `MobileUnsupported` import from `src/components/MobileRouteGuard/index.tsx:21` and replace that dependency with a route-level mechanism.

Evidence:
- `superset-frontend/src/components/MobileRouteGuard/index.tsx` line 21: imports index.tsx, closing the cycle

### src/views and src/pages depend on each other
`src/views` and `src/pages` depend on each other, with 56 imports in one direction and 1 in the other. `superset-frontend/src/views/routes.tsx:29` imports `Home` from `src/pages/Home`, closing the cycle.

**Suggested action:** Remove or redirect the import from `superset-frontend/src/views/routes.tsx:29` to `src/pages/Home`.

Evidence:
- `superset-frontend/src/views/routes.tsx` line 29: imports index.tsx, closing the cycle

### superset/utils and superset/commands depend on each other
The reported cycle is highly asymmetric, with 223 imports in the main direction and 2 in the reverse direction. The two identified cycle-closing imports are in `superset/utils/date_parser.py:45` and `superset/utils/pdf.py:21`.

**Suggested action:** Move the imported exceptions to a dependency-neutral module and update both imports to use it.

Evidence:
- `superset/utils/date_parser.py` line 45: imports exceptions.py, closing the cycle
- `superset/utils/pdf.py` line 21: imports exceptions.py, closing the cycle

## Sections

| Module | Files | Bug fixes | Structure | Change risk | Knowledge | Rules |
|---|---|---|---|---|---|---|
| `superset/mcp_service` | 254 | 1102 | 11 | 5 | 5 | 0 |
| `superset/commands` | 244 | 527 | 8 | 4 | 0 | 1 |
| `superset-frontend/src/features` | 167 | 399 | 6 | 7 | 0 | 0 |
| `superset/models` | 19 | 234 | 9 | 2 | 0 | 1 |
| `superset` | 17 | 209 | 6 | 3 | 0 | 0 |
| `superset-frontend/src/dashboard` | 335 | 607 | 5 | 2 | 0 | 0 |
| `superset-frontend/src/components` | 179 | 333 | 6 | 1 | 0 | 0 |
| `superset/db_engine_specs` | 76 | 325 | 6 | 1 | 0 | 0 |
| `superset/utils` | 83 | 302 | 4 | 2 | 0 | 0 |
| `superset-frontend/src/pages` | 46 | 241 | 5 | 1 | 0 | 0 |
| `superset/reports` | 21 | 53 | 1 | 5 | 0 | 0 |
| `superset/views` | 54 | 149 | 3 | 2 | 0 | 0 |
| `superset/dashboards` | 22 | 97 | 2 | 3 | 0 | 0 |
| `superset/connectors` | 6 | 90 | 4 | 1 | 0 | 0 |
| `superset/daos` | 24 | 75 | 4 | 0 | 0 | 1 |
| `superset-frontend/src/views` | 12 | 44 | 4 | 1 | 0 | 0 |
| `superset-frontend/src/explore` | 245 | 437 | 3 | 1 | 0 | 0 |
| `superset/charts` | 11 | 119 | 2 | 2 | 0 | 0 |
| `superset/sql` | 20 | 123 | 2 | 1 | 0 | 0 |
| `superset/security` | 10 | 122 | 2 | 1 | 0 | 0 |
| `superset/versioning` | 42 | 83 | 1 | 0 | 2 | 0 |
| `superset-frontend/src/utils` | 43 | 63 | 3 | 0 | 0 | 0 |
| `superset/queries` | 8 | 24 | 1 | 2 | 0 | 0 |
| `superset-frontend/src/types` | 23 | 16 | 2 | 1 | 0 | 0 |
| `superset-frontend/plugins/plugin-chart-echarts` | 222 | 490 | 1 | 1 | 0 | 0 |
| `superset-frontend/src/SqlLab` | 61 | 206 | 2 | 0 | 0 | 0 |
| `superset-frontend/plugins/plugin-chart-table` | 27 | 121 | 0 | 2 | 0 | 0 |
| `superset/semantic_layers` | 28 | 104 | 2 | 0 | 0 | 0 |
| `superset-frontend/packages/superset-ui-chart-controls` | 78 | 92 | 0 | 2 | 0 | 0 |
| `superset/tasks` | 31 | 66 | 1 | 1 | 0 | 0 |
| `superset/databases` | 10 | 50 | 1 | 1 | 0 | 0 |
| `superset/initialization` | 1 | 29 | 1 | 1 | 0 | 0 |
| `superset/extensions` | 26 | 27 | 2 | 0 | 0 | 0 |
| `superset-frontend/src` | 7 | 11 | 1 | 1 | 0 | 0 |
| `superset/key_value` | 8 | 7 | 2 | 0 | 0 | 0 |
| `superset-frontend/src/setup` | 10 | 6 | 1 | 1 | 0 | 0 |
| `superset-frontend/packages/superset-ui-core` | 451 | 395 | 0 | 1 | 0 | 0 |
| `superset/common` | 20 | 118 | 1 | 0 | 0 | 0 |
| `superset-frontend/plugins/plugin-chart-ag-grid-table` | 82 | 98 | 0 | 1 | 0 | 0 |
| `superset-frontend/src/filters` | 35 | 50 | 1 | 0 | 0 | 0 |
| `superset/datasets` | 9 | 49 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/visualizations` | 43 | 46 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/hooks` | 27 | 41 | 1 | 0 | 0 | 0 |
| `superset/sqllab` | 17 | 35 | 1 | 0 | 0 | 0 |
| `superset/datasource` | 3 | 17 | 1 | 0 | 0 | 0 |
| `superset/examples` | 9 | 17 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/core` | 24 | 16 | 1 | 0 | 0 | 0 |
| `superset/explore` | 13 | 14 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/chartCustomizations` | 29 | 13 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/middleware` | 4 | 13 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/theme` | 5 | 13 | 1 | 0 | 0 | 0 |
| `superset/tags` | 7 | 13 | 1 | 0 | 0 | 0 |
| `superset/themes` | 6 | 12 | 1 | 0 | 0 | 0 |
| `superset-frontend/playwright/pages` | 11 | 9 | 0 | 0 | 1 | 0 |
| `superset-frontend/src/dataMask` | 2 | 9 | 1 | 0 | 0 | 0 |
| `superset/row_level_security` | 3 | 9 | 1 | 0 | 0 | 0 |
| `superset/cli` | 14 | 7 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/extensions` | 7 | 5 | 1 | 0 | 0 | 0 |
| `superset/core` | 5 | 5 | 1 | 0 | 0 | 0 |
| `superset/embedded` | 3 | 5 | 1 | 0 | 0 | 0 |
| `superset/importexport` | 2 | 5 | 1 | 0 | 0 | 0 |
| `superset/cachekeys` | 3 | 3 | 1 | 0 | 0 | 0 |
| `superset/thumbnails` | 2 | 3 | 1 | 0 | 0 | 0 |
| `superset/advanced_data_type` | 7 | 2 | 1 | 0 | 0 | 0 |
| `superset/annotation_layers` | 8 | 2 | 1 | 0 | 0 | 0 |
| `superset/coordination` | 5 | 2 | 1 | 0 | 0 | 0 |
| `superset/css_templates` | 4 | 2 | 1 | 0 | 0 | 0 |
| `superset/explorables` | 2 | 2 | 1 | 0 | 0 | 0 |
| `superset/openapi` | 2 | 2 | 1 | 0 | 0 | 0 |
| `superset/subjects` | 10 | 2 | 1 | 0 | 0 | 0 |
| `superset/websocket` | 4 | 2 | 1 | 0 | 0 | 0 |
| `superset/distributed_lock` | 3 | 1 | 1 | 0 | 0 | 0 |
| `superset/sql_validators` | 4 | 1 | 1 | 0 | 0 | 0 |
| `superset/temporary_cache` | 4 | 1 | 1 | 0 | 0 | 0 |
| `superset/available_domains` | 3 | 0 | 1 | 0 | 0 | 0 |
| `superset/integrations` | 10 | 0 | 1 | 0 | 0 | 0 |
| `superset/realtime` | 2 | 0 | 1 | 0 | 0 | 0 |
