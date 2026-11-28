# Code quality report: superset
Analysed commit `7810ec116b`.

## Fix first

### 1. models/helpers.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 126

Prioritize `superset/models/helpers.py`: it is a 5,500-line file with 245 functions and is reported as a high-churn, complex dependency hub. Its `get_sqla_query` method has numerous arguments and branch-related complexity suppressions (`superset/models/helpers.py:6970-7006`).

**Why it matters:** The reported combination of frequent bug-fix changes, high complexity, and many incoming and outgoing dependencies makes this file a concentrated maintenance risk.
**Suggested action:** Split `get_sqla_query` into focused query-building helpers, beginning with the logic in `superset/models/helpers.py:7012-7029`.

Evidence:
- `superset/models/helpers.py` lines 6970-8595: largest complexity in get_sqla_query
- `superset/models/helpers.py` lines 1-1: imported by and importing many files

### 2. security/manager.py: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 102

`security/manager.py` is a maintenance hotspot: it has 4,648 lines and 241 functions, and its history shows 163 commits, including 102 bug fixes. The `raise_for_access` method spans lines 5829–6616 and explicitly suppresses complexity-related lint checks at lines 5829–30.

**Why it matters:** Because this method raises access errors and contains many authorization paths, changing it is harder to review and maintain safely.
**Suggested action:** Refactor `raise_for_access` into focused authorization helpers while preserving the documented strict and default access semantics at lines 5859–5888.

Evidence:
- `superset/security/manager.py` lines 5829-6616: largest complexity in raise_for_access

### 3. sql/parse.py: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 69

Treat `superset/sql/parse.py` as a maintenance hotspot: it is 2,433 lines with 193 functions and has 110 commits, including 69 bug fixes. `tokenize_kql` is the largest-complexity function, with branching string-state logic at `superset/sql/parse.py:3264-3307`.

**Why it matters:** The file’s size, change history, and complexity indicate that future fixes may be difficult to isolate and review.
**Suggested action:** Extract `tokenize_kql` and its KQL-specific tokenization helpers into a dedicated module, preserving existing behavior.

Evidence:
- `superset/sql/parse.py` lines 3254-3312: largest complexity in tokenize_kql

### 4. sqla/models.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 67

`superset/connectors/sqla/models.py` is a large, frequently changed dependency hub: it has 2,527 lines and 153 functions, with 123 commits (67 bug fixes) and fan-in of 135. The file’s `data_for_slices` method is identified as its largest complexity hotspot; lines 957–1002 show it collecting metric and column references from slice form data.

**Why it matters:** Changes in a complex, highly depended-on file may affect many callers, while its commit and bug-fix history indicates it is a recurring maintenance area.
**Suggested action:** Extract the metric and column reference collection in `data_for_slices` (`superset/connectors/sqla/models.py:957–1002`) into a focused helper.

Evidence:
- `superset/connectors/sqla/models.py` lines 943-1082: largest complexity in data_for_slices
- `superset/connectors/sqla/models.py` lines 1-1: imported by and importing many files

### 5. chart/schemas.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 66

`superset/mcp_service/chart/schemas.py` is a 6,243-line file with 157 functions, and its 130 commits, 66 bug-fix commits, and 10,772 lines of churn mark it as a substantial maintenance hotspot. The complex `adapt_native_form_data` method (lines 5238–5297) sits in a dependency hub with fan-in 60 and fan-out 20.

**Why it matters:** The file’s size, change history, complexity, and many dependencies make changes to it a concentrated maintenance risk.
**Suggested action:** Extract `adapt_native_form_data` from `superset/mcp_service/chart/schemas.py` into a focused module while preserving its existing validation behavior.

Evidence:
- `superset/mcp_service/chart/schemas.py` lines 5238-5513: largest complexity in adapt_native_form_data
- `superset/mcp_service/chart/schemas.py` lines 1-1: imported by and importing many files

### 6. db_engine_specs/base.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 66

Static analysis identifies `superset/db_engine_specs/base.py` as a 2,117-line hotspot with 156 functions, frequent changes, and high dependency fan-in. Its `fetch_data` method combines cursor handling, row normalization, and exception mapping (`superset/db_engine_specs/base.py`, lines 1806–1849).

**Why it matters:** The file’s size, change history, and dependency-hub role make changes to shared database-engine behavior harder to isolate and maintain.
**Suggested action:** Extract the row-normalization logic from `fetch_data` into a focused helper, preserving its current behavior.

Evidence:
- `superset/db_engine_specs/base.py` lines 1806-1849: largest complexity in fetch_data
- `superset/db_engine_specs/base.py` lines 1-1: imported by and importing many files

### 7. dashboards/api.py: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 61

Static analysis identifies `superset/dashboards/api.py` as a 2,127-line file with 53 functions and a hotspot history of 105 commits, including 61 bugfixes. The `cache_dashboard_screenshot` method is explicitly marked `noqa: C901` at `superset/dashboards/api.py:2398`.

