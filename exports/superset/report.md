# Code quality report: superset
Analysed commit `7810ec116b`.

## Fix first

### 1. [P1] models/helpers.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 119 (high-impact: 110; by type: {'security': 17, 'crash': 15, 'data': 78, 'performance': 1, 'ui': 3, 'other': 5})

`superset/models/helpers.py` is 5,500 lines with 245 functions, and its history records 180 commits, including 125 bug fixes; dependency analysis also identifies it as a hub with fan-in 56 and fan-out 32. The `get_sqla_query` implementation is an especially clear complexity hotspot: its signature suppresses several complexity warnings and spans extensive query-building code (`superset/models/helpers.py:6970-7011`).

**Why it matters:** The file’s recorded bug-fix history and high dependency counts make it a high-impact maintenance target.
**Suggested action:** Extract the query-building stages from `get_sqla_query` into focused functions or a dedicated module, starting with the logic in `superset/models/helpers.py:6970-7011`.

Evidence:
- `superset/models/helpers.py` lines 6970-8595: Split the file by responsibility; start by moving get_sqla_query into its own class or module
- `superset/models/helpers.py` lines 20-355: 56 files import it and it imports 32: split it by responsibility, starting with the imports that are only used by one part

### 2. [P1] superset/models and superset/db_engine_specs depend on each other
Dimensions: structure · bug-fix commits: 119 (high-impact: 110; by type: {'security': 46, 'crash': 35, 'data': 146, 'concurrency': 5, 'performance': 7, 'ui': 12, 'other': 26})

The reported dependency cycle is asymmetric: `superset/models` imports `superset/db_engine_specs` 54 times, while the reverse direction has 8 imports. `superset/models/helpers.py:132` imports `TimestampExpression` from `db_engine_specs.base`, and `superset/models/helpers.py:354` imports `ClickHouseBaseEngineSpec` from `db_engine_specs.clickhouse`.

**Why it matters:** The cycle couples the model and engine-spec modules in both directions, making their dependency boundary harder to maintain.
**Suggested action:** Move shared types such as `TimestampExpression` out of `db_engine_specs` and remove the model-to-engine-spec imports identified in the cut list.

Evidence:
- `superset/models/core.py` lines 97-97: Remove this import so superset/models no longer depends on superset/db_engine_specs; move what it needs into superset/models or a shared module
- `superset/models/helpers.py` lines 132-132: Remove this import so superset/models no longer depends on superset/db_engine_specs; move what it needs into superset/models or a shared module
- `superset/models/helpers.py` lines 354-354: Remove this import so superset/models no longer depends on superset/db_engine_specs; move what it needs into superset/models or a shared module
- `superset/models/helpers.py` lines 64-64: Remove this import so superset/models no longer depends on superset/db_engine_specs; move what it needs into superset/models or a shared module
- `superset/models/helpers.py` lines 355-355: Remove this import so superset/models no longer depends on superset/db_engine_specs; move what it needs into superset/models or a shared module

### 3. [P1] security/manager.py: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 96 (high-impact: 87; by type: {'security': 78, 'crash': 5, 'data': 4, 'ui': 6, 'other': 3})

`security/manager.py` is a hotspot: it has 4,648 lines and 241 functions, and its history includes 162 commits and 99 bug fixes. `raise_for_access` accepts many resource types and policy flags (superset/security/manager.py:5829-5846), with distinct access semantics documented for those flags (superset/security/manager.py:5859-5888).

**Why it matters:** The file’s size and change history, together with the broad access-control surface of `raise_for_access`, make this security-sensitive area a clear maintenance priority.
**Suggested action:** Extract resource-specific access checks from `raise_for_access` into focused helpers, preserving the documented flag semantics.

Evidence:
- `superset/security/manager.py` lines 5829-6616: Split the file by responsibility; start by moving raise_for_access into its own class or module

### 4. [P1] sql/parse.py: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 69 (high-impact: 59; by type: {'security': 24, 'crash': 5, 'data': 30, 'performance': 3, 'ui': 1, 'other': 6})

