"""
Merges sub-asset data from sub_assets_template.csv into data.json.

FORMAT: two columns.
  machine_ids     -> one or more machine IDs, comma-separated, that share the SAME sub-assets
  sub_asset_names -> the shared sub-asset names, comma-separated

Example row:
  machine_ids: "P2-CNC012, P2-CNC013, P2-CNC070"
  sub_asset_names: "Chuck, Coolant Pump, Control Panel"
-> all three machines get the same 3 sub-assets.

A machine with its own unique sub-assets just gets its own row with one ID.

WORKFLOW:
1. Open sub_assets_template.csv in Excel (delete the 2 example rows first).
2. One row per group of machines that share the same sub-assets.
3. Save as .csv.
4. Run: python3 merge_subassets.py
5. This updates data.json AND website/data.json automatically.
"""
import json, csv, shutil

CSV_FILE = "sub_assets_template.csv"
DATA_FILE = "data.json"

with open(DATA_FILE) as f:
    data = json.load(f)

# Reset all sub_assets, then rebuild from CSV (so removed/edited rows are respected)
for rec in data.values():
    rec["sub_assets"] = []

updated_machines = 0
skipped_unknown = []

with open(CSV_FILE, newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        raw_ids = (row.get("machine_ids") or "").strip()
        raw_names = (row.get("sub_asset_names") or "").strip()

        if not raw_ids or not raw_names:
            continue  # skip blank rows

        machine_ids = [m.strip() for m in raw_ids.split(",") if m.strip()]
        sub_asset_names = [n.strip() for n in raw_names.split(",") if n.strip()]

        for mid in machine_ids:
            if mid not in data:
                skipped_unknown.append(mid)
                continue
            data[mid]["sub_assets"] = [{"name": n} for n in sub_asset_names]
            updated_machines += 1

with open(DATA_FILE, "w") as f:
    json.dump(data, f, indent=2, default=str)

shutil.copy(DATA_FILE, "website/data.json")

print(f"Updated sub-assets for {updated_machines} machines")
if skipped_unknown:
    print(f"WARNING: {len(skipped_unknown)} machine ID(s) not found in data.json and were skipped:")
    for mid in set(skipped_unknown):
        print("  -", mid)
