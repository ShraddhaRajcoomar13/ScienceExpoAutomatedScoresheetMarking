"""
Dashboard statistics: counts, distributions, and per-group averages over
the full record set. Pure aggregation, no I/O.
"""

from __future__ import annotations

from collections import Counter, defaultdict

from models import Medal, ProcessedRecord, ValidationStatus


def _avg(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 2) if values else None


def build_dashboard_stats(records: list[ProcessedRecord], batch_meta: dict) -> dict:
    scored = [r for r in records if r.final_score is not None]
    scores = [r.final_score for r in scored]

    manual_review = [r for r in records if r.validation_status == ValidationStatus.MANUAL_REVIEW]
    invalid = [r for r in records if r.validation_status == ValidationStatus.INVALID]

    medal_counts = Counter(r.medal.value for r in scored)

    grade_counts = Counter((str(r.grade) if r.grade is not None else "Unknown") for r in records)
    category_counts = Counter((r.category or "Unknown") for r in records)
    school_counts = Counter((r.school or "Unknown") for r in records)
    judge_counts = Counter((r.judge_name or "Unknown") for r in records)

    scores_by_judge: dict[str, list[float]] = defaultdict(list)
    scores_by_category: dict[str, list[float]] = defaultdict(list)
    scores_by_grade: dict[str, list[float]] = defaultdict(list)
    for r in scored:
        scores_by_judge[r.judge_name or "Unknown"].append(r.final_score)
        scores_by_category[r.category or "Unknown"].append(r.final_score)
        scores_by_grade[str(r.grade) if r.grade is not None else "Unknown"].append(r.final_score)

    # Score distribution buckets for the dashboard chart
    buckets = {"0-49": 0, "50-59": 0, "60-69": 0, "70-79": 0, "80-100": 0}
    for s in scores:
        if s < 50:
            buckets["0-49"] += 1
        elif s < 60:
            buckets["50-59"] += 1
        elif s < 70:
            buckets["60-69"] += 1
        elif s < 80:
            buckets["70-79"] += 1
        else:
            buckets["80-100"] += 1

    scalars = {
        "Total Projects": len(records),
        "Projects Processed": batch_meta.get("processed_count", len(records)),
        "Projects Failed": batch_meta.get("failed_count", len(invalid)),
        "OCR Failures": batch_meta.get("ocr_failure_count", 0),
        "Validation Failures": len(invalid),
        "Manual Review Required": len(manual_review),
        "Duplicate Projects": batch_meta.get("duplicate_count", 0),
        "Average Score": _avg(scores),
        "Highest Score": max(scores) if scores else None,
        "Lowest Score": min(scores) if scores else None,
        "Gold Count": medal_counts.get(Medal.GOLD.value, 0),
        "Silver Count": medal_counts.get(Medal.SILVER.value, 0),
        "Bronze Count": medal_counts.get(Medal.BRONZE.value, 0),
        "Highly Commended Count": medal_counts.get(Medal.HIGHLY_COMMENDED.value, 0),
        "No Medal Count": medal_counts.get(Medal.NO_MEDAL.value, 0),
    }

    breakdowns = {
        "Medal Distribution": dict(medal_counts),
        "Score Distribution": buckets,
        "Projects per Grade": dict(grade_counts),
        "Projects per Category": dict(category_counts),
        "Projects per School": dict(school_counts),
        "Projects per Judge": dict(judge_counts),
        "Average Score per Judge": {k: _avg(v) for k, v in scores_by_judge.items()},
        "Average Score per Category": {k: _avg(v) for k, v in scores_by_category.items()},
        "Average Score per Grade": {k: _avg(v) for k, v in scores_by_grade.items()},
    }

    return {"scalars": scalars, "breakdowns": breakdowns}
