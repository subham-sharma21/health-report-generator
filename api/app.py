import uuid
import os
from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from api.parse_docx import parse_docx_bytes
from api.scoring import score_responses
from api.pdf_report import generate_pdf_report, REPORTS_DIR

import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

app = FastAPI(title="Health Report Generator - Free Starter")

PREDICTIONS = Counter("predictions_total", "Total prediction requests")
PRED_LATENCY = Histogram("prediction_latency_seconds", "Prediction latency in seconds")

_model_loaded = True

@app.get("/live")
async def live():
    return {"status": "alive"}

@app.get("/ready")
async def ready():
    if _model_loaded:
        return {"status": "ready"}
    raise HTTPException(status_code=503, detail="not ready")

@app.get("/metrics")
async def metrics():
    return HTMLResponse(content=generate_latest().decode("utf-8"), status_code=200, media_type=CONTENT_TYPE_LATEST)

@app.post("/predict")
async def predict(request: Request, file: UploadFile = File(None)):
    PREDICTIONS.inc()
    import time
    start = time.time()
    try:
        if file:
            contents = await file.read()
            parsed = parse_docx_bytes(contents)
        else:
            body = await request.json()
            if not isinstance(body, dict):
                raise HTTPException(status_code=400, detail="JSON body must be an object")
            parsed = body
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse input: {str(e)}")
    results = score_responses(parsed)
    submission_id = str(uuid.uuid4())
    try:
        pdf_path = generate_pdf_report(submission_id, parsed, results)
        pdf_url = f"/reports/{os.path.basename(pdf_path)}"
    except Exception as e:
        pdf_url = None
    latency = time.time() - start
    PRED_LATENCY.observe(latency)
    out = {"submission_id": submission_id, "results": results, "pdf": pdf_url}
    return JSONResponse(content=out)

@app.get("/reports/{filename}")
async def get_report(filename: str):
    full = os.path.join(REPORTS_DIR, filename)
    if not os.path.exists(full):
        raise HTTPException(status_code=404, detail="Report not found")
    return FileResponse(full, media_type="application/pdf", filename=filename)

@app.get("/static/index.html")
async def upload_form():
    html = """
    <!doctype html>
    <html>
      <head><title>Upload Health DOCX</title></head>
      <body>
        <h3>Upload filled questionnaire (DOCX)</h3>
        <form action="/predict" enctype="multipart/form-data" method="post">
          <input name="file" type="file" accept=".docx"/><br/><br/>
          <input type="submit" value="Upload and Analyze"/>
        </form>
        <p>Or POST JSON to /predict</p>
      </body>
    </html>
    """
    return HTMLResponse(content=html)
