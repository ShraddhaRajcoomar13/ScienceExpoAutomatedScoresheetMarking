"""
Validation rules for a ProcessedRecord.

Pure functions over data — no I/O, no OCR calls — so this is trivially
unit-testable. `validate_record` runs every rule and returns a
ValidationResult; duplicate detection across a whole batch is handled
separately by `find_duplicates` (needs the full set of records, not just
one).
"""

from __future__ import annotations

import re
from datetime import datetime

from config import VALID_CATEGORIES, VALID_GRADES
from models import ProcessedRecord, ValidationResult, ValidationStatus

_DATE_FORMATS = ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d/%m/%y")

_SCORE_MAXIMUMS = {
    "introduction_score": 12,
    "method_score": 16,
    "results_discussion_conclusion_score": 28,
    "originality_creativity_value_score": 12,
    "written_presentation_score": 8,
    "interview_score": 24,
}


def _parse_date(raw: str) -> datetime | None:
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    return None


def validate_record(record: ProcessedRecord, raw_date: str | None = None) -> ValidationResult:
    """Validate a single record. `raw_date` is the original OCR date string
    (ProcessedRecord doesn't carry it; pass it in if you need date-format
    checking wired up from the raw extraction)."""
    messages: list[str] = []
    hard_failures: list[str] = []
    soft_warnings: list[str] = []

    # --- Missing required identity fields ---
    if not record.learner_names:
        hard_failures.append("Missing learner name")
    if not record.judge_name:
        hard_failures.append("Missing judge signature/name")
    if not record.convener_name:
        soft_warnings.append("Missing convener name")
    if not record.project_number:
        hard_failures.append("Missing project number")

    # --- Date format ---
    if raw_date:
        if _parse_date(raw_date) is None:
            soft_warnings.append(f"Unrecognised date format: {raw_date!r}")

    # --- Grade ---
    if record.grade is not None and record.grade not in VALID_GRADES:
        hard_failures.append(f"Invalid grade: {record.grade}")

    # --- Category ---
    if record.category is not None and record.category.strip().upper() not in VALID_CATEGORIES:
        soft_warnings.append(f"Unrecognised category: {record.category!r}")

    # --- Numeric / impossible scores ---
    for field, maximum in _SCORE_MAXIMUMS.items():
        value = getattr(record, field)
        if value is None:
            continue
        if value < 0 or value > maximum:
            hard_failures.append(f"{field}={value} out of range [0, {maximum}]")

    component_fields = list(_SCORE_MAXIMUMS.keys())
    component_values = [getattr(record, f) for f in component_fields]
    component_sum = sum(v for v in component_values if v is not None)
    components_complete = all(v is not None for v in component_values)

    # --- Initial mark consistency ---
    if record.initial_mark is not None:
        if record.initial_mark < 0 or record.initial_mark > 100:
            hard_failures.append(f"initial_mark={record.initial_mark} out of range [0, 100]")
        elif components_complete and abs(component_sum - record.initial_mark) > 2:
            soft_warnings.append(
                f"initial_mark ({record.initial_mark}) does not match sum of component "
                f"scores ({component_sum})"
            )

    # --- Final mark consistency ---
    if record.final_score is not None:
        if record.final_score < 0 or record.final_score > 100:
            hard_failures.append(f"final_score={record.final_score} out of range [0, 100]")
        if record.initial_mark is not None and abs(record.final_score - record.initial_mark) > 20:
            soft_warnings.append(
                f"final_score ({record.final_score}) differs sharply from "
                f"initial_mark ({record.initial_mark})"
            )

    messages = hard_failures + soft_warnings

    if hard_failures:
        return ValidationResult(status=ValidationStatus.INVALID, messages=messages)
    if soft_warnings or record.ocr_confidence < 90:
        return ValidationResult(status=ValidationStatus.MANUAL_REVIEW, messages=messages)
    return ValidationResult(status=ValidationStatus.VALID, messages=messages)


def _duplicate_key(record: ProcessedRecord) -> tuple[str, str]:
    project_key = str(record.project_number or "").strip().upper()
    judge_key = str(record.judge_name or "").strip().upper()
    return project_key, judge_key


def find_duplicates(records: list[ProcessedRecord]) -> dict[tuple[str, str], list[ProcessedRecord]]:
    """Group records by project number and judge name.

    Because each project is judged twice, different judges for the same
    project are not treated as duplicates. Only repeated captures with the
    same judge are considered duplicate records."""
    groups: dict[tuple[str, str], list[ProcessedRecord]] = {}
    for r in records:
        if not r.project_number:
            continue
        groups.setdefault(_duplicate_key(r), []).append(r)
    return {k: v for k, v in groups.items() if len(v) > 1}


def _completeness_score(record: ProcessedRecord) -> int:
    values = record.model_dump()
    return sum(1 for v in values.values() if v not in (None, "", 0))


def resolve_duplicate(candidates: list[ProcessedRecord]) -> tuple[ProcessedRecord, list[ProcessedRecord]]:
    """Pick the best record among duplicates by OCR confidence, then
    completeness, then most recent timestamp. Returns (winner, losers)."""
    ranked = sorted(
        candidates,
        key=lambda r: (r.ocr_confidence, _completeness_score(r), r.processed_timestamp),
        reverse=True,
    )
    return ranked[0], ranked[1:]


def check_judge_score_consistency(records: list[ProcessedRecord]) -> None:
    """Ensure that when multiple judge sheets exist for the same project
    the final scores agree. If two or more valid/manual-review records
    with differing final_score are present for the same project number,
    mark them for manual review and add a validation message.

    This mutates `records` in-place.
    """
    # group by project number (case-insensitive)
    groups: dict[str, list[ProcessedRecord]] = {}
    for r in records:
        if not r.project_number:
            continue
        key = str(r.project_number).strip().upper()
        groups.setdefault(key, []).append(r)

    for proj, recs in groups.items():
        # consider only records that are not explicitly Invalid
        living = [r for r in recs if r.validation_status != ValidationStatus.INVALID]
        if len(living) < 2:
            continue
        # collect final scores present
        scores = [(r, r.final_score) for r in living if r.final_score is not None]
        if len(scores) < 2:
            continue
        # compare unique score values with tolerance
        unique_vals = {}
        for r, s in scores:
            unique_vals.setdefault(round(float(s), 4), []).append((r, s))
        if len(unique_vals) > 1:
            # mismatch -> mark all living records for this project as MANUAL_REVIEW
            score_list = ", ".join(
                f"{r.judge_name or r.image_filename}: {s!r}" for r, s in scores
            )
            for r in living:
                if r.validation_status == ValidationStatus.VALID:
                    r.validation_status = ValidationStatus.MANUAL_REVIEW
                msg = (r.validation_message + "; " if r.validation_message else "")
                r.validation_message = msg + f"score_discrepancy_between_judges: {score_list}"
