import os
import uuid
import json
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from pydantic import BaseModel
from database import get_connection
from services.data_profiler import profile_dataset

router = APIRouter()

class LocalPathUploadRequest(BaseModel):
    file_path: str

def get_storage_dir() -> str:
    app_data = os.getenv("APPDATA")
    if not app_data:
        app_data = os.path.expanduser("~")
    storage_dir = os.path.join(app_data, "NexusDatasetReports", "uploads")
    os.makedirs(storage_dir, exist_ok=True)
    return storage_dir

@router.post("/api/upload")
def upload_file(file: UploadFile = File(...)):
    """
    Sync def route running on FastAPI thread pool for CPU-safe Polars parsing.
    Accepts multipart file upload, saves to disk, profiles columns, and logs to SQLite.
    """
    filename = file.filename
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ('.csv', '.xlsx', '.xls'):
        raise HTTPException(status_code=400, detail="Only CSV and Excel (.xlsx, .xls) files are supported.")
        
    upload_id = str(uuid.uuid4())
    storage_path = os.path.join(get_storage_dir(), f"{upload_id}_{filename}")
    
    with open(storage_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    file_size = os.path.getsize(storage_path)
    
    try:
        profile = profile_dataset(storage_path)
    except Exception as e:
        if os.path.exists(storage_path):
            os.remove(storage_path)
        raise HTTPException(status_code=400, detail=f"Failed to parse dataset: {str(e)}")
        
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO uploads (id, filename, file_path, file_size, row_count, col_count, col_meta)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            upload_id,
            filename,
            storage_path,
            file_size,
            profile["row_count"],
            profile["col_count"],
            json.dumps(profile["col_meta"])
        )
    )
    conn.commit()
    conn.close()
    
    return {
        "upload_id": upload_id,
        "filename": filename,
        "file_path": storage_path,
        "file_size": file_size,
        "row_count": profile["row_count"],
        "col_count": profile["col_count"],
        "columns": profile["col_meta"],
        "sample_rows": profile["sample_rows"]
    }

@router.get("/api/uploads")
def list_uploads():
    conn = get_connection()
    rows = conn.execute("SELECT id, filename, file_path, file_size, row_count, col_count, col_meta, uploaded_at FROM uploads ORDER BY uploaded_at DESC").fetchall()
    conn.close()
    
    result = []
    for r in rows:
        item = dict(r)
        item["col_meta"] = json.loads(item["col_meta"]) if item.get("col_meta") else []
        result.append(item)
    return result

@router.delete("/api/uploads/{upload_id}")
def delete_upload(upload_id: str):
    conn = get_connection()
    row = conn.execute("SELECT file_path FROM uploads WHERE id = ?", (upload_id,)).fetchone()
    if row and row["file_path"] and os.path.exists(row["file_path"]):
        try:
            os.remove(row["file_path"])
        except Exception:
            pass
    conn.execute("DELETE FROM uploads WHERE id = ?", (upload_id,))
    conn.commit()
    conn.close()
    return {"status": "deleted"}
