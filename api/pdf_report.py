import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime
from typing import Dict, Any

REPORTS_DIR = os.environ.get("REPORTS_DIR", "/tmp/reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

def generate_pdf_report(submission_id: str, responses: Dict[str, Any], results: Dict[str, Any]) -> str:
    filename = os.path.join(REPORTS_DIR, f"{submission_id}.pdf")
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    margin = 50
    y = height - margin
    c.setFont("Helvetica-Bold", 16)
    c.drawString(margin, y, "Personal Health Report")
    y -= 24
    c.setFont("Helvetica", 10)
    c.drawString(margin, y, f"Generated: {datetime.utcnow().isoformat()} UTC")
    y -= 24
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin, y, f"Overall Score: {results['overall_score']}/100")
    y -= 18
    c.setFont("Helvetica", 11)
    for k, v in results["domains"].items():
        c.drawString(margin, y, f"{k.title()}: {v}/100")
        y -= 14
    y -= 8
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin, y, "Recommendations")
    y -= 16
    c.setFont("Helvetica", 10)
    for rec in results["recommendations"]:
        if y < 80:
            c.showPage()
            y = height - margin
        c.drawString(margin, y, f"• {rec}")
        y -= 14
    y -= 10
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin, y, "Responses (selected fields)")
    y -= 14
    c.setFont("Helvetica", 9)
    for key in ["age", "sex", "location", "height_cm", "weight_kg"]:
        if key in responses:
            if y < 80:
                c.showPage()
                y = height - margin
            c.drawString(margin, y, f"{key}: {responses.get(key)}")
            y -= 12
    c.save()
    return filename
