# Health Report Generator — Free Starter (Validated Scales)

This repository is a free, open-source starter for a cloud-hosted Health Report Generator.
The project accepts a filled questionnaire (DOCX or JSON), parses validated scales (PHQ-9, GAD-7, IPAQ-short), computes deterministic domain scores, and generates a downloadable PDF report.

Highlights
- DOCX generator for a structured questionnaire including:
  - PHQ-9 (full 9 items)
  - GAD-7 (7 items)
  - IPAQ short form (physical activity)
- FastAPI backend with endpoints:
  - GET /live (liveness)
  - GET /ready (readiness)
  - GET /metrics (Prometheus metrics)
  - POST /predict (multipart DOCX upload or JSON body)
  - GET /reports/{filename} (download generated PDF)
- Rule-based, explainable scoring engine (ready for future ML model swap)
- Containerized (Dockerfile) + docker-compose with Prometheus for local dev
- MIT license (free to reuse)

Repository structure
- generate_template.py        — Generates the DOCX template (validated scales included)
- api/
  - app.py                   — FastAPI app and endpoints
  - parse_docx.py            — DOCX -> key:value parser
  - scoring.py               — Deterministic scoring engine (domains, overall, recommendations)
  - pdf_report.py            — PDF summary generator (reportlab)
  - requirements.txt
  - Dockerfile
- frontend/
  - index.html               — Minimal upload UI (static)
- prometheus/
  - prometheus.yml           — Local Prometheus scrape config
- docker-compose.yml
- README.md

Quick start (local)
1. Build & run:
   docker-compose up --build

2. Generate the DOCX template (optional):
   python generate_template.py --out template_validated.docx

3. Fill the template, then open:
   http://localhost:8000/static/index.html
   Upload the DOCX and receive analysis + PDF link.

4. Metrics:
   - Prometheus: http://localhost:9090
   - App metrics: http://localhost:8000/metrics

Notes & disclaimers
- This is an MVP and not clinical-grade. Display clear disclaimers: "Not medical advice. Consult a healthcare professional for clinical decisions."
- If you collect real PII or health data, implement proper encryption, consent workflows, data deletion, and legal compliance (GDPR/HIPAA).
- The scoring engine is deterministic and auditable. Replace with validated ML models after proper data collection and clinical validation.

Next steps after repo creation
- Add LICENSE (MIT) and .gitignore (I will include by default).
- Add GitHub Actions for CI (optional).
- Optionally add a small SQLite/Postgres persistence for submission history.
- Add user consent workflow and privacy page.
