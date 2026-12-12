"""
Sabrina Mickley
CSE163 TOTK Project
Final Project: clean_botw_data.py
This file imports the BOTW recipe list from an Excel file and, using the openpyxl
library, expands the merged cells so that ingredients spanning multiple rows are
repeated in each row. The expanded data is then saved as a CSV file.
"""
import openpyxl
import pandas as pd

file_path = "BOTW Recipe List.xlsx"

wb = openpyxl.load_workbook(file_path)
ws = wb[wb.sheetnames[0]]

merged_ranges = list(ws.merged_cells.ranges)

for merged_range in merged_ranges:

    if merged_range.max_row > merged_range.min_row \
       and merged_range.max_col == merged_range.min_col:

        value = ws.cell(
            row=merged_range.min_row,
            column=merged_range.min_col
        ).value

        ws.unmerge_cells(str(merged_range))

        for row in range(merged_range.min_row,
                         merged_range.max_row + 1):

            ws.cell(
                row=row,
                column=merged_range.min_col
            ).value = value


wb.save("BOTW Recipe List Expanded.xlsx")

df = pd.read_excel("BOTW Recipe List Expanded.xlsx", header=None)

df.to_csv("BOTW Recipes Expanded.csv", index=False, header=False)
