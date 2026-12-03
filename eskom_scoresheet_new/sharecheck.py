import pandas as pd
import os

# File paths
source_excel = r"C:/Users/Shraddha/Downloads/eskom_scoresheet_newpedits/eskom_scoresheet_new/output/JudgingResults.xlsx"
target_excel = r"G:/My Drive/Expo/ResMasterDraft.xlsx"

# 1. Ensure the target directory exists (Google Drive local folder)
target_dir = os.path.dirname(target_excel)
os.makedirs(target_dir, exist_ok=True)

# 2. Read the 'Overall Rankings' sheet from the source workbook
print("Reading 'Overall Rankings' from source...")
df_rankings = pd.read_excel(source_excel, sheet_name="Overall Rankings")

# 3. Write/Update the dataframe to the target Excel file
# Using openpyxl mode if updating an existing workbook, or simple to_excel if creating fresh.
# Here we write it to a sheet named 'Overall Rankings' in the destination file.
with pd.ExcelWriter(target_excel, engine='openpyxl', mode='w') as writer:
    df_rankings.to_excel(writer, sheet_name='Overall Rankings', index=False)

print(f"Successfully updated '{target_excel}' with the 'Overall Rankings' sheet.")