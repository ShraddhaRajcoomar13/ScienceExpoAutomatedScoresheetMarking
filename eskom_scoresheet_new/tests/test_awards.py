import pandas as pd

from awards import build_award_recommendations, detect_special_recognition_flags

from conftest import make_record


def test_best_overall_high_school_orders_by_score():
    records = [
        make_record(project_number="PLA001", grade=10, final_score=70, image_filename="a.jpg"),
        make_record(project_number="PLA002", grade=11, final_score=95, image_filename="b.jpg"),
        make_record(project_number="PLA003", grade=6, final_score=99, image_filename="c.jpg"),  # primary, excluded
    ]
    recs = build_award_recommendations(records)
    high_school = recs["Best Overall High School Learner"]
    assert high_school[0]["project_number"] == "PLA002"
    assert all(e["project_number"] != "PLA003" for e in high_school)


def test_best_overall_primary_only_includes_primary_grades():
    records = [
        make_record(project_number="PLA001", grade=5, final_score=90, image_filename="a.jpg"),
        make_record(project_number="PLA002", grade=11, final_score=99, image_filename="b.jpg"),
    ]
    recs = build_award_recommendations(records)
    primary = recs["Best Overall Primary School Learner"]
    assert len(primary) == 1
    assert primary[0]["project_number"] == "PLA001"


