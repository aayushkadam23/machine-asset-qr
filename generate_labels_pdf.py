"""
Builds a printable PDF: a grid of QR labels (QR + machine name + machine ID),
sized to cut out and stick on each machine. A4 page, 3 columns x 5 rows = 15 labels/page.
"""
import json, os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

OUT_PDF = "machine_qr_labels.pdf"
QR_DIR = "qr_codes"

with open("data.json") as f:
    data = json.load(f)

items = list(data.items())  # (machine_id, record)

PAGE_W, PAGE_H = A4
MARGIN = 10 * mm
COLS, ROWS = 3, 5
LABEL_W = (PAGE_W - 2 * MARGIN) / COLS
LABEL_H = (PAGE_H - 2 * MARGIN) / ROWS
QR_SIZE = 30 * mm

c = canvas.Canvas(OUT_PDF, pagesize=A4)

def draw_label(x, y, machine_id, rec):
    # border
    c.setStrokeColorRGB(0.85, 0.85, 0.85)
    c.rect(x, y, LABEL_W, LABEL_H)

    # QR image, centered horizontally near top
    qr_path = os.path.join(QR_DIR, f"{machine_id.replace('/', '-')}.png")
    qr_x = x + (LABEL_W - QR_SIZE) / 2
    qr_y = y + LABEL_H - QR_SIZE - 6 * mm
    c.drawImage(qr_path, qr_x, qr_y, width=QR_SIZE, height=QR_SIZE)

    # machine name (bold, truncate if long)
    name = rec.get("machine_name", "")
    if len(name) > 26:
        name = name[:24] + "…"
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(x + LABEL_W / 2, y + LABEL_H - QR_SIZE - 11 * mm, name)

    # machine ID
    c.setFont("Helvetica", 8)
    c.drawCentredString(x + LABEL_W / 2, y + LABEL_H - QR_SIZE - 15.5 * mm, machine_id)

    # location
    loc = str(rec.get("location", ""))
    if len(loc) > 28:
        loc = loc[:26] + "…"
    c.setFont("Helvetica", 6.5)
    c.setFillColorRGB(0.4, 0.4, 0.4)
    c.drawCentredString(x + LABEL_W / 2, y + LABEL_H - QR_SIZE - 19.5 * mm, loc)
    c.setFillColorRGB(0, 0, 0)

per_page = COLS * ROWS
for page_start in range(0, len(items), per_page):
    page_items = items[page_start:page_start + per_page]
    for idx, (machine_id, rec) in enumerate(page_items):
        col = idx % COLS
        row = idx // COLS
        x = MARGIN + col * LABEL_W
        y = PAGE_H - MARGIN - (row + 1) * LABEL_H
        draw_label(x, y, machine_id, rec)
    c.showPage()

c.save()
print(f"Saved {OUT_PDF} with {len(items)} labels across {(len(items)-1)//per_page + 1} pages")
