# BestFlow Workforce Coverage Module

## Scope
Descriptive analytics for supplied shift-level required and assigned headcount aggregates, grouped by role. Reports coverage percentages and understaffed shift counts.

## Input contract
Each shift includes unique assignment ID, role, timezone-aware start/end, non-negative required headcount, and non-negative assigned headcount. Counts are aggregates, not employee records.

## Exclusions and safeguards
No employee-level data, automated scheduling, credential validation, fatigue assessment, labor-law evaluation, or safe-staffing recommendation. Coverage is only as meaningful as the locally approved requirements supplied to the module. Human review is required.
