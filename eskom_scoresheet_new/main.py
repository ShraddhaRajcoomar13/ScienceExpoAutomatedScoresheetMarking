"""
Entry point. Orchestrates the full pipeline:

  discover folders -> per image: OCR (+ retry on low confidence) ->
  validate -> assign medal -> collect
  -> cross-batch duplicate resolution
  -> move images to processed/errors
  -> build workbook, JSON backups, summary report

Run: python main.py
Safe to rerun: images already moved to processed/errors on a prior run
are skipped (utils.list_images ignores those subfolders), and the
workbook/JSON/report are rebuilt fresh each run rather than appended to.
"""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

from tqdm import tqdm

import utils
from config import settings
from excel_writer import build_workbook
from logger import configure_logging, get_logger
from models import ProcessedRecord, ValidationStatus
from ocr import GeminiOCRClient
from reports import write_json_backups, write_summary_report
from validator import find_duplicates, resolve_duplicate, validate_record, check_judge_score_consistency

logger = get_logger(__name__)


def resolve_target_sheet_folder(record: ProcessedRecord, fallback_folder: str) -> str:
    project_number = (record.project_number or "").strip().upper()
    category = (record.category or "").strip().upper()
    if project_number:
        prefix = project_number[:3]
        if prefix in {"ENG", "ENP", "COM", "BIO", "AGR", "ANI", "EAR", "MAT", "PHY", "SOC", "PLA", "EVS"}:
            return f"B-{prefix}"
    if category:
        prefix = category[:3].upper()
        if prefix in {"ENG", "ENP", "COM", "BIO", "AGR", "ANI", "EAR", "MAT", "PHY", "SOC", "PLA", "EVS"}:
            return f"B-{prefix}"
    return fallback_folder


def process_image(client: GeminiOCRClient, image_path: Path, folder_name: str, confidence_threshold: float) -> ProcessedRecord:
    start = time.monotonic()
    result = client.extract(image_path)

    # Retry once on low confidence (spec: "if confidence < 90%, retry once")
    if result.error is None and result.confidence < confidence_threshold:
        logger.info("Low confidence (%.1f) for %s — retrying once", result.confidence, image_path.name)
        retry_result = client.extract(image_path)
        if retry_result.error is None and retry_result.confidence >= result.confidence:
            result = retry_result
            result.attempts = 2

    record = ProcessedRecord.from_extraction(
        result.extraction,
        confidence=result.confidence,
        image_path=image_path,
        source_folder=folder_name,
    )

    if result.error is not None:
        record.validation_status = ValidationStatus.INVALID
        record.validation_message = result.error
    else:
        record.assign_medal()
        raw_date = result.extraction.date if result.extraction else None
        validation = validate_record(record, raw_date=raw_date)
        record.validation_status = validation.status
        record.validation_message = "; ".join(validation.messages)
        if result.confidence < confidence_threshold and validation.status == ValidationStatus.VALID:
            record.validation_status = ValidationStatus.MANUAL_REVIEW
            record.validation_message = (record.validation_message + "; " if record.validation_message else "") + (
                f"OCR confidence {result.confidence:.1f} below threshold after retry"
            )

    elapsed = time.monotonic() - start
    logger.info(
        "Processed %s [%s] status=%s confidence=%.1f time=%.2fs",
        image_path.name, folder_name, record.validation_status.value, record.ocr_confidence, elapsed,
    )
    return record, elapsed, (result.error is not None)


