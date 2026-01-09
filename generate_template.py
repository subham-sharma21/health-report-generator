#!/usr/bin/env python3
"""
Generate a DOCX questionnaire template with validated scales (PHQ-9 full, GAD-7, IPAQ short).
Usage:
    python generate_template.py --out template_validated.docx
"""
from docx import Document
import argparse

QUESTIONS = [
    ("age", "Age (years)"),
    ("sex", "Sex assigned at birth (Male/Female/Other)"),
    ("location", "Country / City"),
    ("height_cm", "Height (cm)"),
    ("weight_kg", "Weight (kg)"),
    ("chronic_conditions", "Known chronic conditions (comma separated)"),
    ("medications", "Medications (comma separated)"),
    ("smoke", "Do you smoke? (yes/no). If yes, how many per day?"),
    ("alcohol_weekly", "How many alcoholic drinks per week? (approximate number)"),
    ("diet_quality", "Rate your diet quality (1=poor .. 5=excellent)"),
    ("fruits_veg_servings", "Average fruit/vegetable servings per day"),
    ("screen_time_hours", "Average screen time per day (hours)"),
    ("work_activity", "Work activity level (sedentary/light/moderate/active)"),
    ("social_support", "Do you feel you have good social support? (yes/no)"),
    ("sleep_hours", "Average sleep per night (hours)"),
    ("phq9_q1", "PHQ-9 Q1: Little interest or pleasure in doing things (0-3)"),
    ("phq9_q2", "PHQ-9 Q2: Feeling down, depressed, or hopeless (0-3)"),
    ("phq9_q3", "PHQ-9 Q3: Trouble falling/staying asleep, or sleeping too much (0-3)"),
    ("phq9_q4", "PHQ-9 Q4: Feeling tired or having little energy (0-3)"),
    ("phq9_q5", "PHQ-9 Q5: Poor appetite or overeating (0-3)"),
    ("phq9_q6", "PHQ-9 Q6: Feeling bad about yourself — or that you are a failure (0-3)"),
    ("phq9_q7", "PHQ-9 Q7: Trouble concentrating on things (0-3)"),
    ("phq9_q8", "PHQ-9 Q8: Moving or speaking so slowly ... or being fidgety/restless (0-3)"),
    ("phq9_q9", "PHQ-9 Q9: Thoughts that you would be better off dead, or of hurting yourself (0-3)"),
    ("gad7_q1", "GAD-7 Q1: Feeling nervous, anxious or on edge (0-3)"),
    ("gad7_q2", "GAD-7 Q2: Not being able to stop or control worrying (0-3)"),
    ("gad7_q3", "GAD-7 Q3: Worrying too much about different things (0-3)"),
    ("gad7_q4", "GAD-7 Q4: Trouble relaxing (0-3)"),
    ("gad7_q5", "GAD-7 Q5: Being so restless it's hard to sit still (0-3)"),
    ("gad7_q6", "GAD-7 Q6: Becoming easily annoyed or irritable (0-3)"),
    ("gad7_q7", "GAD-7 Q7: Feeling afraid as if something awful might happen (0-3)"),
    ("ipaq_vig_days", "IPAQ: In the last 7 days, how many days did you do vigorous physical activities (0-7)"),
    ("ipaq_vig_mins", "IPAQ: On those days, how many minutes did you usually do vigorous activity per day?"),
    ("ipaq_mod_days", "IPAQ: In the last 7 days, how many days did you do moderate physical activities (0-7)"),
    ("ipaq_mod_mins", "IPAQ: On those days, how many minutes did you usually do moderate activity per day?"),
    ("ipaq_walk_days", "IPAQ: In the last 7 days, how many days did you walk for at least 10 minutes? (0-7)"),
    ("ipaq_walk_mins", "IPAQ: On those days, how many minutes did you usually walk per day?"),
    ("ipaq_sit_hours", "IPAQ: During the last 7 days, how many hours did you usually spend sitting on a weekday? (hours)"),
    ("diet_special_notes", "Any dietary restrictions or special notes"),
    ("other_notes", "Any other notes you'd like to share")
]

def generate_docx(path: str):
    doc = Document()
    doc.add_heading('Health Assessment — Questionnaire (Validated Scales)', level=1)
    doc.add_paragraph('Instructions: For scale items (PHQ-9, GAD-7) enter numbers 0-3 as indicated. For other fields, provide short answers. Keep entries concise.')
    doc.add_paragraph('PHQ-9 and GAD-7 are validated brief scales for depressive and anxiety symptoms respectively. IPAQ short form captures last 7 days physical activity.')

    for i, (key, question) in enumerate(QUESTIONS, start=1):
        p = doc.add_paragraph()
        p.add_run(f"{i}. {question}").bold = True
        doc.add_paragraph(f"{key}: ")
        doc.add_paragraph("")

    doc.add_page_break()
    doc.add_paragraph('Thank you for completing the questionnaire. By submitting this information you agree to the terms and disclaimers in our privacy policy.')
    doc.save(path)
    print(f"Template saved to {path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="template_validated.docx", help="Output DOCX file path")
    args = parser.parse_args()
    generate_docx(args.out)
