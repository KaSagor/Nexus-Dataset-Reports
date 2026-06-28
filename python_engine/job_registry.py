import threading

_registry_lock = threading.Lock()
job_registry: dict = {}

def get_job(job_id: str) -> dict | None:
    with _registry_lock:
        job = job_registry.get(job_id)
        return dict(job) if job else None

def update_job(job_id: str, pct: int, stage: str, status: str = "processing", report_id: str | None = None, error: str | None = None):
    with _registry_lock:
        data = {
            "status": status,
            "pct": pct,
            "stage": stage
        }
        if report_id:
            data["report_id"] = report_id
        if error:
            data["error"] = error
        job_registry[job_id] = data
