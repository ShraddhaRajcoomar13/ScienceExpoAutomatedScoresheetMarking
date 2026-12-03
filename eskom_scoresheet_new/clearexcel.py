import openpyxl

# Path to your Excel file
file_path = r"C:\Users\Shraddha\Downloads\eskom_scoresheet_newpedits\eskom_scoresheet_new\output\JudgingResults.xlsx"

# Load the workbook
wb = openpyxl.load_workbook(file_path)

for sheet_name in wb.sheetnames:
    sheet = wb[sheet_name]
    print(f"Processing sheet: {sheet_name}")

    if sheet_name == 'Award Recommendations':
        # Award Recommendations has multiple sections. Each section has a title row, 
        # a header row ('Rank', 'Project Number', 'Learner', etc.), followed by data rows.
        # Instead of deleting rows blindly, we clear the value cells (columns 1 to max_column) 
        # for any row that contains data (i.e., where Rank/Number is present), 
        # leaving titles and table header rows completely intact.
        for row in range(1, sheet.max_row + 1):
            val = sheet.cell(row=row, column=1).value
            # If column 1 is an integer (Rank number like 1, 2, 3...) or a project number, it's a data row
            if isinstance(val, int) or (isinstance(val, str) and val.isdigit()):
                for col in range(1, sheet.max_column + 1):
                    sheet.cell(row=row, column=c).value = None if 'c' in locals() else sheet.cell(row=row, column=col).value
                    # Fix variable scope in inner loop:
                for col in range(1, sheet.max_column + 1):
                    sheet.cell(row=row, column=col).value = None

    elif sheet_name == 'Dashboard':
        # Dashboard contains KPI summary cards and key-value tables.
        # - KPI cards (Rows 3 to 17): Column 2 holds the counts/values. We clear column 2 (set to 0 or None).
        # - Summary tables (Row 19 onwards): Have headers like ['Key', 'Value']. We clear all rows below their header row.
        
        # 1. Clear KPI card values (Column 2 for rows 3 to 17)
        for row in range(3, 18):
            sheet.cell(row=row, column=2).value = None

        # 2. Clear breakdown tables below row 18 (keep headers like ['Key', 'Value'])
        for row in range(19, sheet.max_row + 1):
            val_col1 = sheet.cell(row=row, column=1).value
            val_col2 = sheet.cell(row=row, column=2).value
            
            # If the row is a table header row (e.g., contains 'Key' or section title), keep it.
            # Otherwise, if it's a data row (like 'Gold', 17 or 'K2NC', 7), clear column 2.
            if val_col1 and val_col2 is not None and val_col1 not in ['Key', 'Medal Distribution', 'Score Distribution', 'Projects per Region', 'Projects per Grade', 'Projects per Category', 'Projects per School', 'Projects per Judge', 'Average Score per Judge', 'Average Score per Category', 'Average Score per Grade']:
                sheet.cell(row=row, column=2).value = None

    else:
        # Standard sheets (Category sheets, Medal lists, Overall Rankings):
        # Row 1 contains the headers, so we delete all rows from row 2 downwards.
        if sheet.max_row >= 2:
            sheet.delete_rows(2, sheet.max_row - 1)

# Save the updated workbook
wb.save(file_path)
print("Successfully cleared values across all formats without breaking layouts!")