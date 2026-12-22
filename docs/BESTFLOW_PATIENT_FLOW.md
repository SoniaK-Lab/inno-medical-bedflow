# BestFlow Patient Flow Module

## Scope
Descriptive analytics over authorized admission, transfer and discharge (ADT) movement events. Reports event counts, hourly movement volume, distinct pseudonymous references, and elapsed time between successive events for the same reference.

## Input contract
Each event has a unique `event_id`, pseudonymous `patient_ref`, `event_type` (`admission`, `transfer`, or `discharge`), timezone-aware `occurred_at`, and optional source/destination locations. Events must be chronological per patient reference. `as_of` is a timezone-aware cutoff.

## Output and exclusions
Returns a versioned `patient_flow` ModuleResult. Event counts are not current census, occupancy, staffed beds, or available capacity. It does not reconstruct current location or infer missing events. No patient-level identifiers are returned.

## Production requirements
Use authorized source systems and approved pseudonymization; validate local event semantics and duplicates; implement tenant isolation, access controls, retention and audit policies before live deployment.
