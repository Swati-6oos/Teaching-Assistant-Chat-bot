import pandas as pd
import numpy as np
import re

# Load the CSV
input_file = "vtu_all_branches_syllabus.csv"
df = pd.read_csv(input_file)

# Remove duplicates
initial_len = len(df)
df.drop_duplicates(inplace=True)
print(f"Removed {initial_len - len(df)} duplicate rows.")

# Remove incomplete entries: keep rows with non-null branch (i.e., any valid data row)
df_clean = df[df['branch'].notna() & (df['branch'] != '')].copy()
initial_clean_len = len(df_clean)
if initial_clean_len == 0:
    print(f"Warning: No rows with valid branch found. Keeping all {len(df)} rows for inspection.")
    df_clean = df.copy()
print(f"Removed {len(df) - len(df_clean)} rows without branch.")

# Standardize columns
for col in ["branch", "course_code", "unit_number"]:
    if col in df_clean.columns:
        df_clean[col] = df_clean[col].astype(str).str.strip().str.upper()

# Optionally split long unit_content
MAX_UNIT_LENGTH = 512  # adjust as needed

def split_unit_content(content_str):
    if pd.isna(content_str):
        return ['']
    content = str(content_str)
    if len(content) > MAX_UNIT_LENGTH:
        # Split into chunks
        return [content[i:i+MAX_UNIT_LENGTH] for i in range(0, len(content), MAX_UNIT_LENGTH)]
    return [content]

# Expand rows by splitting unit_content
expanded_rows = []
for _, row in df_clean.iterrows():
    chunks = split_unit_content(row['unit_content'])
    for chunk_idx, chunk in enumerate(chunks):
        row_dict = row.to_dict()
        row_dict['unit_content'] = chunk
        row_dict['unit_chunk'] = chunk_idx + 1
        expanded_rows.append(row_dict)

final_df = pd.DataFrame(expanded_rows)

# Save cleaned CSV
final_df.to_csv("vtu_all_branches_syllabus_cleaned.csv", index=False)
print(f"Cleaned CSV saved as vtu_all_branches_syllabus_cleaned.csv ({len(final_df)} rows)")
