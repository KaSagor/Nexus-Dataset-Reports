import os
import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database import get_connection
from services.pdf_exporter import generate_pdf_report
from services.excel_exporter import generate_excel_report

router = APIRouter()

class ExportRequest(BaseModel):
    report_id: str
    format: str = "pdf"  # "pdf" | "excel"
    export_path: str | None = None

def get_exports_dir() -> str:
    app_data = os.getenv("APPDATA")
    if not app_data:
        app_data = os.path.expanduser("~")
    export_dir = os.path.join(app_data, "NexusDatasetReports", "exports")
    os.makedirs(export_dir, exist_ok=True)
    return export_dir

@router.post("/api/export")
def export_report_file(payload: ExportRequest):
    """
    Sync def CPU route running in thread pool. Generates branded PDF or Excel workbook.
    """
    conn = get_connection()
    row = conn.execute(
        """
        SELECT r.*, u.filename, u.row_count, u.col_count 
        FROM reports r 
        JOIN uploads u ON r.upload_id = u.id 
        WHERE r.id = ?
        """,
        (payload.report_id,)
    ).fetchone()

    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Report not found")

    report_data = dict(row)
    report_data["statistics"] = json.loads(report_data["statistics"]) if report_data.get("statistics") else []
    report_data["anomalies"] = json.loads(report_data["anomalies"]) if report_data.get("anomalies") else []

    clean_name = os.path.splitext(report_data.get("filename", "report"))[0]
    ext = ".xlsx" if payload.format.lower() == "excel" else ".pdf"
    
    if payload.export_path:
        full_path = payload.export_path
        file_name = os.path.basename(full_path)
    else:
        file_name = f"NexusReports_{clean_name}_{payload.report_id[:6]}{ext}"
        full_path = os.path.join(get_exports_dir(), file_name)

    if payload.format.lower() == "excel":
        generate_excel_report(report_data, full_path)
    else:
        generate_pdf_report(report_data, full_path)

    # Update export_path in DB
    conn.execute("UPDATE reports SET export_path = ? WHERE id = ?", (full_path, payload.report_id))
    conn.commit()
    conn.close()

    return {
        "status": "success",
        "format": payload.format.lower(),
        "file_name": file_name,
        "file_path": full_path
    }
