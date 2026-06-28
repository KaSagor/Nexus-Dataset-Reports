import sys
import argparse
import os
import signal
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from routers import analyze, progress, upload, export, draft, settings, auth

app = FastAPI(title="Nexus Dataset Reports Core Engine")

# 1. CORS Guard Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_private_network_header(request, call_next):
    if request.method == "OPTIONS":
        from fastapi.responses import Response
        res = Response()
        res.headers["Access-Control-Allow-Origin"] = "*"
        res.headers["Access-Control-Allow-Methods"] = "*"
        res.headers["Access-Control-Allow-Headers"] = "*"
        res.headers["Access-Control-Allow-Private-Network"] = "true"
        return res
    res = await call_next(request)
    res.headers["Access-Control-Allow-Private-Network"] = "true"
    return res

# Register routers
app.include_router(analyze.router)
app.include_router(progress.router)
app.include_router(upload.router)
app.include_router(export.router)
app.include_router(draft.router)
app.include_router(settings.router)
app.include_router(auth.router)

@app.on_event("startup")
def on_startup():
    init_db()

@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}

@app.post("/api/shutdown")
async def shutdown():
    print("[Engine] Shutdown requested from Electron.")
    os.kill(os.getpid(), signal.SIGTERM)
    return {"status": "shutting_down"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ForgeReport Python Core Engine")
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", 17432)), help="Port to bind server")
    args = parser.parse_args()

    print(f"[Engine] Starting server on port {args.port}...")
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="info")
