from pathlib import Path

from utils import discover_judging_folders, list_images


def test_list_images_includes_heic_files(tmp_path: Path):
    (tmp_path / "sample.jpg").write_bytes(b"fake jpg")
    (tmp_path / "sample.heic").write_bytes(b"fake heic")
    (tmp_path / "ignored.txt").write_text("ignore me")

    images = list_images(tmp_path)

    assert [path.name for path in images] == ["sample.heic", "sample.jpg"]


def test_discover_judging_folders_creates_missing_dirs(tmp_path: Path):
    folders = discover_judging_folders(tmp_path, ["B-ENG", "B-PLA"])

    assert [folder.name for folder in folders] == ["B-ENG", "B-PLA"]
    assert (tmp_path / "B-ENG").is_dir()
    assert (tmp_path / "B-PLA").is_dir()
