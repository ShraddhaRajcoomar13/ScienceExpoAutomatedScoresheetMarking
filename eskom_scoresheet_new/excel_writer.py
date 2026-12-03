"""
Builds JudgingResults.xlsx from a list of ProcessedRecord.

One sheet per judging folder (sorted by project number), medal-winner
sheets, Overall Rankings, Award Recommendations, and a Dashboard sheet
with summary stats + charts. The workbook is rebuilt from a fresh
in-memory workbook while preserving existing sheets such as LoadedData,
so reruns do not corrupt any externally connected sheets.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from analytics import build_dashboard_stats
from awards import build_award_recommendations
from logger import get_logger
from models import Medal, ProcessedRecord

logger = get_logger(__name__)

HEADER_FILL = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)

SHEET_COLUMNS = [
    ("project_number", "Project Number"),
    ("learner_names", "Learner Name"),
    ("grade", "Grade"),
    ("school", "School"),
    ("region", "Region"),
    ("category", "Category"),
    ("project_title", "Project Title"),
    ("introduction_score", "Introduction Score"),
    ("method_score", "Method Score"),
    ("results_discussion_conclusion_score", "Results Discussion Conclusion Score"),
    ("originality_creativity_value_score", "Originality Creativity Value Score"),
    ("written_presentation_score", "Written Presentation Score"),
    ("interview_score", "Interview Score"),
    ("initial_mark", "Initial Mark"),
    ("final_score", "Final Score"),
    ("judge_name", "Judge"),
    ("convener_name", "Convener"),
    ("medal", "Medal"),
    ("ocr_confidence", "OCR Confidence"),
    ("validation_status", "Validation Status"),
    ("validation_message", "Validation Message"),
    ("processed_timestamp", "Processed Timestamp"),
    ("image_filename", "Image Filename"),
]

MEDAL_WINNER_COLUMNS = [
    ("rank", "Rank"),
    ("project_number", "Project Number"),
    ("learner_names", "Learner Name"),
    ("grade", "Grade"),
    ("school", "School"),
    ("region", "Region"),
    ("category", "Category"),
    ("project_title", "Project Title"),
    ("final_score", "Final Score"),
    ("judge_name", "Judge"),
    ("medal", "Medal"),
]

OVERALL_RANKING_COLUMNS = [
    ("overall_rank", "Overall Rank"),
    ("project_number", "Project Number"),
    ("learner_names", "Learner Name"),
    ("school", "School"),
    ("grade", "Grade"),
    ("region", "Region"),
    ("category", "Category"),
    ("project_title", "Project Title"),
    ("final_score", "Final Score"),
    ("medal", "Medal"),
    ("judge_name", "Judge"),
    ("quintile", "Quintile"),
    ("race_l1", "RaceL1"),
    ("race_l2", "RaceL2"),
    ("gender_l1", "GenderL1"),
    ("gender_l2", "GenderL2"),
]

AWARD_COLUMNS = [
    ("rank", "Rank"),
    ("project_number", "Project Number"),
    ("learner_names", "Learner"),
    ("school", "School"),
    ("grade", "Grade"),
    ("category", "Category"),
    ("final_score", "Final Score"),
    ("medal", "Medal"),
    ("reasoning", "Reasoning"),
]


def _write_header(ws: Worksheet, columns: list[tuple[str, str]]) -> None:
    for col_idx, (_, label) in enumerate(columns, start=1):
        cell = ws.cell(row=1, column=col_idx, value=label)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"


def _autosize(ws: Worksheet, columns: list[tuple[str, str]]) -> None:
    for col_idx, (_, label) in enumerate(columns, start=1):
        letter = get_column_letter(col_idx)
        max_len = len(label)
        for cell in ws[letter][1:]:
            if cell.value is not None:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[letter].width = min(max(max_len + 2, 10), 45)


def _write_rows(ws: Worksheet, rows: list[dict], columns: list[tuple[str, str]]) -> None:
    _write_rows_to_sheet(ws, rows, columns, start_row=2)


def _clear_sheet(ws: Worksheet) -> None:
    if ws.max_row > 0:
        ws.delete_rows(1, ws.max_row)


def _write_rows_to_sheet(
    ws: Worksheet,
    rows: list[dict],
    columns: list[tuple[str, str]],
    *,
    start_row: int,
    existing_project_numbers: set[str] | None = None,
) -> None:
    row_idx = start_row
    for row in rows:
        project_number = row.get("project_number")
        if existing_project_numbers is not None and project_number is not None:
            normalized_project_number = str(project_number).strip().upper()
            if normalized_project_number in existing_project_numbers:
                continue
            existing_project_numbers.add(normalized_project_number)
        for col_idx, (key, _) in enumerate(columns, start=1):
            value = row.get(key)
            if hasattr(value, "value"):  # Enum (e.g. Medal, ValidationStatus)
                value = value.value
            ws.cell(row=row_idx, column=col_idx, value=value)
        row_idx += 1


def _project_sort_key(record: ProcessedRecord):
    pn = record.project_number or ""
    return (pn == "", pn)


def _ensure_sheet(wb: Workbook, title: str) -> Worksheet:
    if title in wb.sheetnames:
        return wb[title]
    return wb.create_sheet(title=title[:31])


def _write_folder_sheet(wb: Workbook, folder_name: str, records: list[ProcessedRecord]) -> None:
    ws = _ensure_sheet(wb, folder_name)
    if ws.max_row == 1 and ws.cell(row=1, column=1).value is None:
        _write_header(ws, SHEET_COLUMNS)
        start_row = 2
    else:
        start_row = ws.max_row + 1
        if ws.max_row == 1:
            _write_header(ws, SHEET_COLUMNS)
            start_row = 2
    existing_project_numbers = {
        str(ws.cell(row=row_idx, column=1).value).strip().upper()
        for row_idx in range(2, ws.max_row + 1)
        if ws.cell(row=row_idx, column=1).value is not None
    }
    sorted_records = sorted(records, key=_project_sort_key)
    rows = [r.model_dump() for r in sorted_records]
    _write_rows_to_sheet(
        ws,
        rows,
        SHEET_COLUMNS,
        start_row=start_row,
        existing_project_numbers=existing_project_numbers,
    )
    _autosize(ws, SHEET_COLUMNS)


def _write_medal_sheet(wb: Workbook, title: str, medal: Medal, records: list[ProcessedRecord]) -> None:
    ws = _ensure_sheet(wb, title)
    _clear_sheet(ws)
    _write_header(ws, MEDAL_WINNER_COLUMNS)
    winners = [r for r in records if r.medal == medal and r.final_score is not None]
    winners.sort(key=lambda r: (-r.final_score, r.project_number or ""))
    rows = []
    for rank, r in enumerate(winners, start=1):
        d = r.model_dump()
        d["rank"] = rank
        rows.append(d)
    _write_rows_to_sheet(ws, rows, MEDAL_WINNER_COLUMNS, start_row=2)
    _autosize(ws, MEDAL_WINNER_COLUMNS)


def _write_overall_rankings(wb: Workbook, records: list[ProcessedRecord]) -> None:
    ws = _ensure_sheet(wb, "Overall Rankings")
    _clear_sheet(ws)
    _write_header(ws, OVERALL_RANKING_COLUMNS)
    ranked = [r for r in records if r.final_score is not None]
    ranked.sort(
        key=lambda r: (
            (r.category or "").strip().upper() or "ZZZ",
            -r.final_score,
            -(r.interview_score or 0),
            -(r.originality_creativity_value_score or 0),
            r.project_number or "",
        )
    )

    lookup = {}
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
            }
        break

    rows = []
    for rank, r in enumerate(ranked, start=1):
        d = r.model_dump()
        d["overall_rank"] = rank
        project_lookup = lookup.get(str(r.project_number or "").strip().upper(), {})
        if project_lookup.get("school") is not None:
            d["school"] = project_lookup.get("school")
        else:
            d["school"] = d.get("school")
        d["quintile"] = project_lookup.get("quintile")
        d["race_l1"] = project_lookup.get("race_l1")
        d["race_l2"] = project_lookup.get("race_l2")
        d["gender_l1"] = project_lookup.get("gender_l1")
        d["gender_l2"] = project_lookup.get("gender_l2")
        rows.append(d)
    _write_rows_to_sheet(ws, rows, OVERALL_RANKING_COLUMNS, start_row=2)
    _autosize(ws, OVERALL_RANKING_COLUMNS)


def _write_award_recommendations(wb: Workbook, records: list[ProcessedRecord]) -> None:
    ws = _ensure_sheet(wb, "Award Recommendations")
    _clear_sheet(ws)
    recommendations = build_award_recommendations(records)
    header_row = 1
    for award_name, entries in recommendations.items():
        cell = ws.cell(row=header_row, column=1, value=award_name)
        cell.font = Font(bold=True, size=13, color="1F4E78")
        header_row += 1
        col_row = header_row
        for col_idx, (_, label) in enumerate(AWARD_COLUMNS, start=1):
            c = ws.cell(row=col_row, column=col_idx, value=label)
            c.fill = HEADER_FILL
            c.font = HEADER_FONT
        header_row += 1
        for entry in entries:
            for col_idx, (key, _) in enumerate(AWARD_COLUMNS, start=1):
                value = entry.get(key)
                if hasattr(value, "value"):
                    value = value.value
                ws.cell(row=header_row, column=col_idx, value=value)
            header_row += 1
        header_row += 1  # blank row between award blocks
    for col_idx in range(1, len(AWARD_COLUMNS) + 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = 22
    ws.column_dimensions["I"].width = 60


def _write_dashboard(wb: Workbook, records: list[ProcessedRecord], batch_meta: dict) -> None:
    ws = _ensure_sheet(wb, "Dashboard")
    _clear_sheet(ws)
    stats = build_dashboard_stats(records, batch_meta)

    row = 1
    ws.cell(row=row, column=1, value="Eskom Expo — Judging Dashboard").font = Font(bold=True, size=14)
    row += 2

    scalar_start = row
    for label, value in stats["scalars"].items():
        ws.cell(row=row, column=1, value=label).font = Font(bold=True)
        ws.cell(row=row, column=2, value=value)
        row += 1
    row += 1

    chart_data_anchor: dict[str, tuple[int, int]] = {}
    for section_title, breakdown in stats["breakdowns"].items():
        ws.cell(row=row, column=1, value=section_title).font = Font(bold=True, size=12, color="1F4E78")
        row += 1
        start_row = row
        ws.cell(row=row, column=1, value="Key").font = Font(bold=True)
        ws.cell(row=row, column=2, value="Value").font = Font(bold=True)
        row += 1
        for key, value in breakdown.items():
            ws.cell(row=row, column=1, value=str(key))
            ws.cell(row=row, column=2, value=value)
            row += 1
        chart_data_anchor[section_title] = (start_row, row - 1)
        row += 1

    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 20

    _add_charts(ws, chart_data_anchor)


def _add_charts(ws: Worksheet, anchors: dict[str, tuple[int, int]]) -> None:
    """Attach a bar/pie chart per breakdown section, placed to the right
    of the data table so nothing overlaps."""
    chart_col = 4
    row_cursor = 2
    for title, (start_row, end_row) in anchors.items():
        if end_row < start_row:
            continue
        n_categories = end_row - start_row + 1
        cats = Reference(ws, min_col=1, min_row=start_row, max_row=end_row)
        data = Reference(ws, min_col=2, min_row=start_row - 1, max_row=end_row)

        if "Medal" in title or "Score Distribution" in title:
            chart = PieChart()
        else:
            chart = BarChart()
            chart.type = "col"
        chart.title = title
        chart.height = 7
        chart.width = 12
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        anchor_cell = f"{get_column_letter(chart_col)}{row_cursor}"
        ws.add_chart(chart, anchor_cell)
        row_cursor += 16


def _write_loadeddata_sheet(wb: Workbook, records: list[ProcessedRecord], output_path: Path) -> None:
    """Ensure a `LoadedData` sheet exists in the workbook.

    Priority: if an external Master/LoadedData sheet exists on disk use that
    as the source. Otherwise build a minimal LoadedData from available
    `records`. In both cases, attach a `Final Score` column populated
    from the computed Overall Rankings (pick the highest final_score per
    project if multiple judge sheets exist).
    """
    # Build a mapping project_number -> best final score from records
    score_map: dict[str, float] = {}
    for r in records:
        if r.project_number is None or r.final_score is None:
            continue
        key = str(r.project_number).strip().upper()
        score_map[key] = max(score_map.get(key, -1.0), r.final_score)

    # Try to read an existing LoadedData source workbook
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

    df = None
    for workbook_path in workbook_candidates:
        if not workbook_path.exists():
            continue
        try:
            df = pd.read_excel(workbook_path, sheet_name="Loadeddata")
        except Exception:
            try:
                df = pd.read_excel(workbook_path, sheet_name="LoadedData")
            except Exception:
                continue
        if df is not None:
            break

    if df is None:
        # Build from records
        rows = []
        for r in records:
            if r.project_number is None:
                continue
            rows.append(
                {
                    "Project Number": r.project_number,
                    "School": r.school,
                    "Quintile": None,
                    "RaceL1": None,
                    "RaceL2": None,
                    "GenderL1": None,
                    "GenderL2": None,
                }
            )
        if not rows:
            df = pd.DataFrame(columns=["Project Number", "School", "Quintile", "RaceL1", "RaceL2", "GenderL1", "GenderL2"])
        else:
            df = pd.DataFrame(rows)

    # Ensure there is a Final Score column and populate from score_map
    if "Final Score" not in df.columns:
        df["Final Score"] = None
    for idx, row in df.iterrows():
        pn = row.get("Project Number")
        if pn is None:
            continue
        key = str(pn).strip().upper()
        if key in score_map:
            df.at[idx, "Final Score"] = score_map[key]

    # Write df into the workbook as LoadedData (replace any existing sheet)
    title = "LoadedData"
    if title in wb.sheetnames:
        ws = wb[title]
        _clear_sheet(ws)
    else:
        ws = wb.create_sheet(title=title[:31])

    # Write header
    for col_idx, col in enumerate(df.columns.tolist(), start=1):
        ws.cell(row=1, column=col_idx, value=col)
    # Write rows
    for r_idx, row in enumerate(df.itertuples(index=False, name=None), start=2):
        for c_idx, value in enumerate(row, start=1):
            ws.cell(row=r_idx, column=c_idx, value=value)
    # Auto-size simple columns
    try:
        for i, col in enumerate(df.columns.tolist(), start=1):
            letter = get_column_letter(i)
            max_len = max([len(str(col))] + [len(str(x)) for x in df[col].dropna().astype(str).tolist()])
            ws.column_dimensions[letter].width = min(max(max_len + 2, 10), 45)
    except Exception:
        pass


def build_workbook(
    records_by_folder: dict[str, list[ProcessedRecord]],
    output_path: Path,
    batch_meta: dict,
) -> None:
    """Build a fresh workbook while preserving the externally connected LoadedData sheet."""
    all_records: list[ProcessedRecord] = [r for recs in records_by_folder.values() for r in recs]
    usable_records = [r for r in all_records if r.validation_status.value != "Invalid"]

    output_path.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    wb.remove(wb.active)

    if output_path.exists():
        try:
            existing_wb = load_workbook(output_path, read_only=True, data_only=True)
            generated_titles = {
                "LoadedData",
                "Award Recommendations",
                "Dashboard",
                "Gold Medal Winners",
                "Silver Medal Winners",
                "Bronze Medal Winners",
                "Overall Rankings",
            }
            for existing_ws in existing_wb.worksheets:
                title = existing_ws.title
                if title in generated_titles:
                    continue
                if title.lower() == "loadeddata":
                    continue
                new_ws = wb.create_sheet(title=title[:31])
                for row in existing_ws.iter_rows(values_only=True):
                    new_ws.append(row)
            existing_wb.close()
        except Exception as exc:
            logger.warning("Could not preserve existing workbook sheets for %s: %s", output_path, exc)

    for folder_name, records in records_by_folder.items():
        _write_folder_sheet(wb, folder_name, [r for r in records if r.validation_status.value != "Invalid"])

    # Exclude records that were flagged due to score discrepancies between judges
    def _has_score_discrepancy(r: ProcessedRecord) -> bool:
        return bool(r.validation_message and "score_discrepancy_between_judges" in r.validation_message)

    award_eligible_records = [r for r in usable_records if not _has_score_discrepancy(r)]

    _write_medal_sheet(wb, "Gold Medal Winners", Medal.GOLD, award_eligible_records)
    _write_medal_sheet(wb, "Silver Medal Winners", Medal.SILVER, award_eligible_records)
    _write_medal_sheet(wb, "Bronze Medal Winners", Medal.BRONZE, award_eligible_records)
    _write_overall_rankings(wb, award_eligible_records)
    # Ensure a LoadedData sheet exists/updated so award logic and external
    # consumers have access to School/Quintile/Gender/Race + Final Score.
    _write_loadeddata_sheet(wb, usable_records, output_path)
    _write_award_recommendations(wb, award_eligible_records)
    _write_dashboard(wb, all_records, batch_meta)

    tmp_path = output_path.with_suffix(".tmp.xlsx")
    try:
        wb.save(tmp_path)
    except PermissionError as exc:
        logger.error("Workbook %s is locked/open elsewhere: %s", output_path, exc)
        raise
    tmp_path.replace(output_path)
    logger.info("Workbook written to %s", output_path)
