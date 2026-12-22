"""Descriptive admission, transfer and discharge flow analytics."""
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from statistics import mean
from typing import Iterable
from bestflow.core.contracts import ModuleResult, ModuleStatus

@dataclass(frozen=True)
class MovementEvent:
    event_id: str
    patient_ref: str
    event_type: str
    occurred_at: datetime
    source_location: str | None = None
    destination_location: str | None = None

def analyze_patient_flow(events: Iterable[MovementEvent], *, as_of: datetime) -> ModuleResult:
    """Summarize movement events; does not infer census or available bed capacity."""
    if as_of.tzinfo is None or as_of.utcoffset() is None:
        raise ValueError("as_of must be timezone-aware")
    rows = list(events)
    ids = [row.event_id for row in rows]
    if any(not value for value in ids) or len(ids) != len(set(ids)):
        raise ValueError("event_id values must be non-empty and unique")
    allowed = {"admission", "transfer", "discharge"}
    counts, by_hour = Counter(), Counter()
    durations, patient_last = [], {}
    for index, row in enumerate(rows):
        if not row.patient_ref or not row.patient_ref.strip():
            raise ValueError(f"events[{index}].patient_ref must be non-empty")
        if row.event_type not in allowed:
            raise ValueError(f"events[{index}].event_type must be admission, transfer, or discharge")
        if row.occurred_at.tzinfo is None or row.occurred_at.utcoffset() is None:
            raise ValueError("All event timestamps must be timezone-aware")
        if row.occurred_at > as_of:
            raise ValueError("Event cannot be later than as_of")
        previous = patient_last.get(row.patient_ref)
        if previous is not None:
            if row.occurred_at < previous:
                raise ValueError("Events must be chronological per patient")
            durations.append((row.occurred_at - previous).total_seconds() / 60)
        patient_last[row.patient_ref] = row.occurred_at
        counts[row.event_type] += 1
        by_hour[row.occurred_at.strftime("%H:00")] += 1
    payload = {"event_count": len(rows), "admission_count": counts["admission"], "transfer_count": counts["transfer"], "discharge_count": counts["discharge"], "distinct_patient_refs": len(patient_last), "mean_minutes_between_events_per_patient": round(mean(durations), 2) if durations else None, "events_by_hour": dict(sorted(by_hour.items()))}
    limits = ("Descriptive movement-event analytics only; no patient-level recommendations are produced.", "Event counts do not represent current census, staffed beds, available capacity, or occupancy.", "Patient references must be pseudonymous; production use requires authorized data, local mapping validation, privacy controls and monitoring.")
    return ModuleResult.create(module="patient_flow", payload=payload, data_as_of=as_of.isoformat(), data_quality=ModuleStatus.OK if rows else ModuleStatus.PARTIAL, limitations=limits)
