# Code quality report: gin
Analysed commit `eb4d4b52e5`.

## Fix first

### 1. [P2] tree.go: hotspot
Dimensions: change_risk · bug-fix commits: 4 (high-impact: 3; by type: {'crash': 3, 'other': 1})

tree.go: hotspot: flagged as hotspot.

**Why it matters:** Several independent signals point at the same code.
**Suggested action:** Review the cited lines first.

Evidence:
- `tree.go` lines 710-957: Split findCaseInsensitivePathRec into smaller functions and add tests before the next change

### 2. [P2] gin.go: hotspot
Dimensions: change_risk · bug-fix commits: 5 (high-impact: 1; by type: {'crash': 1, 'other': 4})

gin.go: hotspot: flagged as hotspot.

**Why it matters:** Several independent signals point at the same code.
**Suggested action:** Review the cited lines first.

Evidence:
- `gin.go` lines 719-789: Split handleHTTPRequest into smaller functions and add tests before the next change

### 3. [P2] debug.go: hotspot
Dimensions: change_risk · bug-fix commits: 3 (high-impact: 1; by type: {'concurrency': 1, 'other': 2})

debug.go: hotspot: flagged as hotspot.

**Why it matters:** Several independent signals point at the same code.
**Suggested action:** Review the cited lines first.

Evidence:
- `debug.go` lines 56-70: Split debugPrint into smaller functions and add tests before the next change

### 4. [P2] recovery.go: hotspot
Dimensions: change_risk · bug-fix commits: 2 (high-impact: 1; by type: {'crash': 1, 'other': 1})

recovery.go: hotspot: flagged as hotspot.

**Why it matters:** Several independent signals point at the same code.
**Suggested action:** Review the cited lines first.

Evidence:
- `recovery.go` lines 59-89: Split anonymous__1 into smaller functions and add tests before the next change

### 5. [P2] response_writer.go: hotspot
Dimensions: change_risk · bug-fix commits: 2 (high-impact: 1; by type: {'crash': 1, 'other': 1})

response_writer.go: hotspot: flagged as hotspot.

**Why it matters:** Several independent signals point at the same code.
**Suggested action:** Review the cited lines first.

Evidence:
- `response_writer.go` lines 67-75: Split WriteHeader into smaller functions and add tests before the next change

### 6. [P2] mode.go: hotspot
Dimensions: change_risk · bug-fix commits: 1 (high-impact: 1; by type: {'concurrency': 1})

mode.go: hotspot: flagged as hotspot.

**Why it matters:** Several independent signals point at the same code.
**Suggested action:** Review the cited lines first.

Evidence:
- `mode.go` lines 58-78: Split SetMode into smaller functions and add tests before the next change

### 7. [P2] context.go: god file, hotspot
Dimensions: change_risk, structure · bug-fix commits: 11 (high-impact: 0; by type: {'ui': 1, 'other': 10})

context.go: god file, hotspot: flagged as god file, hotspot.

**Why it matters:** Several independent signals point at the same code.
**Suggested action:** Review the cited lines first.

Evidence:
- `context.go` lines 997-1046: Split the file by responsibility; start by moving ClientIP into its own class or module

### 8. [P2] binding/form_mapping.go: hotspot
Dimensions: change_risk · bug-fix commits: 5 (high-impact: 0; by type: {'other': 5})

binding/form_mapping.go: hotspot: flagged as hotspot.

**Why it matters:** Several independent signals point at the same code.
**Suggested action:** Review the cited lines first.

Evidence:
- `binding/form_mapping.go` lines 245-321: Split setByForm into smaller functions and add tests before the next change

### 9. [P2] errors.go: hotspot
Dimensions: change_risk · bug-fix commits: 1 (high-impact: 0; by type: {'other': 1})

errors.go: hotspot: flagged as hotspot.

**Why it matters:** Several independent signals point at the same code.
**Suggested action:** Review the cited lines first.

Evidence:
- `errors.go` lines 55-74: Split JSON into smaller functions and add tests before the next change

### 10. [P2] render/html.go: hotspot
Dimensions: change_risk · bug-fix commits: 1 (high-impact: 0; by type: {'ui': 1})

render/html.go: hotspot: flagged as hotspot.

**Why it matters:** Several independent signals point at the same code.
**Suggested action:** Review the cited lines first.

Evidence:
- `render/html.go` lines 74-89: Split loadTemplate into smaller functions and add tests before the next change

## Quick wins

## Sections

| Module | Files | Bug fixes | Structure | Change risk | Knowledge | Rules |
|---|---|---|---|---|---|---|
| `.` | 19 | 29 | 1 | 13 | 0 | 0 |
| `binding` | 17 | 8 | 0 | 4 | 0 | 0 |
| `render` | 14 | 2 | 0 | 2 | 0 | 0 |
| `ginS` | 1 | 0 | 0 | 1 | 0 | 0 |