def run() -> None:
    settings.ensure_folders()
    configure_logging(settings.logs_folder, settings.log_level)

    run_start = time.monotonic()
    run_timestamp = datetime.now().isoformat(timespec="seconds")

    folders = utils.discover_judging_folders(settings.input_folder, settings.judging_folders)
    missing = set(settings.judging_folders) - {f.name for f in folders}
    if missing:
        logger.warning("Judging folders not found under %s: %s", settings.input_folder, sorted(missing))
    if not folders:
        logger.error("No judging folders found under %s. Nothing to process.", settings.input_folder)
        return

    client = GeminiOCRClient(
        api_key=settings.gemini_api_key,
        model=settings.gemini_model,
        max_retries=settings.api_max_retries,
    )

    records_by_folder: dict[str, list[ProcessedRecord]] = {folder.name: [] for folder in folders}
    image_paths_by_record_id: dict[int, Path] = {}
    processed_count = 0
    ocr_failure_count = 0
    processing_times: list[float] = []
    confidences: list[float] = []

    for folder in folders:
        subfolders = utils.ensure_subfolders(folder)
        images = utils.list_images(folder)

        if not images:
            logger.info("No images to process in %s", folder.name)
            continue

        with ThreadPoolExecutor(max_workers=settings.max_workers) as executor:
            futures = {
                executor.submit(process_image, client, img, folder.name, settings.ocr_confidence_threshold): img
                for img in images
            }
            for future in tqdm(as_completed(futures), total=len(futures), desc=f"{folder.name}"):
                img = futures[future]
                try:
                    record, elapsed, ocr_failed = future.result()
                except Exception as exc:  # noqa: BLE001 - never let one image kill the batch
                    logger.exception("Unexpected failure processing %s: %s", img, exc)
                    record = ProcessedRecord(
                        image_filename=img.name,
                        source_folder=folder.name,
                        validation_status=ValidationStatus.INVALID,
                        validation_message=f"unexpected_error: {exc}",
                    )
                    elapsed, ocr_failed = 0.0, True

                processing_times.append(elapsed)
                confidences.append(record.ocr_confidence)
                if ocr_failed:
                    ocr_failure_count += 1
                processed_count += 1

                target_folder = resolve_target_sheet_folder(record, folder.name)
                records_by_folder.setdefault(target_folder, []).append(record)
                image_paths_by_record_id[id(record)] = img

    all_records = [r for recs in records_by_folder.values() for r in recs]

    # --- Cross-batch duplicate resolution ---
    duplicate_groups = find_duplicates(all_records)
    duplicate_count = 0
    for project_number, group in duplicate_groups.items():
        winner, losers = resolve_duplicate(group)
        for loser in losers:
            logger.info(
                "Duplicate project %s: keeping %s (confidence %.1f), dropping %s (confidence %.1f)",
                project_number, winner.image_filename, winner.ocr_confidence,
                loser.image_filename, loser.ocr_confidence,
            )
            loser.validation_status = ValidationStatus.INVALID
            loser.validation_message = (
                (loser.validation_message + "; " if loser.validation_message else "")
                + f"duplicate_of: {winner.image_filename}"
            )
            duplicate_count += 1

    # --- Check for inconsistent final scores across different judges ---
    try:
        check_judge_score_consistency(all_records)
    except Exception as exc:
        logger.warning("Failed to check judge score consistency: %s", exc)

    # --- Move images to processed/errors based on final status ---
    folder_paths = {folder.name: folder for folder in folders}
    for record in all_records:
        source_folder = record.source_folder or ""
        source_path = folder_paths.get(source_folder)
        if source_path is None:
            continue
        subfolders = utils.ensure_subfolders(source_path)
        img_path = image_paths_by_record_id.get(id(record))
        if img_path is None or not img_path.exists():
            continue
        dest = subfolders["errors"] if record.validation_status == ValidationStatus.INVALID else subfolders["processed"]
        try:
            utils.move_file(img_path, dest)
        except Exception as exc:
            logger.error("Could not move %s: %s", img_path, exc)

    total_time = time.monotonic() - run_start
    batch_meta = {
        "run_timestamp": run_timestamp,
        "processed_count": processed_count,
        "failed_count": sum(1 for r in all_records if r.validation_status == ValidationStatus.INVALID),
        "ocr_failure_count": ocr_failure_count,
        "duplicate_count": duplicate_count,
        "total_processing_time_seconds": round(total_time, 2),
        "avg_processing_time_seconds": round(sum(processing_times) / len(processing_times), 2) if processing_times else "N/A",
        "avg_confidence": round(sum(confidences) / len(confidences), 2) if confidences else "N/A",
    }

    try:
        build_workbook(records_by_folder, settings.workbook_path, batch_meta)
    except PermissionError:
        logger.error(
            "Could not write %s — close the file if it's open in Excel, then rerun.",
            settings.workbook_path,
        )

    write_json_backups(all_records, settings.validated_json_path, settings.failed_json_path)
    write_summary_report(all_records, batch_meta, settings.summary_report_path)

    logger.info("Run complete: %s", batch_meta)


if __name__ == "__main__":
    run()
