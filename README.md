# Machine Asset QR System — Step-by-Step Guide

**Goal:** Anyone scans a QR code stuck on a machine → their phone opens a page showing
that machine's info, pulled live from your asset database.

**Machines covered:** 246 total
- 214 from `MACHINE_SHOP-2.xlsx`, sheet **"29.03.2026 final"** — this is the complete, authoritative machine list. Keyed by Machine ID (e.g. `P2-CNC012`), tagged `plant: "Machine Shop (P2)"`.
  - **Asset Code, Cost Centre, and Running Shift** for these 214 are merged in from sheet **"NEW SHEET"** by matching Machine ID (that sheet only lists 208 machines total, but has these extra fields the "final" sheet doesn't). 200 of the 214 matched and got this data; the remaining 14 (mostly newer machines like `P2-CNC130`–`P2-CNC136`, `P2-ASM01`–`05`) aren't in "NEW SHEET" yet, so they show "Not Assigned" for Asset No. until that sheet is updated.
- 32 from the Heat Treatment plant list you shared as images — kept completely separate, keyed `HT-01` to `HT-32` (original Machine IDs there weren't unique — e.g. "BOP 1" was reused for two different machines), tagged `plant: "Heat Treatment Plant"`.

---

## What's in this package

| File / folder | What it is |
|---|---|
| `data.json` | Your asset database — all 214 machines, one JSON record each |
| `website/asset.html` | The single page every QR links to; reads the machine ID from the URL and displays its info |
| `website/data.json` | Copy of the database that lives alongside the page (this is what the page reads) |
| `generate_qr.py` | Script that generates all 214 QR PNGs |
| `qr_codes/` | 214 generated QR PNGs (one per machine), named by Machine ID |
| `generate_labels_pdf.py` | Script that builds a printable label sheet |
| `machine_qr_labels.pdf` | Printable sheet: QR + name + ID + location, 15 labels/page, ready to print & cut |
| `sub_assets_template.csv` | Fill in grouped machine IDs + shared sub-asset names |
| `merge_subassets.py` | Merges the filled-in CSV into `data.json` |

---

## Step 1 — Create a free GitHub account (skip if you have one)
Go to github.com → Sign up. Free tier is all you need.

## Step 2 — Create a new repository
1. Click **New repository**.
2. Name it something like `machine-shop-assets`.
3. Set it to **Public** (GitHub Pages free tier requires this).
4. Click **Create repository**.

## Step 3 — Upload the website files
1. Open the new repo → **Add file → Upload files**.
2. Drag in the two files from the `website/` folder: `asset.html` and `data.json`.
3. Commit the changes.

## Step 4 — Turn on GitHub Pages
1. In the repo, go to **Settings → Pages**.
2. Under "Build and deployment", set **Source: Deploy from a branch**.
3. Branch: `main`, folder: `/ (root)`. Save.
4. Wait ~1 minute. GitHub will show you a live link like:
   `https://YOUR_USERNAME.github.io/machine-shop-assets/`

Test it: open `https://YOUR_USERNAME.github.io/machine-shop-assets/asset.html?id=P2-CNC012`
in your phone browser. You should see the MAZAK QT-6T record.

## Step 5 — Point the QR generator at your real link
1. Open `generate_qr.py`.
2. Change this line to your actual link from Step 4:
   ```python
   BASE_URL = "https://YOUR_USERNAME.github.io/machine-shop-assets"
   ```
3. Run it:
   ```bash
   pip install qrcode[pil]
   python3 generate_qr.py
   ```
   This regenerates all 214 QR codes in `qr_codes/`, now pointing at your live site.

## Step 6 — Rebuild the printable label sheet
```bash
pip install reportlab
python3 generate_labels_pdf.py
```
This produces `machine_qr_labels.pdf` — print it, cut along the label borders,
and stick one on each machine (laminating them is worth it on a shop floor).

## Step 7 — Test on the floor
Scan 2–3 labels with different phones (mixed Android/iOS) before doing a full rollout,
just to confirm camera apps open the link properly.

## Step 8 — Roll out
Stick the labels on all 214 machines. Anyone scanning gets the live record instantly —
no app needed, just the phone's default camera.

---

## Keeping it updated (the whole point of this design)

Because QR codes only encode a **machine ID**, not the data itself, you never
have to reprint a label unless a machine's ID changes. To update info:

1. Edit `data.json` (fix a location, update a remark, etc.)
2. Re-upload just that one file to GitHub (**Add file → Upload files**, overwrite).
3. Done — every already-printed QR code now shows the new info within seconds.

## Adding a new machine later
1. Add a new entry to `data.json` with a unique `machine_id` key.
2. Upload the updated `data.json` to GitHub.
3. Run `generate_qr.py` again (or just generate one QR manually for that ID) and print its label.

## Adding sub-assets (new)

Every machine now has a `sub_assets` field, shown as its own section on the asset page whenever it's non-empty. This matches how you've already been noting things down: **machine IDs grouped together, with one shared list of sub-asset names in front of them.**

`sub_assets_template.csv` has two columns:
- `machine_ids` — one or more machine IDs, comma-separated, that share the same sub-assets
- `sub_asset_names` — the shared sub-asset names, comma-separated

**Example:**
| machine_ids | sub_asset_names |
|---|---|
| P2-CNC012, P2-CNC013, P2-CNC070 | Chuck, Coolant Pump, Control Panel |
| HT-01 | Digital Controller Panel, Heating Coil |

The first row means all three machines get the same three sub-assets. A machine with sub-assets nobody else shares just gets its own row with a single ID.

**Steps:**
1. Delete the two example rows in `sub_assets_template.csv`.
2. Open it in Excel, paste in your grouped notes — one row per group.
3. Save as `.csv`.
4. Run:
   ```bash
   python3 merge_subassets.py
   ```
   This rebuilds `sub_assets` in `data.json`, syncs `website/data.json`, and prints a warning if any machine ID in your CSV doesn't match one in the database (typo-check).
5. Push to GitHub as usual:
   ```bash
   git add .
   git commit -m "Add sub-asset data"
   git push
   ```
6. No new QR codes or reprinted labels needed — same machine ID, same QR, the page just shows more now.

Re-running `merge_subassets.py` always rebuilds `sub_assets` from scratch off the current CSV, so it's safe to run repeatedly as you add more groups over time.

- **Edit history / audit log**: track who changed what, when.
- **QR scan analytics**: use a URL shortener (e.g. Bitly) in front of each link to see scan counts.
- **Maintenance logging**: add a "Report an issue" button on `asset.html` that opens a form.
- **Access control**: if some data is sensitive, this simple setup is fully public — for an internal-only version, host on the company's own server/intranet instead of GitHub Pages.
