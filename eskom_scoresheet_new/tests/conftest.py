import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest

from models import Medal, ProcessedRecord, ValidationStatus


def make_record(**overrides) -> ProcessedRecord:
    defaults = dict(
        validation_status=ValidationStatus.VALID,
        project_number="PLA001",
        learner_names="Jane Doe",
        grade=10,
        school="Test High",
        region="KZN",
        category="ENG",
        project_title="A Test Project",
        introduction_score=12,
        method_score=16,
        results_discussion_conclusion_score=20,
        originality_creativity_value_score=12,
        written_presentation_score=8,
        interview_score=12,
        initial_mark=80,
        final_score=80,
        judge_name="Judge Judy",
        convener_name="Convener Carl",
        ocr_confidence=95.0,
        image_filename="img001.jpg",
        source_folder="B1",
    )
    defaults.update(overrides)
    record = ProcessedRecord(**defaults)
    record.assign_medal()
    return record


@pytest.fixture
def sample_record():
    return make_record()