def test_female_learner_award_uses_loaded_data_gender(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    pd.DataFrame(
        [
            {
                "Project Number": "PLA001",
                "Category": "ENG",
                "Title": "A",
                "School": "Test High",
                "NameL1": "Jane",
                "SurnameL1": "Doe",
                "GradeL1": 10,
                "GenderL1": "Female",
                "RaceL1": "Black",
                "NameL2": None,
                "SurnameL2": None,
                "GradeL2": None,
                "GenderL2": None,
                "RaceL2": None,
                "Final Score": 80,
            },
            {
                "Project Number": "PLA002",
                "Category": "ENG",
                "Title": "B",
                "School": "Test High",
                "NameL1": "John",
                "SurnameL1": "Smith",
                "GradeL1": 10,
                "GenderL1": "Male",
                "RaceL1": "Black",
                "NameL2": None,
                "SurnameL2": None,
                "GradeL2": None,
                "GenderL2": None,
                "RaceL2": None,
                "Final Score": 90,
            },
        ]
    ).to_excel(output_dir / "JudgingResults.xlsx", sheet_name="LoadedData", index=False)

    records = [
        make_record(project_number="PLA001", final_score=70, learner_names="Jane Doe", grade=10),
        make_record(project_number="PLA002", final_score=90, learner_names="John Smith", grade=10),
    ]

    recs = build_award_recommendations(records)
    entry = recs["Best Overall Female Learner"][0]
    assert entry["project_number"] == "PLA001"
    assert entry["final_score"] == 70
    assert "female" in entry["reasoning"].lower()


def test_female_learner_award_only_uses_solo_female_projects(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    pd.DataFrame(
        [
            {
                "Project Number": "PLA001",
                "Category": "ENG",
                "Title": "Solo female",
                "School": "Test High",
                "NameL1": "Jane",
                "SurnameL1": "Doe",
                "GradeL1": 10,
                "GenderL1": "Female",
                "RaceL1": "Black",
                "NameL2": None,
                "SurnameL2": None,
                "GradeL2": None,
                "GenderL2": None,
                "RaceL2": None,
                "Final Score": 80,
            },
            {
                "Project Number": "PLA002",
                "Category": "ENG",
                "Title": "Team female",
                "School": "Test High",
                "NameL1": "Alice",
                "SurnameL1": "Smith",
                "GradeL1": 10,
                "GenderL1": "Female",
                "RaceL1": "Black",
                "NameL2": "Bob",
                "SurnameL2": "Jones",
                "GradeL2": 10,
                "GenderL2": "Male",
                "RaceL2": "Black",
                "Final Score": 90,
            },
        ]
    ).to_excel(output_dir / "JudgingResults.xlsx", sheet_name="LoadedData", index=False)

    records = [
        make_record(project_number="PLA001", final_score=95, learner_names="Jane Doe", grade=10),
        make_record(project_number="PLA002", final_score=90, learner_names="Alice Smith; Bob Jones", grade=10),
    ]

    recs = build_award_recommendations(records)
    entry = recs["Best Overall Female Learner"][0]
    assert entry["project_number"] == "PLA001"
    assert "solo female" in entry["reasoning"].lower()


def test_female_learner_award_uses_master_workbook_lookup(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    pd.DataFrame(
        [
            {
                "Project Number": "PLA001",
                "School": "Test High",
                "Quintile": "Q1",
                "RaceL1": "Black",
                "RaceL2": None,
                "GenderL1": "Female",
                "GenderL2": None,
                "NameL1": "Jane",
                "NameL2": None,
            }
        ]
    ).to_excel(output_dir / "Master.xlsx", sheet_name="Loadeddata", index=False)

    records = [make_record(project_number="PLA001", final_score=70, learner_names="Jane Doe", grade=10)]

    recs = build_award_recommendations(records)
    entry = recs["Best Overall Female Learner"][0]
    assert entry["project_number"] == "PLA001"
    assert "female" in entry["reasoning"].lower()


def test_female_learner_award_flags_manual_designation_when_gender_missing(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    records = [make_record()]
    recs = build_award_recommendations(records)
    entry = recs["Best Overall Female Learner"][0]
    assert entry["project_number"] is None
    assert "solo" in entry["reasoning"].lower() or "gender" in entry["reasoning"].lower()


def test_most_innovative_ranks_by_originality_score():
    records = [
        make_record(project_number="PLA001", originality_creativity_value_score=5, image_filename="a.jpg"),
        make_record(project_number="PLA002", originality_creativity_value_score=15, image_filename="b.jpg"),
    ]
    recs = build_award_recommendations(records)
    assert recs["Most Innovative Project"][0]["project_number"] == "PLA002"


def test_top_5_limit_enforced():
    records = [
        make_record(project_number=f"PLA{i:03d}", final_score=50 + i, image_filename=f"{i}.jpg")
        for i in range(10)
    ]
    recs = build_award_recommendations(records)
    assert len(recs["Best Overall High School Learner"]) == 5


def test_top_quintile_award_includes_quintile_1_to_4(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    pd.DataFrame(
        [
            {
                "Project Number": "PLA001",
                "School": "Primary Q1",
                "Quintile": "Q1",
                "RaceL1": "Black",
                "RaceL2": None,
                "GenderL1": "Female",
                "GenderL2": None,
            },
            {
                "Project Number": "PLA002",
                "School": "Primary Q2",
                "Quintile": "Q2",
                "RaceL1": "Black",
                "RaceL2": None,
                "GenderL1": "Male",
                "GenderL2": None,
            },
            {
                "Project Number": "PLA003",
                "School": "Primary Q5",
                "Quintile": "Q5",
                "RaceL1": "Black",
                "RaceL2": None,
                "GenderL1": "Female",
                "GenderL2": None,
            },
        ]
    ).to_excel(output_dir / "Master.xlsx", sheet_name="Loadeddata", index=False)

    records = [
        make_record(project_number="PLA001", final_score=80, grade=5),
        make_record(project_number="PLA002", final_score=90, grade=5),
        make_record(project_number="PLA003", final_score=95, grade=5),
    ]

    recs = build_award_recommendations(records)
    award_entries = recs["Top 10 Best Performing Quintile 1-4 Primary School Learners"]
    assert award_entries[0]["project_number"] == "PLA002"
    assert all(entry["project_number"] != "PLA003" for entry in award_entries)


def test_special_recognition_flags_strong_interview_weak_writing():
    record = make_record(interview_score=14, written_presentation_score=2)
    flags = detect_special_recognition_flags(record)
    assert "Excellent interview but weak written work" in flags


def test_special_recognition_flags_missing_signatures():
    record = make_record(judge_name=None, convener_name=None)
    flags = detect_special_recognition_flags(record)
    assert "Missing judge signature" in flags
    assert "Missing convener name" in flags
