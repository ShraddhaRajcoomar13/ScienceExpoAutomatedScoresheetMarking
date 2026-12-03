from models import ValidationStatus
from validator import find_duplicates, resolve_duplicate, validate_record

from conftest import make_record


def test_valid_record_passes():
    record = make_record()
    result = validate_record(record)
    assert result.status == ValidationStatus.VALID
    assert result.messages == []


def test_missing_learner_name_is_invalid():
    record = make_record(learner_names=None)
    result = validate_record(record)
    assert result.status == ValidationStatus.INVALID
    assert any("learner name" in m.lower() for m in result.messages)


def test_missing_judge_is_invalid():
    record = make_record(judge_name=None)
    result = validate_record(record)
    assert result.status == ValidationStatus.INVALID


def test_missing_convener_is_manual_review_not_invalid():
    record = make_record(convener_name=None)
    result = validate_record(record)
    assert result.status == ValidationStatus.MANUAL_REVIEW


def test_invalid_grade():
    record = make_record(grade=25)
    result = validate_record(record)
    assert result.status == ValidationStatus.INVALID
    assert any("grade" in m.lower() for m in result.messages)


def test_impossible_score_out_of_range():
    record = make_record(method_score=999)
    result = validate_record(record)
    assert result.status == ValidationStatus.INVALID


def test_final_score_out_of_range():
    record = make_record(final_score=150)
    result = validate_record(record)
    assert result.status == ValidationStatus.INVALID


def test_low_confidence_forces_manual_review():
    record = make_record(ocr_confidence=42.0)
    result = validate_record(record)
    assert result.status == ValidationStatus.MANUAL_REVIEW


def test_initial_final_mismatch_flagged_manual_review():
    record = make_record(initial_mark=80, final_score=40)
    result = validate_record(record)
    assert result.status == ValidationStatus.MANUAL_REVIEW
    assert any("differs sharply" in m for m in result.messages)


def test_unrecognised_category_is_manual_review():
    record = make_record(category="XYZ")
    result = validate_record(record)
    assert result.status == ValidationStatus.MANUAL_REVIEW


def test_find_duplicates_groups_by_project_and_judge():
    a = make_record(project_number="PLA001", judge_name="Judge A", image_filename="a.jpg")
    b = make_record(project_number="PLA001", judge_name="Judge A", image_filename="b.jpg")
    c = make_record(project_number="PLA001", judge_name="Judge B", image_filename="c.jpg")
    duplicates = find_duplicates([a, b, c])
    assert ("PLA001", "JUDGE A") in duplicates
    assert len(duplicates[("PLA001", "JUDGE A")]) == 2
    assert ("PLA001", "JUDGE B") not in duplicates


def test_resolve_duplicate_keeps_higher_confidence():
    a = make_record(project_number="PLA001", ocr_confidence=99.0, image_filename="a.jpg")
    b = make_record(project_number="PLA001", ocr_confidence=60.0, image_filename="b.jpg")
    winner, losers = resolve_duplicate([a, b])
    assert winner.image_filename == "a.jpg"
    assert losers[0].image_filename == "b.jpg"


def test_check_judge_score_consistency_marks_manual_review():
    from models import ValidationStatus
    from validator import check_judge_score_consistency

    a = make_record(project_number="PLA001", judge_name="Judge A", final_score=90)
    b = make_record(project_number="PLA001", judge_name="Judge B", final_score=85)
    check_judge_score_consistency([a, b])
    assert a.validation_status == ValidationStatus.MANUAL_REVIEW
    assert b.validation_status == ValidationStatus.MANUAL_REVIEW
    assert a.validation_message is not None and "score_discrepancy_between_judges" in a.validation_message
