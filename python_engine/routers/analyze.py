import uuid
import json
import threading
from fastapi import APIRouter, HTTPException
from database import get_connection
from models.schemas import AnalyzeRequest
from job_registry import update_job
from services.anomaly_detector import detect_anomalies
from services.ai_client import generate_report_narrative

router = APIRouter()

def run_analysis_job(job_id: str, payload: AnalyzeRequest):
    try:
        update_job(job_id, 10, "Fetching dataset record")
        conn = get_connection()
        upload = conn.execute("SELECT * FROM uploads WHERE id = ?", (payload.upload_id,)).fetchone()
        
        if not upload:
            update_job(job_id, 0, "Upload record not found", status="failed", error="Upload record not found")
            conn.close()
            return

        file_path = upload["file_path"]
        col_meta = json.loads(upload["col_meta"]) if upload["col_meta"] else []

        update_job(job_id, 30, "Detecting statistical anomalies")
        anomalies = detect_anomalies(file_path, col_meta)

        update_job(job_id, 60, "Generating AI narrative summary")
        profile = {
            "row_count": upload["row_count"],
            "col_count": upload["col_count"],
            "columns": col_meta,
            "anomalies": anomalies,
            "sample_rows": []
        }
        
        narrative = generate_report_narrative(
            profile, payload.report_type, payload.user_prompt, payload.language
        )

        update_job(job_id, 85, "Building chart data & saving report")
        
        # Build basic Chart.js dataset structure for visualization
        chart_data = {
            "labels": [c["name"] for c in col_meta[:8]],
            "datasets": [{
                "label": "Missing Data %",
                "data": [c["null_pct"] for c in col_meta[:8]],
                "backgroundColor": "rgba(0, 201, 167, 0.6)"
            }]
        }

        report_id = str(uuid.uuid4())
        conn.execute(
            """
            INSERT INTO reports (id, upload_id, report_type, status, job_id, ai_narrative, ai_language, statistics, anomalies, chart_data)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                report_id,
                payload.upload_id,
                payload.report_type,
                "done",
                job_id,
                narrative,
                payload.language,
                json.dumps(col_meta),
                json.dumps(anomalies),
                json.dumps(chart_data)
            )
        )
        conn.commit()
        conn.close()

        update_job(job_id, 100, "Complete", status="done", report_id=report_id)

    except Exception as e:
        print(f"[Analysis Error]: {e}")
        update_job(job_id, 0, "Failed", status="failed", error=str(e))

@router.post("/api/analyze", status_code=202)
def trigger_analyze(payload: AnalyzeRequest):
    job_id = str(uuid.uuid4())
    update_job(job_id, 0, "Queued", status="pending")
    
    thread = threading.Thread(
        target=run_analysis_job,
        args=(job_id, payload),
        daemon=True
    )
    thread.start()
    
    return {"job_id": job_id, "status": "accepted"}

@router.get("/api/reports/{report_id}")
def get_report(report_id: str):
    conn = get_connection()
    row = conn.execute(
        """
        SELECT r.*, u.filename, u.row_count, u.col_count 
        FROM reports r 
        JOIN uploads u ON r.upload_id = u.id 
        WHERE r.id = ?
        """, 
        (report_id,)
    ).fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Report not found")

    item = dict(row)
    item["statistics"] = json.loads(item["statistics"]) if item.get("statistics") else []
    item["anomalies"] = json.loads(item["anomalies"]) if item.get("anomalies") else []
    item["chart_data"] = json.loads(item["chart_data"]) if item.get("chart_data") else {}
    return item
