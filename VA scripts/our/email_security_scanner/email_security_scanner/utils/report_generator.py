import json
import os
import csv
import logging
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

# Ensure reports directory exists
REPORTS_DIR = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

# Register Unicode font
FONT_PATH = "fonts/DejaVuSans.ttf"
if os.path.exists(FONT_PATH):
    pdfmetrics.registerFont(TTFont("DejaVuSans", FONT_PATH))
    FONT_NAME = "DejaVuSans"
else:
    logging.warning("Unicode font not found! Using default font.")
    FONT_NAME = "Helvetica"

# Generate a timestamped filename
def get_filename(extension):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(REPORTS_DIR, f"scan_results_{timestamp}.{extension}")

# Save report as JSON
def save_to_json(data):
    filename = get_filename("json")
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    logging.info(f"JSON report saved: {filename}")

# Save report as CSV (FIXED ISSUE)
def save_to_csv(data):
    filename = get_filename("csv")
    
    # Flatten nested dictionaries (e.g., SPF Record → SPF Result, SPF Status)
    flat_data = {}
    for key, value in data.items():
        if isinstance(value, dict):  # Handle nested dictionaries
            for sub_key, sub_value in value.items():
                flat_data[f"{key} - {sub_key}"] = sub_value
        else:
            flat_data[key] = value

    keys = flat_data.keys()
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerow(flat_data)
    
    logging.info(f"CSV report saved: {filename}")

# Save report as PDF
def save_to_pdf(data):
    filename = get_filename("pdf")
    c = canvas.Canvas(filename, pagesize=letter)
    c.setFont(FONT_NAME, 12)
    y = 750
    for key, value in data.items():
        if isinstance(value, dict):
            text = f"{key}: {value['Result']} (Status: {value['Status']})"
        else:
            text = f"{key}: {value}"
        c.drawString(50, y, text)
        y -= 20
    c.save()
    logging.info(f"PDF report saved: {filename}")
