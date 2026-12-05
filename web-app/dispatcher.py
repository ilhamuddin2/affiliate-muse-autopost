import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

ACTIONS_FILE = Path("web-app/review_actions.json")
DISPATCHED_FILE = Path("web-app/dispatched_jobs.json")


def _load_json_list(path: Path) -> list[dict]:
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


def _save_json_list(path: Path, data: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def dispatch_approved_jobs() -> list[dict]:
    actions = _load_json_list(ACTIONS_FILE)
    dispatched = _load_json_list(DISPATCHED_FILE)

    already_sent_ids = {item["job_id"] for item in dispatched}
    newly_dispatched = []

    for entry in actions:
        job_id = entry.get("job_id")
        action = entry.get("action")

        if action == "approve" and job_id and job_id not in already_sent_ids:
            # Tempat integrasi API / jadwal posting per platform (TikTok, Reels, Shorts, dll.)
            record = {
                "job_id": job_id,
                "status": "dispatched_local",
                "approved_at": entry.get("updated_at"),
                "dispatched_at": datetime.now(timezone.utc).isoformat(),
            }
            dispatched.append(record)
            already_sent_ids.add(job_id)
            newly_dispatched.append(record)

    if newly_dispatched:
        _save_json_list(DISPATCHED_FILE, dispatched)

    return newly_dispatched


def watch_and_dispatch(interval_seconds: int = 5) -> None:
    print(f"Memantau {ACTIONS_FILE} setiap {interval_seconds} detik... (Tekan Ctrl+C untuk berhenti)")
    while True:
        hasil = dispatch_approved_jobs()
        if hasil:
            for item in hasil:
                print(f"[DISPATCHED] {item['job_id']} pada {item['dispatched_at']}")
        time.sleep(interval_seconds)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Dispatcher job affiliate yang sudah di-approve.")
    parser.add_argument("--watch", action="store_true", help="Jalankan terus-menerus memantau review_actions.json")
    parser.add_argument("--interval", type=int, default=5, help="Jeda pengecekan dalam detik (default: 5)")
    args = parser.parse_args()

    if args.watch:
        watch_and_dispatch(interval_seconds=max(1, args.interval))
    else:
        hasil = dispatch_approved_jobs()
        print(f"Job baru diproses: {len(hasil)}")
        for item in hasil:
            print(item)