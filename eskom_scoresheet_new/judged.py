import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from collections import Counter

# =====================================================
# CONFIGURATION
# =====================================================

SOURCE_EXCEL = r"C:/Users/Shraddha/Downloads/eskom_scoresheet_newpedits/eskom_scoresheet_new/output/JudgingResults.xlsx"

SERVICE_ACCOUNT_FILE = r"C:/Users/Shraddha/Downloads/eskom_scoresheet_newpedits/eskom_scoresheet_new/gen-lang-client-0936238328-2373be8965e2.json"

# Google Sheet ID
SPREADSHEET_ID = "1jDMjJVvgD9DP9a3sOeTOyeClqzashfO9NvpJLG-Uyic"

WORKSHEET_NAME = "Sheet1"

CATEGORY_SHEETS = [
    "B-AGR",
    "B-ANI",
    "B-BIO",
    "B-COM",
    "B-CHB",
    "B-EAR",
    "B-EVS",
    "B-ENP",
    "B-ENG",
    "B-PLA",
    "B-SOC",
    "B-MAT",
    "B-PHY"
]

PROJECT_COLUMN = "Project Number"

# =====================================================
# GOOGLE AUTH
# =====================================================

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets"
]

credentials = Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE,
    scopes=SCOPES
)

client = gspread.authorize(credentials)

spreadsheet = client.open_by_key(SPREADSHEET_ID)

worksheet = spreadsheet.worksheet(WORKSHEET_NAME)

# =====================================================
# READ PROJECT NUMBERS
# =====================================================

print("Reading project numbers...")

project_numbers = []

for sheet in CATEGORY_SHEETS:

    print(f"Reading {sheet}")

    df = pd.read_excel(
        SOURCE_EXCEL,
        sheet_name=sheet,
        engine="openpyxl"
    )

    if PROJECT_COLUMN not in df.columns:
        print(f"Skipping {sheet} - Project Number column missing.")
        continue

    values = (
        df[PROJECT_COLUMN]
        .dropna()
        .astype(str)
        .str.strip()
        .tolist()
    )

    # KEEP DUPLICATES
    project_numbers.extend(values)

print(f"\nTotal Project Numbers read: {len(project_numbers)}")

# =====================================================
# READ EXISTING GOOGLE SHEET
# =====================================================

existing = worksheet.col_values(1)[1:]  # Skip header

existing = [
    x.strip()
    for x in existing
    if x.strip()
]

# =====================================================
# COMPARE
# =====================================================

excel_counter = Counter(project_numbers)
google_counter = Counter(existing)

if excel_counter == google_counter:

    print("\nGoogle Sheet already matches Excel.")

else:

    print("\nDifferences detected.")

    missing = excel_counter - google_counter
    extra = google_counter - excel_counter

    if missing:
        print("\nMissing from Google Sheet:")
        for k, v in sorted(missing.items()):
            print(f"{k}: {v}")

    if extra:
        print("\nExtra in Google Sheet:")
        for k, v in sorted(extra.items()):
            print(f"{k}: {v}")

# =====================================================
# CLEAR COLUMN A (KEEP HEADER)
# =====================================================

print("\nUpdating Google Sheet...")

worksheet.batch_clear(["A2:A"])

# =====================================================
# WRITE VALUES
# =====================================================

rows = [[p] for p in project_numbers]

worksheet.update(
    values=rows,
    range_name=f"A2:A{len(rows)+1}"
)

# =====================================================
# VERIFY
# =====================================================

verify = worksheet.col_values(1)[1:]

verify = [
    x.strip()
    for x in verify
    if x.strip()
]

verify_counter = Counter(verify)

print("\nVerification")

if verify_counter == excel_counter:

    print("SUCCESS")
    print("Google Sheet matches Excel exactly.")
    print(f"Rows written: {len(project_numbers)}")

else:

    print("FAILED")

    missing = excel_counter - verify_counter
    extra = verify_counter - excel_counter

    if missing:
        print("\nStill Missing:")
        for k, v in sorted(missing.items()):
            print(f"{k}: {v}")

    if extra:
        print("\nUnexpected Extra:")
        for k, v in sorted(extra.items()):
            print(f"{k}: {v}")