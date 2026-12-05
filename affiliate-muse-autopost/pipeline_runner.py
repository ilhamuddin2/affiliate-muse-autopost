import importlib.util
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from tools.trend_fetcher import fetch_trends
from tools.media_builder import build_vertical_clip

_notifier_path = Path(__file__).resolve().parent / "telegram-bridge" / "bot_notifier.py"
_spec = importlib.util.spec_from_file_location("bot_notifier", _notifier_path)
_notifier_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_notifier_mod)
send_clip_for_review = _notifier_mod.send_clip_for_review


def run_pipeline(
    input_video: str,
    product_name: str = "Produk Affiliate Pilihan",
    affiliate_link: str = "https://example.com/produk",
    approve_base_url: str = "http://127.0.0.1:8000/review",
) -> dict:
    trends = fetch_trends(limit_per_feed=5)
    Path("trends_output.json").write_text(
        json.dumps(trends, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    top_trend_title = trends[0]["title"] if trends else "Tren Hari Ini"
    hook_text = top_trend_title[:45]

    job_id = f"aff-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"
    rendered_video = f"output/{job_id}_9_16.mp4"

    build_vertical_clip(
        input_video=input_video,
        output_video=rendered_video,
        top_text=hook_text,
    )

    payload = {
        "job_id": job_id,
        "product": {
            "name": product_name,
            "affiliate_link": affiliate_link,
        },
        "content": {
            "caption_by_platform": {
                "tiktok": f"{top_trend_title} — cek rekomendasi {product_name} di {affiliate_link}",
                "instagram": f"{top_trend_title} — {product_name} ({affiliate_link})",
                "youtube": f"{top_trend_title} - {product_name}",
                "facebook": f"{top_trend_title} — {product_name}",
            }
        },
        "media": {
            "video_path": rendered_video,
        },
        "platforms": ["instagram", "facebook", "tiktok", "youtube"],
    }

    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    base_url = os.environ.get("WEB_APP_APPROVE_URL", approve_base_url).strip()

    if not bot_token or not chat_id:
        raise RuntimeError("Set dulu TELEGRAM_BOT_TOKEN dan TELEGRAM_CHAT_ID di environment.")

    telegram_res = send_clip_for_review(payload, bot_token, chat_id, base_url)

    return {
        "job_id": job_id,
        "trend_used": top_trend_title,
        "video_path": rendered_video,
        "telegram_ok": telegram_res.get("ok"),
    }


if __name__ == "__main__":
    summary = run_pipeline(
        input_video="iki.mp4",
        product_name="Produk Tes Otomatis",
        affiliate_link="https://example.com/aff",
    )
    print("Pipeline selesai:", json.dumps(summary, ensure_ascii=False, indent=2))