**Why it matters:** The file’s size and change history, alongside a method flagged for complexity, make it a focused maintainability concern.
**Suggested action:** Extract the screenshot-caching workflow from `cache_dashboard_screenshot` into a dedicated service or module, keeping the endpoint in `superset/dashboards/api.py`.

Evidence:
- `superset/dashboards/api.py` lines 2398-2819: largest complexity in cache_dashboard_screenshot

### 8. models/core.py: hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 45

`superset/models/core.py` is a hotspot, with 103 commits, 45 bugfixes, and 3,012 lines of churn; it is also a dependency hub with fan-in 140 and fan-out 25. Its `_get_sqla_engine` function has complexity 20 and spans lines 1153–1348, including engine configuration and embedded-guest OAuth handling (lines 1162–1205).

**Why it matters:** Changes to a highly changed dependency hub and a complex function have broad maintenance implications.
**Suggested action:** Refactor `_get_sqla_engine` (lines 1153–1348) into smaller helpers, separating engine-parameter setup from embedded-guest OAuth handling.

Evidence:
- `superset/models/core.py` lines 1153-1348: most complex function _get_sqla_engine (complexity 20)
- `superset/models/core.py` lines 1-1: imported by and importing many files

### 9. dashboard/schemas.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 44

Prioritize `superset/mcp_service/dashboard/schemas.py`: it is 3,237 lines with 78 functions, and the file has high change activity (86 commits, including 44 bug fixes) and dependency counts above the reported hub thresholds. Its `redact_filter_state_data_model_metadata` function contains substantial branching and validation logic (`superset/mcp_service/dashboard/schemas.py`, lines 2360–2419).

**Why it matters:** The combination of frequent bug-fix changes and high fan-in/fan-out makes this complex schema file an important maintenance hotspot (`superset/mcp_service/dashboard/schemas.py`, lines 2360–2419).
**Suggested action:** Extract `redact_filter_state_data_model_metadata` from `superset/mcp_service/dashboard/schemas.py` (lines 2360–2419) into a focused module.

Evidence:
- `superset/mcp_service/dashboard/schemas.py` lines 2360-2452: largest complexity in redact_filter_state_data_model_metadata
- `superset/mcp_service/dashboard/schemas.py` lines 1-1: imported by and importing many files

### 10. report/execute.py: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 43

Prioritize `superset/commands/report/execute.py`: it is a 2,404-line file with 79 functions, and its history shows 70 commits, including 43 bug fixes. Its complex `run()` method handles retry gating and cancellation alongside execution ownership and context setup (`superset/commands/report/execute.py:2901-2960`).

**Why it matters:** Concentrating frequently changed, complex execution logic in this file makes it a clear maintenance hotspot.
**Suggested action:** Extract retry eligibility and cancellation handling from `run()` (`superset/commands/report/execute.py:2910-2939`) into a focused helper while preserving behavior.

