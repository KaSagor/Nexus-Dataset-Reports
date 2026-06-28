import uuid
import json
import polars as pl
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database import get_connection
from services.ai_client import get_api_key
import google.generativeai as genai

router = APIRouter()

class DraftRequest(BaseModel):
    upload_id: str
    message_type: str = "reminder"  # "reminder" | "welcome" | "alert"
    context: str = ""
    language: str = "en"

@router.post("/api/draft")
def generate_drafts(payload: DraftRequest):
    """
    Sync def CPU route running on thread pool. Filters target rows and generates personalized message drafts.
    """
    conn = get_connection()
    upload = conn.execute("SELECT * FROM uploads WHERE id = ?", (payload.upload_id,)).fetchone()
    
    if not upload:
        conn.close()
        raise HTTPException(status_code=404, detail="Upload dataset not found")

    file_path = upload["file_path"]
    
    try:
        ext = file_path.split('.')[-1].lower()
        if ext == 'csv':
            df = pl.read_csv(file_path, ignore_errors=True).head(5)
        else:
            df = pl.read_excel(file_path).head(5)
        sample_rows = df.to_dicts()
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=f"Failed to read dataset for drafting: {e}")

    api_key = get_api_key()
    drafts = []
    
    for idx, row in enumerate(sample_rows):
        recipient = str(row.get('customer_name') or row.get('name') or row.get('client') or f"Customer #{idx+1}")
        
        if api_key:
            try:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel("gemini-1.5-flash")
                prompt = f"""
Write a personalized insurance {payload.message_type} message for customer '{recipient}'.
Context: {payload.context or 'Policy account updates'}
Customer record details: {json.dumps(row)}
Output format: JSON object with keys "subject" and "body". Language: {payload.language}.
"""
                res = model.generate_content(prompt)
                text = res.text.strip()
                if text.startswith("```"):
                    text = text.split("```")[1].replace("json", "").strip()
                parsed = json.loads(text)
                subject = parsed.get("subject", f"Insurance Account {payload.message_type.title()}")
                body = parsed.get("body", text)
            except Exception:
                subject, body = build_fallback_message(recipient, payload.message_type, payload.language)
        else:
            subject, body = build_fallback_message(recipient, payload.message_type, payload.language)

        draft_id = str(uuid.uuid4())
        conn.execute(
            """
            INSERT INTO drafts (id, upload_id, filter_rule, message_type, recipient, subject, body)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (draft_id, payload.upload_id, payload.context, payload.message_type, recipient, subject, body)
        )
        drafts.append({
            "id": draft_id,
            "recipient": recipient,
            "subject": subject,
            "body": body
        })

    conn.commit()
    conn.close()

    return {"count": len(drafts), "drafts": drafts}

@router.get("/api/drafts")
def list_drafts():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM drafts ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def build_fallback_message(recipient: str, msg_type: str, lang: str) -> tuple[str, str]:
    if lang == "bn":
        return (
            f"আপনার বীমা পলিসি আপডেট - {recipient}",
            f"প্রিয় {recipient},\nআপনার পলিসির জন্য {msg_type} নোটিফিকেশন প্রক্রিয়াজাত করা হয়েছে। বিস্তারিত জানতে আমাদের কাস্টমার কেয়ারে যোগাযোগ করুন।"
        )
    else:
        return (
            f"Insurance Policy Notice — {recipient}",
            f"Dear {recipient},\nThis is an automated {msg_type} regarding your insurance policy account. Please contact support if you have any questions."
        )