Treat `superset/sql/parse.py` as a P1 maintenance hotspot: it has 2,433 lines and 193 functions, and its history shows 110 commits with 68 bug fixes, including 45 high-impact fixes. The `tokenize_kql` state machine at lines 3254–3310 illustrates logic concentrated in the file, with multiple string-state and termination branches at lines 3264–3307.

**Why it matters:** The file’s size, complexity, and repeated bug-fix history make it a high-priority target for reducing maintenance risk.
**Suggested action:** Extract `tokenize_kql` and its state-handling logic from `superset/sql/parse.py` into a dedicated tokenizer module, preserving its current behavior with tests.

Evidence:
- `superset/sql/parse.py` lines 3254-3312: Split the file by responsibility; start by moving tokenize_kql into its own class or module

### 5. [P1] sqla/models.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 64 (high-impact: 55; by type: {'security': 9, 'crash': 8, 'data': 38, 'performance': 1, 'ui': 5, 'other': 3})

Static and history findings flag `superset/connectors/sqla/models.py` as a 2,527-line hotspot with 153 functions, 123 commits, and 66 bug fixes; `data_for_slices` contains multi-stage logic at lines 943–1002. The file is also a dependency hub, with fan-in 135 and fan-out 24.

**Why it matters:** High change activity and broad dependencies make regressions in this file costly to address and potentially far-reaching.
**Suggested action:** Extract `data_for_slices` from `superset/connectors/sqla/models.py` (lines 943–1002) into a focused helper or module, keeping the existing method as a compatibility wrapper.

Evidence:
- `superset/connectors/sqla/models.py` lines 943-1082: Split the file by responsibility; start by moving data_for_slices into its own class or module
- `superset/connectors/sqla/models.py` lines 18-160: 135 files import it and it imports 24: split it by responsibility, starting with the imports that are only used by one part

### 6. [P1] db_engine_specs/base.py: god file, hotspot, hub
Dimensions: change_risk, structure · bug-fix commits: 64 (high-impact: 49; by type: {'security': 15, 'crash': 6, 'data': 26, 'concurrency': 2, 'performance': 1, 'ui': 4, 'other': 10})

`superset/db_engine_specs/base.py` is a P1 maintenance hotspot: it has 2,117 lines and 156 functions, and its history records 128 commits, including 66 bug fixes. Its dependency-hub metrics are high (fan-in 89), while `fetch_data` at `superset/db_engine_specs/base.py:1806-1849` combines cursor handling, type normalization, and exception mapping.

**Why it matters:** The file’s size, change history, and dependency centrality make it a high-impact place to maintain, and `fetch_data` illustrates responsibilities concentrated in one method (`superset/db_engine_specs/base.py:1813-1849`).
**Suggested action:** Extract the column-mutator construction and row-normalization block from `fetch_data` (`superset/db_engine_specs/base.py:1826-1845`) into a focused helper, preserving its behavior with tests.

Evidence:
- `superset/db_engine_specs/base.py` lines 1806-1849: Split the file by responsibility; start by moving fetch_data into its own class or module
- `superset/db_engine_specs/base.py` lines 19-164: 89 files import it and it imports 20: split it by responsibility, starting with the imports that are only used by one part

### 7. [P1] superset/utils and superset/db_engine_specs depend on each other
Dimensions: structure · bug-fix commits: 64 (high-impact: 49; by type: {'security': 18, 'crash': 7, 'data': 27, 'concurrency': 3, 'performance': 1, 'ui': 4, 'other': 16})

The reported cycle has 59 imports from `superset/utils` to `superset/db_engine_specs` and 2 in the reverse direction. `superset/utils/hive.py:32` directly imports `TIME_LIMIT_EXCEPTIONS`; the findings also name `superset/utils/oauth2.py` as a reverse edge, but the supplied `oauth2.py:20` excerpt shows only `import base64`.

**Why it matters:** The two reported reverse imports are the identified edges to cut to break this dependency cycle.
**Suggested action:** Verify the reported `oauth2.py` import and refactor the two identified reverse imports out of `superset/utils`.

