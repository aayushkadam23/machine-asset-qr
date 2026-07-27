"""
Builds a printable PDF: a grid of QR labels (QR + machine name + machine ID),
each in its own bordered box, sized to cut out and stick on each machine.
A4 page, 3 columns x 3 rows = 9 labels/page.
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
COLS, ROWS = 3, 3
CELL_W = (PAGE_W - 2 * MARGIN) / COLS
CELL_H = (PAGE_H - 2 * MARGIN) / ROWS

GAP = 4 * mm
LABEL_W = CELL_W - GAP
LABEL_H = CELL_H - GAP
QR_SIZE = 45 * mm

c = canvas.Canvas(OUT_PDF, pagesize=A4)

def draw_label(cell_x, cell_y, machine_id, rec):
    x = cell_x + GAP / 2
    y = cell_y + GAP / 2

    c.setLineWidth(1.3)
    c.setStrokeColorRGB(0, 0, 0)
    c.roundRect(x, y, LABEL_W, LABEL_H, 4 * mm, stroke=1, fill=0)

    qr_path = os.path.join(QR_DIR, f"{machine_id.replace('/', '-')}.png")
    qr_x = x + (LABEL_W - QR_SIZE) / 2
    qr_y = y + LABEL_H - QR_SIZE - 8 * mm
    c.drawImage(qr_path, qr_x, qr_y, width=QR_SIZE, height=QR_SIZE)

    c.setFont("Helvetica-Bold", 14)
    c.setFillColorRGB(0, 0, 0)
    c.drawCentredString(x + LABEL_W / 2, y + LABEL_H - QR_SIZE - 16 * mm, machine_id)

    name = rec.get("machine_name", "")
    if len(name) > 30:
        name = name[:28] + "…"
    c.setFont("Helvetica", 10)
    c.setFillColorRGB(0.2, 0.2, 0.2)
    c.drawCentredString(x + LABEL_W / 2, y + LABEL_H - QR_SIZE - 22 * mm, name)

    loc = str(rec.get("location", ""))
    if len(loc) > 32:
        loc = loc[:30] + "…"
    c.setFont("Helvetica", 8.5)
    c.setFillColorRGB(0.45, 0.45, 0.45)
    c.drawCentredString(x + LABEL_W / 2, y + LABEL_H - QR_SIZE - 27.5 * mm, loc)
    c.setFillColorRGB(0, 0, 0)

per_page = COLS * ROWS
for page_start in range(0, len(items), per_page):
    page_items = items[page_start:page_start + per_page]
    for idx, (machine_id, rec) in enumerate(page_items):
        col = idx % COLS
        row = idx // COLS
        cell_x = MARGIN + col * CELL_W
        cell_y = PAGE_H - MARGIN - (row + 1) * CELL_H
        draw_label(cell_x, cell_y, machine_id, rec)
    c.showPage()

c.save()
print(f"Saved {OUT_PDF} with {len(items)} labels across {(len(items)-1)//per_page + 1} pages")