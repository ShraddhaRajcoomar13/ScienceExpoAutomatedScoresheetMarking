import shutil
from pathlib import Path

GOOGLE_INPUT = Path(r"G:/My Drive/Expo/input")

#change this to your local input folder
LOCAL_INPUT = Path(
    r"C:/Users/Shraddha/Downloads/eskom_scoresheet_newpedits/eskom_scoresheet_new/input"
)

STATUS_FOLDERS = {"processed", "errors", "logs"}


def build_local_index():
    """
    Creates a set of files already accounted for locally.

    Example:
        B-ANI/image001.jpg
        B-CHB/image001.jpg

    processed/errors are treated as the same logical
    location as the parent B-ANI/B-CHB folder.
    """

    existing = set()

    for category_folder in LOCAL_INPUT.iterdir():

        if not category_folder.is_dir():
            continue

        category = category_folder.name

        # Files directly inside B-ANI
        for file in category_folder.iterdir():

            if file.is_file():
                existing.add(
                    (category, file.name)
                )

        # Files inside processed/errors
        for status in ["processed", "errors"]:

            status_folder = category_folder / status

            if not status_folder.exists():
                continue

            for file in status_folder.rglob("*"):

                if file.is_file():
                    existing.add(
                        (category, file.name)
                    )

    return existing


def copy_new_files():

    existing = build_local_index()

    copied = 0
    skipped = 0

    for google_file in GOOGLE_INPUT.rglob("*"):

        if not google_file.is_file():
            continue

        relative = google_file.relative_to(GOOGLE_INPUT)

        # Expected:
        # B-ANI/image001.jpg
        category = relative.parts[0]
        filename = relative.name

        file_key = (category, filename)

        if file_key in existing:

            print(
                f"SKIP: {relative} "
                f"(already exists locally)"
            )

            skipped += 1
            continue

        # Copy into the category's input folder
        destination = (
            LOCAL_INPUT
            / category
            / filename
        )

        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        shutil.copy2(
            google_file,
            destination
        )

        print(f"COPY: {relative}")

        existing.add(file_key)

        copied += 1

    print()
    print("========== SYNC COMPLETE ==========")
    print(f"Copied : {copied}")
    print(f"Skipped: {skipped}")


if __name__ == "__main__":
    copy_new_files()