Evidence:
- `superset/utils/hive.py` lines 32-32: Remove this import so superset/utils no longer depends on superset/db_engine_specs; move what it needs into superset/utils or a shared module
- `superset/utils/oauth2.py` lines 20-20: Remove this import so superset/utils no longer depends on superset/db_engine_specs; move what it needs into superset/utils or a shared module

### 8. [P1] superset and superset/utils depend on each other
Dimensions: structure · bug-fix commits: 77 (high-impact: 41; by type: {'security': 53, 'crash': 24, 'data': 66, 'concurrency': 10, 'performance': 15, 'ui': 19, 'other': 22})

The dependency analysis identifies a cycle between `superset` and `superset.utils`, with 56 imports in one direction and 22 in the other. `superset/config.py` imports `core`, `encrypt`, and `export_storage` from `superset.utils` at lines 70–72, matching three proposed cycle cuts.

**Why it matters:** The two-way dependency means changes to either package can affect the dependency structure of the other.
**Suggested action:** Break the cycle by removing or redirecting the `superset/config.py` imports of `superset.utils.core`, `superset.utils.encrypt`, and `superset.utils.export_storage` at lines 70–72.

Evidence:
- `superset/config.py` lines 70-70: Remove this import so superset no longer depends on superset/utils; move what it needs into superset or a shared module
- `superset/config.py` lines 71-71: Remove this import so superset no longer depends on superset/utils; move what it needs into superset or a shared module
- `superset/config.py` lines 72-72: Remove this import so superset no longer depends on superset/utils; move what it needs into superset or a shared module
- `superset/config.py` lines 31-31: Remove this import so superset no longer depends on superset/utils; move what it needs into superset or a shared module
- `superset/config.py` lines 74-74: Remove this import so superset no longer depends on superset/utils; move what it needs into superset or a shared module

### 9. [P2] utils/featureFlags.ts and superset/config.py change together without an import
Dimensions: change_risk · bug-fix commits: 77 (high-impact: 41; by type: {'security': 30, 'crash': 3, 'data': 6, 'concurrency': 2, 'performance': 11, 'ui': 16, 'other': 11})

Git history reports that `superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts` and `superset/config.py` changed together 21 times (weighted count 6.5; confidence 1.0). Static analysis found no dependency between them; the provided excerpts show only line 1 of each file (`featureFlags.ts:1`, `config.py:1`).

**Why it matters:** The repeated co-changes are not apparent from a static dependency, making the relationship harder to identify from imports alone.
**Suggested action:** Review the 21 paired changes and document any shared contract between `featureFlags.ts` and `config.py`.

Evidence:
- `superset-frontend/packages/superset-ui-core/src/utils/featureFlags.ts` lines 1-1: Changed together 21 times without importing each other: look for duplicated logic or an implicit contract with config.py and extract it
- `superset/config.py` lines 1-1: Changed together 21 times without importing each other: look for duplicated logic or an implicit contract with featureFlags.ts and extract it

### 10. [P2] superset/config.py and tasks/scheduler.py change together without an import
Dimensions: change_risk · bug-fix commits: 77 (high-impact: 41; by type: {'security': 32, 'crash': 5, 'data': 7, 'concurrency': 2, 'performance': 11, 'ui': 15, 'other': 11})

Git history shows `superset/config.py` and `superset/tasks/scheduler.py` changed together 9 times, but the analysis found no static dependency between them. The supplied excerpts show only license headers at line 1, so they do not explain the co-changes.

**Why it matters:** Repeated co-changes are not explained by an import-level dependency in the analysis and merit review.
**Suggested action:** Review commits that changed both files to identify whether they rely on a shared contract not represented by an import.

Evidence:
- `superset/config.py` lines 1-1: Changed together 9 times without importing each other: look for duplicated logic or an implicit contract with scheduler.py and extract it
- `superset/tasks/scheduler.py` lines 1-1: Changed together 9 times without importing each other: look for duplicated logic or an implicit contract with config.py and extract it

## Quick wins

