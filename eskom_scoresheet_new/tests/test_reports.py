import json

from models import ValidationStatus
from reports import write_json_backups, write_summary_report

from conftest import make_record


def test_write_json_backups_splits_valid_and_invalid(tmp_path):
    valid = make_record(project_number="PLA001", image_filename="a.jpg")
    invalid = make_record(project_number="PLA002", image_filename="b.jpg")
    invalid.validation_status = ValidationStatus.INVALID

    validated_path = tmp_path / "validated_records.json"
    failed_path = tmp_path / "failed_records.json"
    write_json_backups([valid, invalid], validated_path, failed_path)

    validated = json.loads(validated_path.read_text())
    failed = json.loads(failed_path.read_text())

    assert len(validated) == 1
    assert validated[0]["project_number"] == "PLA001"
    assert len(failed) == 1
    assert failed[0]["project_number"] == "PLA002"


def test_write_json_backups_appends_failed_records(tmp_path):
    valid = make_record(project_number="PLA001", image_filename="a.jpg")
    invalid = make_record(project_number="PLA002", image_filename="b.jpg")
    invalid.validation_status = ValidationStatus.INVALID
    invalid_two = make_record(project_number="PLA003", image_filename="c.jpg")
    invalid_two.validation_status = ValidationStatus.INVALID

    validated_path = tmp_path / "validated_records.json"
    failed_path = tmp_path / "failed_records.json"
    write_json_backups([valid, invalid], validated_path, failed_path)
    write_json_backups([valid, invalid_two], validated_path, failed_path)

    failed = json.loads(failed_path.read_text())

    assert len(failed) == 2
    assert [item["project_number"] for item in failed] == ["PLA002", "PLA003"]


def test_write_json_backups_appends_validated_records(tmp_path):
    valid = make_record(project_number="PLA001", image_filename="a.jpg")
    valid_two = make_record(project_number="PLA004", image_filename="d.jpg")
    invalid = make_record(project_number="PLA002", image_filename="b.jpg")
    invalid.validation_status = ValidationStatus.INVALID

    validated_path = tmp_path / "validated_records.json"
    failed_path = tmp_path / "failed_records.json"
    write_json_backups([valid, invalid], validated_path, failed_path)
    write_json_backups([valid_two, invalid], validated_path, failed_path)

    validated = json.loads(validated_path.read_text())

    assert len(validated) == 2
    assert [item["project_number"] for item in validated] == ["PLA001", "PLA004"]


def test_write_summary_report_contains_key_sections(tmp_path):
    records = [make_record(project_number="PLA001", image_filename="a.jpg")]
    batch_meta = {
        "run_timestamp": "2026-07-23T10:00:00",
        "processed_count": 1,
        "total_processing_time_seconds": 3.2,
        "avg_processing_time_seconds": 3.2,
        "avg_confidence": 95.0,
        "duplicate_count": 0,
        "ocr_failure_count": 0,
    }
    out = tmp_path / "processing_summary.txt"
    write_summary_report(records, batch_meta, out)

    content = out.read_text()
    assert "ESKOM EXPO SCORESHEET PROCESSING SUMMARY" in content
    assert "Images processed: 1" in content
    assert "Average final score" in content


def test_write_summary_report_includes_error_folder_snapshot(tmp_path):
    records = [make_record(project_number="PLA001", image_filename="a.jpg")]
    batch_meta = {
        "run_timestamp": "2026-07-23T10:00:00",
        "processed_count": 1,
        "total_processing_time_seconds": 3.2,
        "avg_processing_time_seconds": 3.2,
        "avg_confidence": 95.0,
        "duplicate_count": 0,
        "ocr_failure_count": 0,
    }
    input_root = tmp_path / "input"
    category_dir = input_root / "B-ENG" / "errors"
    category_dir.mkdir(parents=True)
    (category_dir / "fail1.jpg").write_text("img", encoding="utf-8")
    (category_dir / "fail2.png").write_text("img", encoding="utf-8")

    out = tmp_path / "processing_summary.txt"
    write_summary_report(records, batch_meta, out, input_folder=input_root, category_folders=["B-ENG"])

    content = out.read_text()
    assert "--- Error folder snapshot ---" in content
    assert "B-ENG" in content
    assert "fail1.jpg" in content
    assert "fail2.png" in content
