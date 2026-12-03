# Eskom Expo Scoresheet Automation

Production-grade OCR pipeline that reads judging score-sheet photos from
one or more judging folders (`B*`), extracts structured data with an OCR
service, validates it, ranks projects, assigns medals, recommends
awards, and produces a single `JudgingResults.xlsx` workbook plus JSON
backups and a plain-text run summary.

This README documents the system's assumptions, caveats, and inner
workings so conveners can safely operate and extend the pipeline.

## Requirements

- Python 3.12+ (developed and tested on CPython 3.14)
- A Gemini-compatible API key (set `GEMINI_API_KEY` in `.env`) or an
  alternate OCR client configured in `ocr.py`.

## Installation

```bash
python3 -m venv .venv
.venv\Scripts\activate      # Windows
pip install -r requirements.txt
cp .env.example .env
# edit .env: set GEMINI_API_KEY, INPUT_FOLDER, OUTPUT_FOLDER, and any other settings
```

## High-level pipeline

- Discover judging folders (configured via `config.py`).
- For each image: OCR extraction → build `ProcessedRecord` → validate.
- Assign medals (based on `final_score`) immediately after parsing.
- Resolve duplicates (same project number captured multiple times by
  the same judge) keeping the best record.
- Check judge-score consistency for the same project judged more than
  once; if scores disagree, flag records for manual review.
- Build `JudgingResults.xlsx` and ancillary outputs.

Run the pipeline:

```bash
python main.py
```

## Outputs (in `OUTPUT_FOLDER`)

- `JudgingResults.xlsx`: folder sheets, medal sheets, `Overall Rankings`,
  `Award Recommendations`, `LoadedData`, and `Dashboard`.
- `validated_records.json`: every record with status `Valid` or
  `Manual Review Required`.
- `failed_records.json`: every `Invalid` record (with reason).
- `processing_summary.txt`: human-readable run summary and snapshots.
- `logs/pipeline.log`: rotating file + console logs.

See `sample_output/` for a complete synthetic example.

**Important:** awards/overall/medal lists are generated only from
records that are not flagged with a score discrepancy between judges
(see Score Consistency below). Folder sheets and `LoadedData` include
all usable records (including manual-review ones) so conveners can
inspect and resolve issues.

## Key behaviours, caveats and assumptions

- **Project identity:** `project_number` is normalised (e.g. `pla 1` →
  `PLA001`) and used as the canonical identifier.
- **Duplicate detection:** duplicates are grouped by `(project_number,
  judge_name)`. Multiple captures from the *same judge* are treated as
  duplicates and resolved by `ocr_confidence`, completeness, then
  timestamp. Different judges for the same project are preserved as
  distinct records (the common real-world case where each project is
  judged twice).
- **Score consistency rule:** when two or more non-Invalid records for
  the same `project_number` exist and they contain differing
  `final_score` values, the pipeline marks those records as
  `Manual Review Required` and writes a `validation_message` with the
  `score_discrepancy_between_judges` tag listing judge names and scores.
  Such flagged records are excluded from `Overall Rankings`, medal
  sheets, and `Award Recommendations` until resolved.
- **Medal assignment & awards:** medals and award shortlists are
  strictly derived from `final_score`. If score discrepancies exist,
  that project is removed from award/medal consideration until manual
  resolution.
- **LoadedData sheet:** the workbook includes a `LoadedData` sheet that
  is either read from an external `Master.xlsx`/`JudgingResults.xlsx`
  (if present) or synthesized from the pipeline `ProcessedRecord`s. It
  includes `School`, `Quintile`, `GenderL1`, `RaceL1`, etc., and a
  `Final Score` column. The `Final Score` value is populated using the
  best (highest) `final_score` observed for that `project_number` from
  the available judge sheets; projects with score discrepancies are
  still present in `LoadedData` (so conveners can see the conflict).
- **Overall Rankings ordering:** rows are grouped and sorted by
  `Category` (A→Z) first, then by `final_score` (desc), interview,
  originality, and project number for stable ordering.
- **Top-10 quintile awards:** the awards engine includes a
  "Top 10 Best Performing Quintile 1-4" shortlist for Primary and
  High School bands. Quintile is read from `LoadedData` (parsed
  flexibly: `Q1`, `1`, `Quintile 1` etc.); projects lacking quintile
  are excluded from these lists.
- **OCR & retries:** extraction is retried once when confidence falls
  below the configured threshold (default `90%`). Low-confidence
  records may be marked `Manual Review Required` even if they pass
  other validations.

## Operational guidance

- Conveners should *not* edit `JudgingResults.xlsx` directly while the
  pipeline is running. The workbook is rebuilt each run and saved
  atomically (`.tmp.xlsx` → replace).
- When a `score_discrepancy_between_judges` appears in
  `processed_timestamp`/validation messages, inspect both judge sheets
  in the folder sheets, resolve the score with the conveners, then
  re-run the pipeline (or edit `LoadedData`/master source if you use an
  external Master workbook).
- To make the "Best Overall Female Learner" automated, add a gender
  column to your source `LoadedData`/Master and/or the OCR schema so
  the pipeline can read a reliable field (the current approach flags
  entries for manual designation).

## Extending the pipeline

- **New judging folder**: add it to `judging_folders` in `config.py` or
  update `DEFAULT_JUDGING_FOLDERS`.
- **New award**: add a function (filter → sort → `_rank_entries`) in
  `awards.py` and register it in `build_award_recommendations`.
- **Change score thresholds**: update `models.ProcessedRecord.assign_medal()`
  for medal bands.

## Testing

Run tests locally (no live OCR calls):

```bash
.venv\Scripts\activate
python -m pytest -q
```

The repository includes unit tests covering validation, duplicate
resolution, awards, workbook generation and reports. Current test
count: 45 (all passing in CI/workspace at time of edit).

## Project structure (short)

- `main.py` — orchestration.
- `ocr.py` — OCR client wrapper and retry logic.
- `validator.py` — validation rules, duplicate detection, and
  judge-score consistency checks.
- `excel_writer.py` — writes `JudgingResults.xlsx` including
  `LoadedData`, folder sheets, `Overall Rankings`, medals, and awards.
- `awards.py` — award shortlists and special recognition flags.
- `reports.py` — JSON backups and `processing_summary.txt`.
- `tests/` — pytest suite.

---

If you want I can also add a small "Discrepancies" sheet listing all
projects flagged with `score_discrepancy_between_judges` (convenient for
conveners). Would you like that added to `JudgingResults.xlsx`?