### superset/models and superset/commands depend on each other
The analysis reports 132 imports from `superset/models` toward `superset/commands` and one in the reverse direction, and identifies `superset/models/core.py -> superset/commands/database/exceptions.py` as the edge to cut. However, the supplied excerpt at `superset/models/core.py:67` imports `marshmallow.exceptions.ValidationError`, so it does not verify the reported edge.

**Suggested action:** Verify the import in `superset/models/core.py` that targets `superset/commands/database/exceptions.py` before changing it.

Evidence:
- `superset/models/core.py` line 67: Remove this import so superset/models no longer depends on superset/commands; move what it needs into superset/models or a shared module

### superset and superset/views depend on each other
The findings report a dependency cycle between `superset` and `superset/views`, with 83 imports in one direction and one in the other. However, the cited `superset/jinja_context.py:42` imports `superset.common.utils.time_range_utils`, not `superset/views/utils.py`, so the supplied code does not substantiate the proposed edge.

**Suggested action:** Verify the actual `superset/jinja_context.py` import of `superset/views/utils.py` before changing that dependency.

Evidence:
- `superset/jinja_context.py` line 42: Remove this import so superset no longer depends on superset/views; move what it needs into superset or a shared module

### src/components and src/pages depend on each other
There is a dependency cycle between `src/components` and `src/pages`: imports go mainly from components to pages (80 versus 1 in the reverse direction). The closing edge is `src/components/MobileRouteGuard/index.tsx:21`, which imports `src/pages/MobileUnsupported`.

**Suggested action:** Remove or redirect the direct import at `superset-frontend/src/components/MobileRouteGuard/index.tsx:21` to break the cycle.

Evidence:
- `superset-frontend/src/components/MobileRouteGuard/index.tsx` line 21: Remove this import so src/components no longer depends on src/pages; move what it needs into src/components or a shared module

### src/views and src/pages depend on each other
The dependency is strongly asymmetric: imports from `src/views` to `src/pages` number 56, while the reverse direction has 1. `src/views/routes.tsx:29` imports `src/pages/Home`, closing the cycle.

**Suggested action:** Remove the `src/views/routes.tsx:29` import of `src/pages/Home` to cut the identified cycle.

Evidence:
- `superset-frontend/src/views/routes.tsx` line 29: Remove this import so src/views no longer depends on src/pages; move what it needs into src/views or a shared module

### superset/utils and superset/commands depend on each other
The dependency is strongly asymmetric: imports run from `superset/utils` to `superset/commands` 2 times, versus 223 in the other direction. `superset/utils/date_parser.py:45` and `superset/utils/pdf.py:21` import command exception modules, closing the cycle.

**Suggested action:** Move the exception definitions imported at `superset/utils/date_parser.py:45` and `superset/utils/pdf.py:21` into a module that does not create this dependency cycle.

Evidence:
- `superset/utils/date_parser.py` line 45: Remove this import so superset/utils no longer depends on superset/commands; move what it needs into superset/utils or a shared module
- `superset/utils/pdf.py` line 21: Remove this import so superset/utils no longer depends on superset/commands; move what it needs into superset/utils or a shared module

## Sections

