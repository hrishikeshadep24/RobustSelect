import sys
from pathlib import Path
import openpyxl

excel_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("reports/presentation/SDG_CO_PO_PSO_Mapping_RobustSelect.xlsx")
wb = openpyxl.load_workbook(excel_path, data_only=True)
sheet = wb.active
rows = list(sheet.iter_rows(values_only=True))
print(f"Total rows in Excel sheet: {len(rows)-1}")
for r in rows[1:]:
    if any(r):
        print(f"Row {r[0]}: '{r[1]}' ({r[2]}) by {r[3]}")
        print(f"   Venue: {r[4]}")
        print(f"   Problem: {str(r[5])[:120]}...")
        print(f"   Methodology: {str(r[6])[:120]}...")
        print(f"   Dataset: {str(r[7])[:120]}...")
        print()
