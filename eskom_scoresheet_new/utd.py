import pandas as pd

file_path = "output/JudgingResults.xlsx"
file_path2= "output/Master.xlsx"

overall = pd.read_excel(file_path, sheet_name="Overall Rankings")
loaded = pd.read_excel(file_path2, sheet_name="LoadedData")

# Create lookup dictionary
score_lookup = {}
for _, row in overall.iterrows():
    score_lookup[row["Project Number"]] = row["Final Score"]

# Add new column by looping
final_scores = []
for _, row in loaded.iterrows():
    final_scores.append(score_lookup.get(row["Project Number"]))

loaded["Final Score"] = final_scores

with pd.ExcelWriter(
    file_path,
    engine="openpyxl",
    mode="a",
    if_sheet_exists="replace"
) as writer:
    loaded.to_excel(writer, sheet_name="LoadedData", index=False)

print("Done.")