Evidence:
- `superset/commands/report/execute.py` lines 2901-3098: largest complexity in run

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
| `superset/mcp_service` | 254 | 1118 | 10 | 5 | 2 | 0 |
| `superset/commands` | 244 | 536 | 8 | 4 | 0 | 1 |
| `superset-frontend/src/features` | 167 | 421 | 6 | 7 | 0 | 0 |
| `superset/models` | 19 | 241 | 9 | 2 | 0 | 1 |
| `superset` | 17 | 218 | 6 | 3 | 0 | 0 |
| `superset-frontend/src/dashboard` | 335 | 648 | 5 | 2 | 0 | 0 |
| `superset-frontend/src/components` | 179 | 345 | 6 | 1 | 0 | 0 |
| `superset/db_engine_specs` | 76 | 328 | 6 | 1 | 0 | 0 |
| `superset/utils` | 83 | 308 | 4 | 2 | 0 | 0 |
| `superset-frontend/src/pages` | 46 | 247 | 5 | 1 | 0 | 0 |
| `superset/connectors` | 6 | 91 | 4 | 1 | 1 | 0 |
| `superset/reports` | 21 | 53 | 1 | 5 | 0 | 0 |
| `superset/views` | 54 | 155 | 3 | 2 | 0 | 0 |
| `superset/dashboards` | 22 | 100 | 2 | 3 | 0 | 0 |
| `superset/daos` | 24 | 76 | 4 | 0 | 0 | 1 |
| `superset-frontend/src/views` | 12 | 49 | 4 | 1 | 0 | 0 |
| `superset-frontend/src/explore` | 245 | 468 | 3 | 1 | 0 | 0 |
| `superset/charts` | 11 | 119 | 2 | 2 | 0 | 0 |
| `superset/security` | 10 | 124 | 2 | 1 | 0 | 0 |
| `superset/sql` | 20 | 124 | 2 | 1 | 0 | 0 |
| `superset-frontend/src/utils` | 43 | 63 | 3 | 0 | 0 | 0 |
| `superset/queries` | 8 | 24 | 1 | 2 | 0 | 0 |
| `superset-frontend/src/types` | 23 | 17 | 2 | 1 | 0 | 0 |
| `superset-frontend/src/SqlLab` | 61 | 215 | 2 | 0 | 0 | 0 |
| `superset-frontend/plugins/plugin-chart-table` | 27 | 128 | 0 | 2 | 0 | 0 |
| `superset/semantic_layers` | 28 | 104 | 2 | 0 | 0 | 0 |
| `superset-frontend/packages/superset-ui-chart-controls` | 78 | 95 | 0 | 2 | 0 | 0 |
| `superset/versioning` | 42 | 83 | 1 | 0 | 1 | 0 |
| `superset/tasks` | 31 | 71 | 1 | 1 | 0 | 0 |
| `superset/databases` | 10 | 53 | 1 | 1 | 0 | 0 |
| `superset/initialization` | 1 | 32 | 1 | 1 | 0 | 0 |
| `superset/extensions` | 26 | 31 | 2 | 0 | 0 | 0 |
| `superset/examples` | 9 | 17 | 2 | 0 | 0 | 0 |
| `superset-frontend/src/core` | 24 | 16 | 1 | 0 | 1 | 0 |
| `superset-frontend/src` | 7 | 12 | 1 | 1 | 0 | 0 |
| `superset-frontend/src/setup` | 10 | 7 | 1 | 1 | 0 | 0 |
| `superset/key_value` | 8 | 7 | 2 | 0 | 0 | 0 |
| `superset-frontend/plugins/plugin-chart-echarts` | 222 | 497 | 0 | 1 | 0 | 0 |
| `superset-frontend/packages/superset-ui-core` | 451 | 424 | 0 | 1 | 0 | 0 |
| `superset/common` | 20 | 118 | 1 | 0 | 0 | 0 |
| `superset-frontend/plugins/plugin-chart-ag-grid-table` | 82 | 103 | 0 | 1 | 0 | 0 |
| `superset-frontend/src/filters` | 35 | 50 | 1 | 0 | 0 | 0 |
| `superset/datasets` | 9 | 50 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/visualizations` | 43 | 46 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/hooks` | 27 | 42 | 1 | 0 | 0 | 0 |
| `superset/sqllab` | 17 | 37 | 1 | 0 | 0 | 0 |
| `superset/datasource` | 3 | 18 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/theme` | 5 | 14 | 1 | 0 | 0 | 0 |
| `superset/explore` | 13 | 14 | 1 | 0 | 0 | 0 |
| `superset/tags` | 7 | 14 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/chartCustomizations` | 29 | 13 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/middleware` | 4 | 13 | 1 | 0 | 0 | 0 |
| `superset/themes` | 6 | 12 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/dataMask` | 2 | 10 | 1 | 0 | 0 | 0 |
| `superset-frontend/playwright/pages` | 11 | 9 | 0 | 0 | 1 | 0 |
| `superset/row_level_security` | 3 | 9 | 1 | 0 | 0 | 0 |
| `superset/cli` | 14 | 8 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/extensions` | 7 | 6 | 1 | 0 | 0 | 0 |
| `superset/core` | 5 | 5 | 1 | 0 | 0 | 0 |
| `superset/embedded` | 3 | 5 | 1 | 0 | 0 | 0 |
| `superset/importexport` | 2 | 5 | 1 | 0 | 0 | 0 |
| `superset/thumbnails` | 2 | 5 | 1 | 0 | 0 | 0 |
| `superset/advanced_data_type` | 7 | 4 | 1 | 0 | 0 | 0 |
| `superset/cachekeys` | 3 | 3 | 1 | 0 | 0 | 0 |
| `superset/explorables` | 2 | 3 | 1 | 0 | 0 | 0 |
| `superset/annotation_layers` | 8 | 2 | 1 | 0 | 0 | 0 |
| `superset/coordination` | 5 | 2 | 1 | 0 | 0 | 0 |
| `superset/css_templates` | 4 | 2 | 1 | 0 | 0 | 0 |
| `superset/openapi` | 2 | 2 | 1 | 0 | 0 | 0 |
| `superset/subjects` | 10 | 2 | 1 | 0 | 0 | 0 |
| `superset/websocket` | 4 | 2 | 1 | 0 | 0 | 0 |
| `superset-frontend/plugins/plugin-chart-world-map` | 11 | 1 | 1 | 0 | 0 | 0 |
| `superset/distributed_lock` | 3 | 1 | 1 | 0 | 0 | 0 |
| `superset/sql_validators` | 4 | 1 | 1 | 0 | 0 | 0 |
| `superset/temporary_cache` | 4 | 1 | 1 | 0 | 0 | 0 |
| `superset/available_domains` | 3 | 0 | 1 | 0 | 0 | 0 |
| `superset/integrations` | 10 | 0 | 1 | 0 | 0 | 0 |
| `superset/realtime` | 2 | 0 | 1 | 0 | 0 | 0 |
