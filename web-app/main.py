import json
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse

app = FastAPI(title="Affiliate Auto-Post Bridge")

LOG_FILE = Path("web-app/review_actions.json")


def _load_logs() -> list[dict]:
    if not LOG_FILE.exists():
        return []
    return json.loads(LOG_FILE.read_text(encoding="utf-8"))


def _save_logs(logs: list[dict]) -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE.write_text(json.dumps(logs, ensure_ascii=False, indent=2), encoding="utf-8")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/review", response_class=HTMLResponse)
def review_action(
    job_id: str = Query(...),
    action: str = Query(..., pattern="^(approve|skip)$"),
):
    logs = _load_logs()
    entry = {
        "job_id": job_id,
        "action": action,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    logs.append(entry)
    _save_logs(logs)

    status_label = "DISETUJUI (Siap Auto-Post)" if action == "approve" else "DILEWATI (Skip)"
    return f"""
    <html>
      <head><title>Review Status</title></head>
      <body style="font-family: Arial, sans-serif; padding: 32px;">
        <h2>Status Job: {job_id}</h2>
        <p>Keputusan tercatat: <strong>{status_label}</strong></p>
        <p>Tersimpan ke <code>web-app/review_actions.json</code>.</p>
      </body>
    </html>
    """


# --- ENDPOINT BARU UNTUK MEMBACA DAFTAR KEPUTUSAN ---
@app.get("/reviews")
def list_reviews():
    return _load_logs()
