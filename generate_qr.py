"""
Generates one QR code PNG per machine.
Each QR encodes: <BASE_URL>/asset.html?id=<machine_id>

IMPORTANT: Set BASE_URL below to your actual GitHub Pages link
(you'll get this after Step 4 in the README) before the final run.
"""
import json, os, qrcode
from qrcode.constants import ERROR_CORRECT_M

# ---- EDIT THIS after you create your GitHub Pages site ----
BASE_URL = "https://aayushkadam23.github.io/machine-asset-qr/"
# -------------------------------------------------------------

OUT_DIR = "qr_codes"
os.makedirs(OUT_DIR, exist_ok=True)

with open("data.json") as f:
    data = json.load(f)

for machine_id, rec in data.items():
    url = f"{BASE_URL}/asset.html?id={machine_id}"
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_M,
        box_size=10,
        border=3,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    safe_name = machine_id.replace("/", "-")
    img.save(os.path.join(OUT_DIR, f"{safe_name}.png"))

print(f"Generated {len(data)} QR codes in '{OUT_DIR}/'")
print(f"Each QR points to: {BASE_URL}/asset.html?id=<MACHINE_ID>")