| Module | Files | Bug fixes | Structure | Change risk | Knowledge | Rules |
|---|---|---|---|---|---|---|
| `superset/mcp_service` | 254 | 1102 | 11 | 5 | 5 | 0 |
| `superset/commands` | 244 | 527 | 8 | 3 | 0 | 1 |
| `superset-frontend/src/features` | 167 | 399 | 6 | 6 | 0 | 0 |
| `superset/models` | 19 | 234 | 9 | 2 | 0 | 1 |
| `superset` | 17 | 209 | 6 | 5 | 0 | 0 |
| `superset-frontend/src/dashboard` | 335 | 607 | 5 | 3 | 0 | 0 |
| `superset-frontend/src/components` | 179 | 333 | 6 | 2 | 0 | 0 |
| `superset/db_engine_specs` | 76 | 325 | 6 | 1 | 0 | 0 |
| `superset-frontend/src/pages` | 46 | 241 | 5 | 2 | 0 | 0 |
| `superset/utils` | 83 | 302 | 4 | 2 | 0 | 0 |
| `superset-frontend/src/explore` | 245 | 437 | 3 | 2 | 0 | 0 |
| `superset/connectors` | 6 | 90 | 4 | 1 | 0 | 0 |
| `superset/daos` | 24 | 75 | 4 | 0 | 0 | 1 |
| `superset/views` | 54 | 149 | 3 | 1 | 0 | 0 |
| `superset/dashboards` | 22 | 97 | 2 | 2 | 0 | 0 |
| `superset-frontend/src/views` | 12 | 44 | 4 | 0 | 0 | 0 |
| `superset-frontend/src/types` | 23 | 16 | 2 | 2 | 0 | 0 |
| `superset-frontend/src/SqlLab` | 61 | 204 | 2 | 1 | 0 | 0 |
| `superset/sql` | 20 | 123 | 2 | 1 | 0 | 0 |
| `superset/security` | 10 | 121 | 2 | 1 | 0 | 0 |
| `superset/charts` | 11 | 119 | 2 | 1 | 0 | 0 |
| `superset-frontend/packages/superset-ui-chart-controls` | 78 | 92 | 0 | 3 | 0 | 0 |
| `superset/versioning` | 42 | 83 | 1 | 0 | 2 | 0 |
| `superset/tasks` | 31 | 66 | 1 | 2 | 0 | 0 |
| `superset-frontend/src/utils` | 43 | 63 | 3 | 0 | 0 | 0 |
| `superset/reports` | 21 | 53 | 1 | 2 | 0 | 0 |
| `superset-frontend/plugins/plugin-chart-echarts` | 222 | 490 | 1 | 1 | 0 | 0 |
| `superset-frontend/plugins/plugin-chart-table` | 27 | 121 | 0 | 2 | 0 | 0 |
| `superset/semantic_layers` | 28 | 104 | 2 | 0 | 0 | 0 |
| `superset-frontend/src/filters` | 35 | 50 | 1 | 1 | 0 | 0 |
| `superset/databases` | 10 | 50 | 1 | 1 | 0 | 0 |
| `superset/extensions` | 26 | 27 | 2 | 0 | 0 | 0 |
| `superset-frontend/src/theme` | 5 | 13 | 1 | 1 | 0 | 0 |
| `superset/key_value` | 8 | 7 | 2 | 0 | 0 | 0 |
| `superset-frontend/src/setup` | 10 | 6 | 1 | 1 | 0 | 0 |
| `superset-frontend/packages/superset-ui-core` | 451 | 395 | 0 | 1 | 0 | 0 |
| `superset/common` | 20 | 118 | 1 | 0 | 0 | 0 |
| `superset-frontend/plugins/plugin-chart-ag-grid-table` | 82 | 98 | 0 | 1 | 0 | 0 |
| `superset/datasets` | 9 | 49 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/visualizations` | 43 | 46 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/hooks` | 27 | 41 | 1 | 0 | 0 | 0 |
| `superset/sqllab` | 17 | 35 | 1 | 0 | 0 | 0 |
| `superset/initialization` | 1 | 29 | 1 | 0 | 0 | 0 |
| `superset/queries` | 8 | 24 | 1 | 0 | 0 | 0 |
| `superset-frontend/packages/superset-core` | 32 | 22 | 0 | 1 | 0 | 0 |
| `superset/datasource` | 3 | 17 | 1 | 0 | 0 | 0 |
| `superset/examples` | 9 | 17 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/core` | 24 | 16 | 1 | 0 | 0 | 0 |
| `superset/explore` | 13 | 14 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/chartCustomizations` | 29 | 13 | 1 | 0 | 0 | 0 |
| `superset-frontend/src/middleware` | 4 | 13 | 1 | 0 | 0 | 0 |
| `superset/tags` | 7 | 13 | 1 | 0 | 0 | 0 |
| `superset/themes` | 6 | 12 | 1 | 0 | 0 | 0 |
| `superset-frontend/src` | 7 | 11 | 1 | 0 | 0 | 0 |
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
