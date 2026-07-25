"""
Merges sub-asset data from Sub_Asset_List.xlsx into data.json.

FORMAT (matches your working sheet exactly):
  Column A: Machine ID   (e.g. P2-CNC012)
  Column B: Sub Asset    (comma-separated names, e.g. "Bar Feeder, Transformer, Chiller Unit")

One row per machine. Leave column B blank for machines you haven't gotten to yet —
they're simply skipped and keep whatever sub-assets they already had.

WORKFLOW:
1. Keep filling in Sub_Asset_List.xlsx as you go (any machine, any order).
2. Save the file (keep the name Sub_Asset_List.xlsx, or update FILE_PATH below).
3. Put it in this project folder (or update FILE_PATH to point to it).
4. Run: python3 merge_subassets.py
5. This updates data.json AND website/data.json automatically.
6. Push to GitHub: git add . && git commit -m "Update sub-assets" && git push
"""
import openpyxl, json, shutil

FILE_PATH = "Sub_Asset_List.xlsx"
SHEET_NAME = "Sheet1"
DATA_FILE = "data.json"

with open(DATA_FILE) as f:
    data = json.load(f)

wb = openpyxl.load_workbook(FILE_PATH, data_only=True)
ws = wb[SHEET_NAME]

# Find the header row (looks for "Machine ID" in column A) so this keeps working
# even if extra blank rows get added above it later.
header_row = None
for i, row in enumerate(ws.iter_rows(min_row=1, max_row=10, values_only=True), start=1):
    if row[0] and str(row[0]).strip().lower() == "machine id":
        header_row = i
        break

if header_row is None:
    raise SystemExit('Could not find a "Machine ID" header row in the first 10 rows. Check the file.')

rows = list(ws.iter_rows(min_row=header_row + 1, values_only=True))

updated = 0
skipped_empty = 0
skipped_unknown = []

for row in rows:
    mid, sub_str = row[0], row[1]
    if not mid:
        continue
    mid = str(mid).strip()
    if not sub_str or not str(sub_str).strip():
        skipped_empty += 1
        continue
    names = [n.strip() for n in str(sub_str).split(",") if n.strip()]
    if mid not in data:
        skipped_unknown.append(mid)
        continue
    data[mid]["sub_assets"] = [{"name": n} for n in names]
    updated += 1

with open(DATA_FILE, "w") as f:
    json.dump(data, f, indent=2, default=str)
shutil.copy(DATA_FILE, "website/data.json")

print(f"Updated sub-assets for {updated} machines")
print(f"Still blank in your sheet (skipped): {skipped_empty}")
if skipped_unknown:
    print(f"WARNING: {len(skipped_unknown)} machine ID(s) not found in the database:")
    for m in skipped_unknown:
        print("  -", m)
