import json
import asyncio
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from job_registry import get_job

router = APIRouter()

@router.get("/api/progress/{job_id}")
async def stream_progress(job_id: str):
    """
    Lightweight async def SSE stream to communicate progress ticks to Electron.
    """
    async def event_generator():
        while True:
            job = get_job(job_id)
            if not job:
                yield f"data: {json.dumps({'error': 'job_not_found'})}\n\n"
                break
            yield f"data: {json.dumps(job)}\n\n"
            if job["status"] in ("done", "failed"):
                break
            await asyncio.sleep(0.4)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
    )
