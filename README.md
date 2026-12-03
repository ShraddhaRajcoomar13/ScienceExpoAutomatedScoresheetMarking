# Science Expo Scoresheet Automation

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Google Gemini](https://img.shields.io/badge/OCR-Google%20Gemini-4285F4?logo=google&logoColor=white)
![Pydantic](https://img.shields.io/badge/Validation-Pydantic-E92063?logo=pydantic&logoColor=white)
![OpenPyXL](https://img.shields.io/badge/Excel-OpenPyXL-217346?logo=microsoftexcel&logoColor=white)
![Pandas](https://img.shields.io/badge/Data-Pandas-150458?logo=pandas&logoColor=white)
![Pytest](https://img.shields.io/badge/Testing-Pytest%20(45%20passed)-0A9EDC?logo=pytest&logoColor=white)
![Document AI](https://img.shields.io/badge/Pipeline-Document%20OCR%20%26%20Scoring-6E40C9)

Production-grade OCR pipeline that reads judging score-sheet photos from one or more judging folders (`B*`), extracts structured data with an OCR service, validates it, ranks projects, assigns medals, recommends awards, and produces a single `JudgingResults.xlsx` workbook plus JSON backups and a plain-text run summary.

This README documents the system's assumptions, caveats, and inner workings so conveners can safely operate and extend the pipeline.

## Requirements

- Python 3.12+ (developed and tested on CPython 3.14)
- A Gemini-compatible API key (set `GEMINI_API_KEY` in `.env`) or an alternate OCR client configured in `ocr.py`.

## Installation

```bash
python3 -m venv .venv
.venv\Scripts\activate      # Windows
pip install -r requirements.txt
cp .env.example .env
# edit .env: set GEMINI_API_KEY, INPUT_FOLDER, OUTPUT_FOLDER, and any other settings
```

## High-Level Pipeline

1. Discover judging folders (configured via `config.py`).
2. For each image: OCR extraction $\rightarrow$ build `ProcessedRecord` $\rightarrow$ validate.
3. Assign medals (based on `final_score`) immediately after parsing.
4. Resolve duplicates (same project number captured multiple times by the same judge), keeping the best record.
5. Check judge-score consistency for the same project judged more than once; if scores disagree, flag records for manual review.
6. Build `JudgingResults.xlsx` and ancillary outputs.

Run the pipeline:

```bash
python main.py
```

## Outputs (in `OUTPUT_FOLDER`)

- `JudgingResults.xlsx`: folder sheets, medal sheets, `Overall Rankings`, `Award Recommendations`, `LoadedData`, and `Dashboard`.
- `validated_records.json`: every record with status `Valid` or `Manual Review Required`.
- `failed_records.json`: every `Invalid` record (with reason).
- `processing_summary.txt`: human-readable run summary and snapshots.
- `logs/pipeline.log`: rotating file + console logs.

See `sample_output/` for a complete synthetic example.

> **Important:** Awards, overall rankings, and medal lists are generated only from records that are not flagged with a score discrepancy between judges (see *Score Consistency Rule* below). Folder sheets and `LoadedData` include all usable records (including manual-review ones) so conveners can inspect and resolve issues.

## Key Behaviours, Caveats & Assumptions

- **Project identity:** `project_number` is normalised (e.g., `pla 1` $\rightarrow$ `PLA001`) and used as the canonical identifier.
- **Duplicate detection:** Duplicates are grouped by `(project_number, judge_name)`. Multiple captures from the *same judge* are treated as duplicates and resolved by `ocr_confidence`, completeness, then timestamp. Different judges for the same project are preserved as distinct records (the common real-world case where each project is judged twice).
- **Score consistency rule:** When two or more non-Invalid records for the same `project_number` exist and contain differing `final_score` values, the pipeline marks those records as `Manual Review Required` and writes a `validation_message` with the `score_discrepancy_between_judges` tag listing judge names and scores. Flagged records are excluded from `Overall Rankings`, medal sheets, and `Award Recommendations` until resolved.
- **Medal assignment & awards:** Medals and award shortlists are strictly derived from `final_score`. If score discrepancies exist, that project is removed from award/medal consideration until manual resolution.
- **LoadedData sheet:** The workbook includes a `LoadedData` sheet that is either read from an external `Master.xlsx` / `JudgingResults.xlsx` (if present) or synthesized from the pipeline `ProcessedRecord`s. It includes `School`, `Quintile`, `GenderL1`, `RaceL1`, etc., and a `Final Score` column populated using the best (highest) `final_score` observed for that `project_number` from available judge sheets. Projects with score discrepancies remain visible in `LoadedData` so conveners can see the conflict.
- **Overall Rankings ordering:** Rows are grouped and sorted by `Category` (A $\rightarrow$ Z) first, then by `final_score` (descending), interview, originality, and project number for stable ordering.
- **Top-10 quintile awards:** The awards engine includes a *"Top 10 Best Performing Quintile 1-4"* shortlist for Primary and High School bands. Quintile is read from `LoadedData` (parsed flexibly: `Q1`, `1`, `Quintile 1`, etc.); projects lacking quintile data are excluded from these lists.
- **OCR & retries:** Extraction is retried once when confidence falls below the configured threshold (default `90%`). Low-confidence records may be marked `Manual Review Required` even if they pass other validations.

## Operational Guidance

- Conveners should **not** edit `JudgingResults.xlsx` directly while the pipeline is running. The workbook is rebuilt each run and saved atomically (`.tmp.xlsx` $\rightarrow$ replace).
- When a `score_discrepancy_between_judges` appears in validation messages, inspect both judge sheets in the folder sheets, resolve the score with the conveners, and re-run the pipeline (or update `LoadedData` / the master source if using an external Master workbook).
- To automate the *"Best Overall Female Learner"* award, add a gender column to your source `LoadedData`/Master workbook and/or the OCR schema so the pipeline can read a reliable field (otherwise entries are flagged for manual designation).

## Extending the Pipeline

- **New judging folder:** Add it to `judging_folders` in `config.py` or update `DEFAULT_JUDGING_FOLDERS`.
- **New award:** Add a ranking function (`filter` $\rightarrow$ `sort` $\rightarrow$ `_rank_entries`) in `awards.py` and register it in `build_award_recommendations`.
- **Change score thresholds:** Update `models.ProcessedRecord.assign_medal()` for medal bands.

## Testing

Run tests locally (no live OCR calls):

```bash
.venv\Scripts\activate
python -m pytest -q
```

The repository includes unit tests covering validation, duplicate resolution, awards, workbook generation, and reports (`45` passing tests).

## Project Structure

- `main.py` — Pipeline orchestration and entry point.
- `ocr.py` — Gemini OCR client wrapper, image preparation, and retry logic.
- `models.py` — Pydantic schemas, project number normalisation, and medal assignment.
- `validator.py` — Validation rules, duplicate detection, and judge-score consistency checks.
- `excel_writer.py` — Builds `JudgingResults.xlsx` (`LoadedData`, folder sheets, `Overall Rankings`, medals, awards, and `Dashboard`).
- `awards.py` — Award shortlists, quintile/gender lookups, and special recognition flags.
- `analytics.py` — Dashboard summary counts, distributions, and group averages.
- `reports.py` — JSON backups (`validated_records.json`, `failed_records.json`) and `processing_summary.txt`.
- `tests/` — Pytest unit test suite.
