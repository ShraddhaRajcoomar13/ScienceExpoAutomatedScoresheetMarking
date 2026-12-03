"""
Pydantic models shared across the pipeline.

`ScoreSheetExtraction` mirrors exactly the flat OCR schema from the spec.
`ProcessedRecord` wraps an extraction with pipeline metadata (confidence,
validation outcome, medal, file provenance) and is the unit that flows
into Excel, JSON backups, analytics, and the award engine.
"""

from __future__ import annotations

import re
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional, Union

from pydantic import BaseModel, Field, field_validator


class Medal(str, Enum):
    GOLD = "Gold"
    SILVER = "Silver"
    BRONZE = "Bronze"
    HIGHLY_COMMENDED = "Highly Commended"
    NO_MEDAL = "No Medal"


class ValidationStatus(str, Enum):
    VALID = "Valid"
    INVALID = "Invalid"
    MANUAL_REVIEW = "Manual Review Required"


class ScoreSheetExtraction(BaseModel):
    """Raw OCR extraction. All fields optional/nullable because OCR can miss
    or misread anything — validation (not this model) is what decides if a
    record is usable."""

    learner_names: Optional[str] = None
    grade: Optional[int] = None
    school: Optional[str] = None
    region: Optional[str] = None
    project_title: Optional[str] = None
    category: Optional[str] = None
    #project_number: Optional[str] = None
    project_number: Optional[Union[int, str]] = None

    introduction_score: Optional[float] = None
    method_score: Optional[float] = None
    results_discussion_conclusion_score: Optional[float] = None
    originality_creativity_value_score: Optional[float] = None
    written_presentation_score: Optional[float] = None
    interview_score: Optional[float] = None
    initial_mark: Optional[float] = None
    final_score_after_discussion: Optional[float] = None

    judge_name: Optional[str] = None
    date: Optional[str] = None
    convener_name: Optional[str] = None

    @field_validator(
        "learner_names", "school", "region", "project_title", "category",
        "project_number", "judge_name", "date", "convener_name",
        mode="before",
    )
    @classmethod
    def _blank_to_none(cls, v):
        if isinstance(v, str) and v.strip() == "":
            return None
        return v


class OCRResult(BaseModel):
    """What ocr.py hands back to the pipeline for one image."""

    extraction: Optional[ScoreSheetExtraction]
    confidence: float = Field(ge=0.0, le=100.0)
    raw_response_text: str
    attempts: int = 1
    error: Optional[str] = None


class ValidationResult(BaseModel):
    status: ValidationStatus
    messages: list[str] = Field(default_factory=list)

    @property
    def is_usable(self) -> bool:
        """Manual-review records still get written to the workbook (flagged),
        invalid records go to Errors and are excluded from the workbook."""
        return self.status in (ValidationStatus.VALID, ValidationStatus.MANUAL_REVIEW)


class ProcessedRecord(BaseModel):
    """Full row for one score sheet: extraction + pipeline metadata."""

    project_number: Optional[str] = None
    learner_names: Optional[str] = None
    grade: Optional[int] = None
    school: Optional[str] = None
    region: Optional[str] = None
    category: Optional[str] = None
    project_title: Optional[str] = None

    introduction_score: Optional[float] = None
    method_score: Optional[float] = None
    results_discussion_conclusion_score: Optional[float] = None
    originality_creativity_value_score: Optional[float] = None
    written_presentation_score: Optional[float] = None
    interview_score: Optional[float] = None
    initial_mark: Optional[float] = None
    final_score: Optional[float] = None

    judge_name: Optional[str] = None
    convener_name: Optional[str] = None

    medal: Medal = Medal.NO_MEDAL
    ocr_confidence: float = 0.0
    validation_status: ValidationStatus = ValidationStatus.INVALID
    validation_message: str = ""

    processed_timestamp: str = Field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    image_filename: str = ""
    source_folder: str = ""

    @classmethod
    def from_extraction(
        cls,
        extraction: Optional[ScoreSheetExtraction],
        *,
        confidence: float,
        image_path: Path,
        source_folder: str,
    ) -> "ProcessedRecord":
        e = extraction or ScoreSheetExtraction()
        final = e.final_score_after_discussion if e.final_score_after_discussion is not None else e.initial_mark
        return cls(
            project_number=_normalise_project_number(e.project_number, e.category),
            learner_names=e.learner_names,
            grade=e.grade,
            school=e.school,
            region=e.region,
            category=e.category,
            project_title=e.project_title,
            introduction_score=e.introduction_score,
            method_score=e.method_score,
            results_discussion_conclusion_score=e.results_discussion_conclusion_score,
            originality_creativity_value_score=e.originality_creativity_value_score,
            written_presentation_score=e.written_presentation_score,
            interview_score=e.interview_score,
            initial_mark=e.initial_mark,
            final_score=final,
            judge_name=e.judge_name,
            convener_name=e.convener_name,
            ocr_confidence=confidence,
            image_filename=image_path.name,
            source_folder=source_folder,
        )

    def assign_medal(self) -> None:
        score = self.final_score
        if score is None:
            self.medal = Medal.NO_MEDAL
            return
        if score >= 80:
            self.medal = Medal.GOLD
        elif score >= 70:
            self.medal = Medal.SILVER
        elif score >= 60:
            self.medal = Medal.BRONZE
        elif score >= 50:
            self.medal = Medal.HIGHLY_COMMENDED
        else:
            self.medal = Medal.NO_MEDAL


_PROJECT_NUMBER_RE = re.compile(r"^([A-Za-z]*)0*([0-9]+)$")


# def _normalise_project_number(raw: Optional[str]) -> Optional[str]:
#     """Normalise e.g. 'pla1' / 'PLA 001' / '12' into a sortable canonical
#     form ('PLA001', '012') without inventing data that wasn't there."""
#     if raw is None:
#         return None
#     cleaned = raw.strip().upper().replace(" ", "").replace("-", "")
#     match = _PROJECT_NUMBER_RE.match(cleaned)
#     if not match:
#         return cleaned or None
#     prefix, digits = match.groups()
#     return f"{prefix}{int(digits):03d}" if digits else cleaned

def _normalise_project_number(raw: Optional[Union[str, int]], category: Optional[str]) -> Optional[str]:
    """Normalise e.g. 'pla1' / 'PLA 001' / '12' into a sortable canonical
    form ('PLA001', '012') without inventing data that wasn't there."""
    if raw is None:
        return None
    # Ensure raw is a string for processing
    if isinstance(raw, int):
        raw = str(raw)
    cleaned = raw.strip().upper().replace(" ", "").replace("-", "")
    match = _PROJECT_NUMBER_RE.match(cleaned)
    if not match:
        return cleaned or None
    prefix, digits = match.groups()
    # if prefix is empty and category is provided, use the first three letters of the category as prefix
    if not prefix and category:
        prefix = category.strip().upper()[:3]
    return f"{prefix}{int(digits):03d}" if digits else cleaned
