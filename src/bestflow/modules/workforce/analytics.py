"""Descriptive planned-shift coverage analytics; no automated rostering."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable
from bestflow.core.contracts import ModuleResult, ModuleStatus

@dataclass(frozen=True)
class ShiftAssignment:
    assignment_id: str
    role: str
    starts_at: datetime
    ends_at: datetime
    required_headcount: int = 0
    assigned_headcount: int = 0

def analyze_staffing_coverage(assignments: Iterable[ShiftAssignment], *, as_of: datetime) -> ModuleResult:
    """Calculate coverage per role and shift from supplied aggregate headcounts."""
    if as_of.tzinfo is None or as_of.utcoffset() is None:
        raise ValueError("as_of must be timezone-aware")
    rows = list(assignments)
    ids = [row.assignment_id for row in rows]
    if any(not value for value in ids) or len(ids) != len(set(ids)):
        raise ValueError("assignment_id values must be non-empty and unique")
    coverage = defaultdict(lambda: {"shifts": 0, "required": 0, "assigned": 0, "understaffed_shifts": 0})
    total_required = total_assigned = understaffed = 0
    for index, row in enumerate(rows):
        if not row.role or not row.role.strip():
            raise ValueError(f"assignments[{index}].role must be non-empty")
        if any(stamp.tzinfo is None or stamp.utcoffset() is None for stamp in (row.starts_at, row.ends_at)):
            raise ValueError("Shift timestamps must be timezone-aware")
        if row.ends_at <= row.starts_at:
            raise ValueError("Shift end must be later than shift start")
        if row.required_headcount < 0 or row.assigned_headcount < 0 or row.required_headcount > 10000 or row.assigned_headcount > 10000:
            raise ValueError("Headcounts must be between 0 and 10000")
        bucket = coverage[row.role]
        bucket["shifts"] += 1
        bucket["required"] += row.required_headcount
        bucket["assigned"] += row.assigned_headcount
        short = row.assigned_headcount < row.required_headcount
        bucket["understaffed_shifts"] += int(short)
        total_required += row.required_headcount
        total_assigned += row.assigned_headcount
        understaffed += int(short)
    roles = {role: {**v, "coverage_percent": round(100 * v["assigned"] / v["required"], 2) if v["required"] else None} for role, v in sorted(coverage.items())}
    payload = {"shift_count": len(rows), "role_coverage": roles, "required_headcount_total": total_required, "assigned_headcount_total": total_assigned, "understaffed_shift_count": understaffed, "overall_coverage_percent": round(100 * total_assigned / total_required, 2) if total_required else None}
    limits = ("Descriptive coverage of supplied shift aggregates; no schedule optimization or staff assignment is performed.", "Does not validate credentials, competencies, labor rules, fatigue, or safe staffing ratios.", "Production use requires approved staffing requirements, workforce-system integration, privacy controls, and human review.")
    return ModuleResult.create(module="workforce_coverage", payload=payload, data_as_of=as_of.isoformat(), data_quality=ModuleStatus.OK if rows else ModuleStatus.PARTIAL, limitations=limits)
