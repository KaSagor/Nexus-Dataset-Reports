import bcrypt
from fastapi import APIRouter, HTTPException
from database import get_connection
from models.schemas import PinRequest

router = APIRouter()

@router.get("/api/auth/status")
def auth_status():
    conn = get_connection()
    row = conn.execute("SELECT value FROM settings WHERE key = 'pin_enabled'").fetchone()
    conn.close()
    enabled = row["value"] == "true" if row else False
    return {"pin_enabled": enabled}

@router.post("/api/auth/set-pin")
def set_pin(payload: PinRequest):
    """
    Sync def CPU route running on thread pool. Hashes PIN with bcrypt.
    """
    if not payload.pin or len(payload.pin.strip()) < 4:
        raise HTTPException(status_code=400, detail="PIN must be at least 4 digits.")
        
    hashed = bcrypt.hashpw(payload.pin.strip().encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    conn = get_connection()
    conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('pin_hash', ?)", (hashed,))
    conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('pin_enabled', 'true')", ())
    conn.commit()
    conn.close()
    return {"status": "success", "pin_enabled": True}

@router.post("/api/auth/verify-pin")
def verify_pin(payload: PinRequest):
    """
    Sync def CPU route running on thread pool. Verifies bcrypt hash.
    """
    conn = get_connection()
    row = conn.execute("SELECT value FROM settings WHERE key = 'pin_hash'").fetchone()
    conn.close()
    
    if not row or not row["value"]:
        return {"verified": True}
        
    stored_hash = row["value"].encode('utf-8')
    verified = bcrypt.checkpw(payload.pin.strip().encode('utf-8'), stored_hash)
    
    if not verified:
        raise HTTPException(status_code=401, detail="Incorrect PIN")
        
    return {"verified": True}

@router.post("/api/auth/disable-pin")
def disable_pin():
    conn = get_connection()
    conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('pin_enabled', 'false')", ())
    conn.execute("DELETE FROM settings WHERE key = 'pin_hash'", ())
    conn.commit()
    conn.close()
    return {"status": "disabled", "pin_enabled": False}
