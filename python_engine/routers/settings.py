from fastapi import APIRouter, HTTPException
from database import get_connection
from models.schemas import SettingsUpdateRequest, ApiKeyRequest
from services.keyring_manager import set_api_key, get_api_key, delete_api_key

router = APIRouter()

@router.get("/api/settings/api-key/status")
async def api_key_status():
    key = get_api_key()
    return {"configured": key is not None and len(key.strip()) > 0}

@router.put("/api/settings/api-key")
def update_api_key(payload: ApiKeyRequest):
    if not payload.api_key or len(payload.api_key.strip()) < 5:
        raise HTTPException(status_code=400, detail="Invalid API key provided.")
    success = set_api_key(payload.api_key.strip())
    if not success:
        raise HTTPException(status_code=500, detail="Failed to save API key to OS Credential Manager.")
    return {"status": "success", "configured": True}

@router.delete("/api/settings/api-key")
def remove_api_key():
    delete_api_key()
    return {"status": "removed", "configured": False}

@router.get("/api/settings")
def get_settings():
    conn = get_connection()
    rows = conn.execute("SELECT key, value FROM settings").fetchall()
    conn.close()
    
    result = {}
    for r in rows:
        result[r["key"]] = r["value"]
    return result

@router.put("/api/settings")
def update_settings(payload: SettingsUpdateRequest):
    conn = get_connection()
    if payload.locale is not None:
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('locale', ?)", (payload.locale,))
    if payload.theme is not None:
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('theme', ?)", (payload.theme,))
    if payload.export_path is not None:
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('export_path', ?)", (payload.export_path,))
    conn.commit()
    conn.close()
    return {"status": "success"}
