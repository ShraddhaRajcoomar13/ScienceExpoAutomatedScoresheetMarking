"""
Award Recommendation Engine.

Produces Top-5 shortlists (rank, project, reasoning) for each award
category, built purely from validated/manual-review records. Grade bands:
Primary = grades 4-7, High School = grades 8-12 (standard SA schooling
convention) — adjust PRIMARY_GRADES/HIGH_SCHOOL_GRADES if your region
differs.

NOTE on "Best Overall Female Learner": the OCR schema (spec-defined) has
no gender field, and inferring gender from a first name is unreliable and
inappropriate to bake into an automated ranking. This category is
produced but every entry is flagged for manual designation rather than
guessed — see `_female_learner_award`.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from models import ProcessedRecord

LOOKUP_COLUMNS = [
    "School",
    "Quintile",
    "RaceL1",
    "RaceL2",
    "GenderL1",
    "GenderL2",
]

PRIMARY_GRADES = set(range(4, 8))
HIGH_SCHOOL_GRADES = set(range(8, 13))

TOP_N = 5


def _rank_entries(records: list[ProcessedRecord], reasoning_fn, top_n: int = TOP_N) -> list[dict]:
    entries = []
    for rank, r in enumerate(records[:top_n], start=1):
        entries.append(
            {
                "rank": rank,
                "project_number": r.project_number,
                "learner_names": r.learner_names,
                "school": r.school,
                "grade": r.grade,
                "category": r.category,
                "final_score": r.final_score,
                "medal": r.medal,
                "reasoning": reasoning_fn(r),
            }
        )
    return entries


def _best_overall(records: list[ProcessedRecord], grade_filter: set[int] | None) -> list[dict]:
    pool = [r for r in records if r.final_score is not None]
    if grade_filter is not None:
        pool = [r for r in pool if r.grade in grade_filter]
    pool.sort(key=lambda r: -r.final_score)
    return _rank_entries(
        pool,
        lambda r: f"Final score {r.final_score:.1f} — top overall performance in this band.",
    )


def _is_female_gender(value: object) -> bool:
    if value is None:
        return False
    if not isinstance(value, str):
        return False
    normalized = value.strip().lower()
    return normalized in {"female", "f", "girl", "woman", "w", "she/her"}


def _is_missing_value(value: object) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and pd.isna(value):
        return True
    if isinstance(value, str) and not value.strip():
        return True
    return False


def _is_solo_female_project(row: object) -> bool:
    if not hasattr(row, "get"):
        return False
    gender_l1 = row.get("GenderL1")
    gender_l2 = row.get("GenderL2")
    name_l1 = row.get("NameL1")
    name_l2 = row.get("NameL2")

    has_primary_learner = not _is_missing_value(name_l1)
    has_secondary_learner = not _is_missing_value(name_l2)
    has_primary_female = _is_female_gender(gender_l1)
    has_secondary_female = _is_female_gender(gender_l2)

    if not has_primary_learner:
        return False
    if has_secondary_learner:
        return False
    if not has_primary_female:
        return False
    if has_secondary_female:
        return False
    return True


def _parse_quintile(value: object) -> int | None:
    if value is None:
        return None
    if isinstance(value, float) and pd.isna(value):
        return None
    if isinstance(value, int):
        return value if 1 <= value <= 5 else None

    text = str(value).strip().upper()
    if not text:
        return None
    if text.startswith("QUINTILE"):
        text = text[len("QUINTILE"):].strip()
    if text.startswith("Q"):
        text = text[1:].strip()
    if text.isdigit():
        try:
            quintile = int(text)
            return quintile if 1 <= quintile <= 5 else None
        except ValueError:
            return None
    return None


def _load_master_lookup() -> dict[str, dict[str, object]]:
    workbook_candidates = [
        Path.cwd() / "output" / "Master.xlsx",
        Path.cwd() / "Master.xlsx",
        Path.cwd() / "output" / "JudgingResults.xlsx",
        Path.cwd() / "JudgingResults.xlsx",
        Path(__file__).resolve().parent / "output" / "Master.xlsx",
        Path(__file__).resolve().parent.parent / "output" / "Master.xlsx",
        Path(__file__).resolve().parent / "output" / "JudgingResults.xlsx",
        Path(__file__).resolve().parent.parent / "output" / "JudgingResults.xlsx",
    ]

    for workbook_path in workbook_candidates:
        if not workbook_path.exists():
            continue
        try:
            sheet = pd.read_excel(workbook_path, sheet_name="Loadeddata")
        except Exception:
            try:
                sheet = pd.read_excel(workbook_path, sheet_name="LoadedData")
            except Exception:
                continue

        lookup: dict[str, dict[str, object]] = {}
        for _, row in sheet.iterrows():
            project_number = row.get("Project Number")
            if project_number is None:
                continue
            project_key = str(project_number).strip().upper()
            if not project_key:
                continue
            lookup[project_key] = {
                "school": row.get("School"),
                "quintile": row.get("Quintile"),
                "race_l1": row.get("RaceL1"),
                "race_l2": row.get("RaceL2"),
                "gender_l1": row.get("GenderL1"),
                "gender_l2": row.get("GenderL2"),
                "is_solo_female": _is_solo_female_project(row),
            }
        _MASTER_LOOKUP_CACHE = lookup
        return lookup

    _MASTER_LOOKUP_CACHE = {}
    return {}


def _female_learner_award(records: list[ProcessedRecord]) -> list[dict]:
    lookup = _load_master_lookup()
    if not lookup:
        return [
            {
                "rank": 1,
                "project_number": None,
                "learner_names": None,
                "school": None,
                "grade": None,
                "category": None,
                "final_score": None,
                "medal": None,
                "reasoning": (
                    "No solo-female designation was found in Master.xlsx / Loadeddata; verify the "
                    "GenderL1/GenderL2 and learner-name columns or select manually from Overall Rankings."
                ),
            }
        ]

    female_pool = []
    for record in records:
        if record.final_score is None or record.project_number is None:
            continue
        project_key = str(record.project_number).strip().upper()
        project_lookup = lookup.get(project_key)
        if project_lookup and project_lookup.get("is_solo_female", False):
            female_pool.append(record)

    if not female_pool:
        return [
            {
                "rank": 1,
                "project_number": None,
                "learner_names": None,
                "school": None,
                "grade": None,
                "category": None,
                "final_score": None,
                "medal": None,
                "reasoning": (
                    "Master.xlsx / Loadeddata does not mark any matching project numbers as solo female; "
                    "confirm the gender columns and learner-name fields or select this award manually."
                ),
            }
        ]

    female_pool.sort(key=lambda r: -r.final_score)
    return _rank_entries(
        female_pool,
        lambda r: (
            "Master.xlsx / Loadeddata indicates a solo female learner via GenderL1/GenderL2 and "
            f"ranked by final score {r.final_score:.1f}. If gender data is missing in future exports, "
            "add a dedicated gender field to the OCR schema."
        ),
    )


def _top_quintile_best_performers(records: list[ProcessedRecord], grade_filter: set[int] | None) -> list[dict]:
    lookup = _load_master_lookup()
    if not lookup:
        return [
            {
                "rank": 1,
                "project_number": None,
                "learner_names": None,
                "school": None,
                "grade": None,
                "category": None,
                "final_score": None,
                "medal": None,
                "reasoning": (
                    "No quintile data was found in Master.xlsx / Loadeddata; "
                    "verify the Quintile column or select the top performers manually."
                ),
            }
        ]

    pool = []
    for record in records:
        if record.final_score is None or record.project_number is None:
            continue
        if grade_filter is not None and record.grade not in grade_filter:
            continue
        project_key = str(record.project_number).strip().upper()
        project_lookup = lookup.get(project_key)
        if not project_lookup:
            continue
        quintile = _parse_quintile(project_lookup.get("quintile"))
        if quintile not in {1, 2, 3, 4}:
            continue
        pool.append((record, project_lookup))

    if not pool:
        return [
            {
                "rank": 1,
                "project_number": None,
                "learner_names": None,
                "school": None,
                "grade": None,
                "category": None,
                "final_score": None,
                "medal": None,
                "reasoning": (
                    "No top performers were found for Quintile 1-4 in this grade band; "
                    "confirm the Quintile data in Master.xlsx / Loadeddata."
                ),
            }
        ]

    pool.sort(key=lambda item: -item[0].final_score)

    def reasoning_fn(item):
        record, project_lookup = item
        quintile_value = project_lookup.get("quintile")
        return (
            f"Final score {record.final_score:.1f} — top 10 performer from Quintile {quintile_value} "
            "school in this grade band."
        )

    return [
        {
            "rank": rank,
            "project_number": item[0].project_number,
            "learner_names": item[0].learner_names,
            "school": item[0].school,
            "grade": item[0].grade,
            "category": item[0].category,
            "final_score": item[0].final_score,
            "medal": item[0].medal,
            "reasoning": reasoning_fn(item),
        }
        for rank, item in enumerate(pool[:10], start=1)
    ]


def _best_energy_engineering(records: list[ProcessedRecord]) -> list[dict]:
    pool = [
        r for r in records
        if r.final_score is not None and (r.category or "").strip().upper() in {"ENG", "ENP"}
    ]
    pool.sort(key=lambda r: -r.final_score)
    return _rank_entries(
        pool,
        lambda r: f"Category {r.category}, final score {r.final_score:.1f}.",
    )


def _most_innovative(records: list[ProcessedRecord]) -> list[dict]:
    pool = [r for r in records if r.originality_creativity_value_score is not None]
    pool.sort(key=lambda r: -r.originality_creativity_value_score)
    return _rank_entries(
        pool,
        lambda r: f"Originality/creativity/value score {r.originality_creativity_value_score:.1f} (highest in the pool).",
    )


def _best_scientific_method(records: list[ProcessedRecord]) -> list[dict]:
    pool = [r for r in records if r.method_score is not None]
    pool.sort(key=lambda r: -r.method_score)
    return _rank_entries(
        pool,
        lambda r: f"Method score {r.method_score:.1f} — strongest experimental design/methodology.",
    )


def _best_interview(records: list[ProcessedRecord]) -> list[dict]:
    pool = [r for r in records if r.interview_score is not None]
    pool.sort(key=lambda r: -r.interview_score)
    return _rank_entries(
        pool,
        lambda r: f"Interview score {r.interview_score:.1f} — strongest defence/understanding of the project.",
    )


def _best_written_presentation(records: list[ProcessedRecord]) -> list[dict]:
    pool = [r for r in records if r.written_presentation_score is not None]
    pool.sort(key=lambda r: -r.written_presentation_score)
    return _rank_entries(
        pool,
        lambda r: f"Written presentation score {r.written_presentation_score:.1f}.",
    )


def build_award_recommendations(records: list[ProcessedRecord]) -> dict[str, list[dict]]:
    return {
        "Best Overall Primary School Learner": _best_overall(records, PRIMARY_GRADES),
        "Top 10 Best Performing Quintile 1-4 Primary School Learners": _top_quintile_best_performers(records, PRIMARY_GRADES),
        "Best Overall Female Learner": _female_learner_award(records),
        "Best Overall High School Learner": _best_overall(records, HIGH_SCHOOL_GRADES),
        "Top 10 Best Performing Quintile 1-4 High School Learners": _top_quintile_best_performers(records, HIGH_SCHOOL_GRADES),
        "Best Energy & Engineering Project": _best_energy_engineering(records),
        "Most Innovative Project": _most_innovative(records),
        "Best Scientific Method": _best_scientific_method(records),
        "Best Interview Performance": _best_interview(records),
        "Best Written Presentation": _best_written_presentation(records),
    }


def detect_special_recognition_flags(record: ProcessedRecord) -> list[str]:
    """'Suggested Intelligence' pattern flags for one record — used by
    reports.py, not the workbook, to surface qualitative call-outs."""
    flags: list[str] = []

    if record.interview_score is not None and record.written_presentation_score is not None:
        if record.interview_score >= 12 and record.written_presentation_score <= 5:
            flags.append("Excellent interview but weak written work")

    if record.originality_creativity_value_score is not None and record.written_presentation_score is not None:
        if record.originality_creativity_value_score >= 12 and record.written_presentation_score <= 5:
            flags.append("Excellent originality but poor presentation")

    if record.final_score is not None and record.final_score >= 90:
        flags.append("Unusually high score — verify against source image")
    if record.final_score is not None and record.final_score <= 20:
        flags.append("Unusually low score — verify against source image")

    if not record.judge_name:
        flags.append("Missing judge signature")
    if not record.convener_name:
        flags.append("Missing convener name")

    if record.final_score is not None and record.final_score >= 85:
        flags.append("Candidate for special recognition")

    return flags
