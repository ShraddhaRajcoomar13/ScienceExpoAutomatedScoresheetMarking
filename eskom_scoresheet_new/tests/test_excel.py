from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from excel_writer import build_workbook
from main import resolve_target_sheet_folder
from models import ValidationStatus

from conftest import make_record


def test_build_workbook_creates_expected_sheets(tmp_path):
    records_by_folder = {
        "B1": [
            make_record(project_number="PLA002", final_score=95, image_filename="a.jpg"),
            make_record(project_number="PLA001", final_score=55, image_filename="b.jpg"),
        ],
        "B2": [
            make_record(project_number="PLA003", final_score=72, image_filename="c.jpg", source_folder="B2"),
        ],
    }
    out = tmp_path / "JudgingResults.xlsx"
    build_workbook(records_by_folder, out, batch_meta={"processed_count": 3})

    assert out.exists()
    wb = load_workbook(out)
    expected_sheets = {
        "B1", "B2", "Gold Medal Winners", "Silver Medal Winners",
        "Bronze Medal Winners", "Overall Rankings", "Award Recommendations", "Dashboard",
    }
    assert expected_sheets.issubset(set(wb.sheetnames))


def test_folder_sheet_sorted_by_project_number(tmp_path):
    records_by_folder = {
        "B1": [
            make_record(project_number="PLA002", image_filename="a.jpg"),
            make_record(project_number="PLA001", image_filename="b.jpg"),
        ],
    }
    out = tmp_path / "JudgingResults.xlsx"
    build_workbook(records_by_folder, out, batch_meta={})

    wb = load_workbook(out)
    ws = wb["B1"]
    project_numbers = [ws.cell(row=r, column=1).value for r in range(2, ws.max_row + 1)]
    assert project_numbers == sorted(project_numbers)


def test_invalid_records_excluded_from_workbook(tmp_path):
    valid = make_record(project_number="PLA001", image_filename="a.jpg")
    invalid = make_record(project_number="PLA002", image_filename="b.jpg")
    invalid.validation_status = ValidationStatus.INVALID

    records_by_folder = {"B1": [valid, invalid]}
    out = tmp_path / "JudgingResults.xlsx"
    build_workbook(records_by_folder, out, batch_meta={})

    wb = load_workbook(out)
    ws = wb["B1"]
    project_numbers = [ws.cell(row=r, column=1).value for r in range(2, ws.max_row + 1)]
    assert "PLA001" in project_numbers
    assert "PLA002" not in project_numbers


def test_gold_sheet_only_contains_gold_medalists(tmp_path):
    gold = make_record(project_number="PLA001", final_score=90, image_filename="a.jpg")
    silver = make_record(project_number="PLA002", final_score=72, image_filename="b.jpg")
    records_by_folder = {"B1": [gold, silver]}
    out = tmp_path / "JudgingResults.xlsx"
    build_workbook(records_by_folder, out, batch_meta={})

    wb = load_workbook(out)
    ws = wb["Gold Medal Winners"]
    project_numbers = [ws.cell(row=r, column=2).value for r in range(2, ws.max_row + 1)]
    assert project_numbers == ["PLA001"]


def test_rerun_appends_new_folder_rows_instead_of_replacing_previous_data(tmp_path):
    first_run = {"B1": [make_record(project_number="PLA001", final_score=70, image_filename="a.jpg")]}
    second_run = {"B1": [make_record(project_number="PLA002", final_score=80, image_filename="b.jpg")]}
    out = tmp_path / "JudgingResults.xlsx"

    build_workbook(first_run, out, batch_meta={})
    build_workbook(second_run, out, batch_meta={})

    wb = load_workbook(out)
    ws = wb["B1"]
    project_numbers = [ws.cell(row=r, column=1).value for r in range(2, ws.max_row + 1)]
    assert project_numbers == ["PLA001", "PLA002"]


def test_overall_rankings_includes_lookup_metadata(tmp_path):
    out = tmp_path / "JudgingResults.xlsx"
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(
        [
            {
                "Project Number": "PLA001",
                "School": "Test High",
                "Quintile": "Q1",
                "RaceL1": "Black",
                "RaceL2": "Indian",
                "GenderL1": "Female",
                "GenderL2": None,
            }
        ]
    ).to_excel(out.parent / "Master.xlsx", sheet_name="Loadeddata", index=False)

    build_workbook({"B1": [make_record(project_number="PLA001", final_score=90, image_filename="a.jpg")]}, out, batch_meta={})

    wb = load_workbook(out)
    ws = wb["Overall Rankings"]
    headers = [ws.cell(row=1, column=col_idx).value for col_idx in range(1, ws.max_column + 1)]
    assert "Quintile" in headers
    assert "RaceL1" in headers
    assert "GenderL1" in headers


def test_overall_rankings_rows_are_grouped_by_category(tmp_path):
    records = {
        "B1": [
            make_record(project_number="PLA001", category="ENG", final_score=90, image_filename="a.jpg"),
            make_record(project_number="PLA002", category="BIO", final_score=95, image_filename="b.jpg"),
            make_record(project_number="PLA003", category="COM", final_score=85, image_filename="c.jpg"),
        ]
    }
    out = tmp_path / "JudgingResults.xlsx"
    build_workbook(records, out, batch_meta={})

    wb = load_workbook(out)
    ws = wb["Overall Rankings"]
    categories = [ws.cell(row=row, column=7).value for row in range(2, ws.max_row + 1)]
    assert categories == sorted(categories)


def test_build_workbook_keeps_two_judge_sheets_for_same_project(tmp_path):
    records = {
        "B1": [
            make_record(project_number="PLA001", judge_name="Judge A", final_score=90, image_filename="a.jpg"),
            make_record(project_number="PLA001", judge_name="Judge B", final_score=90, image_filename="b.jpg"),
        ]
    }
    out = tmp_path / "JudgingResults.xlsx"
    build_workbook(records, out, batch_meta={})

    wb = load_workbook(out)
    ws = wb["Overall Rankings"]
    project_numbers = [ws.cell(row=row, column=2).value for row in range(2, ws.max_row + 1)]
    judge_names = [ws.cell(row=row, column=11).value for row in range(2, ws.max_row + 1)]
    assert project_numbers.count("PLA001") == 2
    assert "Judge A" in judge_names
    assert "Judge B" in judge_names


def test_resolve_target_sheet_folder_uses_project_category_prefix():
    record = make_record(project_number="COM001", category="COM", source_folder="B-ENG")
    assert resolve_target_sheet_folder(record, "B-ENG") == "B-COM"
