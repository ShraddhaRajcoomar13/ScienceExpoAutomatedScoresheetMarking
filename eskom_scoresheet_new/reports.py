"""
JSON backups (validated_records.json / failed_records.json) and the
human-readable processing_summary.txt.
"""

from __future__ import annotations

import json
from pathlib import Path

from awards import detect_special_recognition_flags
from models import ProcessedRecord, ValidationStatus


def write_json_backups(
    all_records: list[ProcessedRecord],
    validated_path: Path,
    failed_path: Path,
) -> None:
    validated = [r.model_dump(mode="json") for r in all_records if r.validation_status != ValidationStatus.INVALID]
    failed = [r.model_dump(mode="json") for r in all_records if r.validation_status == ValidationStatus.INVALID]

    validated_path.parent.mkdir(parents=True, exist_ok=True)

    existing_validated: list[dict] = []
    if validated_path.exists():
        try:
            existing_content = validated_path.read_text(encoding="utf-8")
            if existing_content.strip():
                parsed = json.loads(existing_content)
                if isinstance(parsed, list):
                    existing_validated = parsed
        except (json.JSONDecodeError, UnicodeDecodeError):
            existing_validated = []

    validated_path.write_text(json.dumps(existing_validated + validated, indent=2), encoding="utf-8")

    existing_failed: list[dict] = []
    if failed_path.exists():
        try:
            existing_content = failed_path.read_text(encoding="utf-8")
            if existing_content.strip():
                parsed = json.loads(existing_content)
                if isinstance(parsed, list):
                    existing_failed = parsed
        except (json.JSONDecodeError, UnicodeDecodeError):
            existing_failed = []

    failed_path.write_text(json.dumps(existing_failed + failed, indent=2), encoding="utf-8")


def write_summary_report(
    all_records: list[ProcessedRecord],
    batch_meta: dict,
    output_path: Path,
    *,
    input_folder: Path | None = None,
    category_folders: list[str] | None = None,
) -> None:
    total = len(all_records)
    invalid = [r for r in all_records if r.validation_status == ValidationStatus.INVALID]
    manual_review = [r for r in all_records if r.validation_status == ValidationStatus.MANUAL_REVIEW]
    valid = [r for r in all_records if r.validation_status == ValidationStatus.VALID]

    scores = [r.final_score for r in all_records if r.final_score is not None]
    avg_score = round(sum(scores) / len(scores), 2) if scores else "N/A"

    missing_values = sum(
        1 for r in all_records
        for field in ("learner_names", "school", "judge_name", "convener_name", "project_number")
        if getattr(r, field) in (None, "")
    )

    avg_processing_time = batch_meta.get("avg_processing_time_seconds", "N/A")

    lines = [
        "=" * 70,
        "ESKOM EXPO SCORESHEET PROCESSING SUMMARY",
        "=" * 70,
        f"Generated: {batch_meta.get('run_timestamp', 'N/A')}",
        "",
        f"Images processed: {batch_meta.get('processed_count', total)}",
        f"Images failed (moved to Errors): {len(invalid)}",
        f"Total processing time: {batch_meta.get('total_processing_time_seconds', 'N/A')} s",
        f"Average processing time per image: {avg_processing_time} s",
        "",
        "--- Validation ---",
        f"Valid: {len(valid)}",
        f"Manual review required: {len(manual_review)}",
        f"Invalid / failed: {len(invalid)}",
        f"OCR failures: {batch_meta.get('ocr_failure_count', 0)}",
        f"Missing key values across all records: {missing_values}",
        "",
        "--- Scoring ---",
        f"OCR accuracy (avg confidence): {batch_meta.get('avg_confidence', 'N/A')}",
        f"Average final score: {avg_score}",
        "",
        "--- Medals ---",
    ]
    medal_counts: dict[str, int] = {}
    for r in all_records:
        medal_counts[r.medal.value] = medal_counts.get(r.medal.value, 0) + 1
    for medal, count in medal_counts.items():
        lines.append(f"{medal}: {count}")

    lines += [
        "",
        f"Duplicate projects resolved: {batch_meta.get('duplicate_count', 0)}",
        "",
        "--- Records flagged for manual review ---",
    ]
    for r in manual_review:
        flags = detect_special_recognition_flags(r)
        reason = "; ".join(r.validation_message.split(",")) if r.validation_message else "low OCR confidence"
        lines.append(f"  [{r.source_folder}] {r.project_number or r.image_filename}: {reason}")
        if flags:
            lines.append(f"      Suggested intelligence: {'; '.join(flags)}")

    lines += ["", "--- Error folder snapshot ---"]
    error_snapshots: list[str] = []
    root = input_folder or Path("./input")
    folders_to_scan = category_folders or []
    if not folders_to_scan:
        if root.exists():
            folders_to_scan = [p.name for p in root.iterdir() if p.is_dir() and p.name.startswith("B-")]
        else:
            folders_to_scan = []

    for folder_name in sorted(folders_to_scan):
        folder_path = root / folder_name / "errors"
        if not folder_path.exists():
            continue
        image_names = sorted(
            p.name
            for p in folder_path.iterdir()
            if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp", ".heic", ".heif", ".avif", ".jpe", ".jfif", ".jfi"}
        )
        if not image_names:
            continue
        error_snapshots.append(f"{folder_name}: [{', '.join(image_names)}]")

    if error_snapshots:
        lines.extend(error_snapshots)
    else:
        lines.append("No error images found in category error folders.")

    lines += ["", "=" * 70]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
