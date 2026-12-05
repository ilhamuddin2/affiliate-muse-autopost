import json
import os
import requests


def send_clip_for_review(payload: dict, bot_token: str, chat_id: str, approve_base_url: str) -> dict:
    api_base = f"https://api.telegram.org/bot{bot_token}"
    caption_preview = (
        f"<b>Job:</b> {payload['job_id']}\n"
        f"<b>Produk:</b> {payload['product']['name']}\n"
        f"<b>Link:</b> {payload['product']['affiliate_link']}\n"
        f"<b>Platform:</b> {', '.join(payload['platforms'])}\n\n"
        f"{payload['content']['caption_by_platform'].get('tiktok', '')[:400]}"
    )

    reply_markup = {
        "inline_keyboard": [[
            {
                "text": "Approve & Post",
                "url": f"{approve_base_url}?job_id={payload['job_id']}&action=approve",
            },
            {
                "text": "Skip",
                "url": f"{approve_base_url}?job_id={payload['job_id']}&action=skip",
            },
        ]]
    }

    with open(payload["media"]["video_path"], "rb") as video_file:
        resp = requests.post(
            f"{api_base}/sendVideo",
            data={
                "chat_id": chat_id,
                "caption": caption_preview,
                "parse_mode": "HTML",
                "reply_markup": json.dumps(reply_markup),
            },
            files={"video": video_file},
            timeout=120,
        )
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    sample_payload = {
        "job_id": "aff-test-001",
        "product": {
            "name": "Produk Tes",
            "affiliate_link": "https://example.com/produk",
        },
        "content": {
            "caption_by_platform": {
                "tiktok": "Hasil tes render video 9:16 otomatis."
            }
        },
        "media": {
            "video_path": "output/tes_9_16.mp4",
        },
        "platforms": ["instagram", "facebook", "tiktok", "youtube"],
    }

    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    base_url = os.environ.get("WEB_APP_APPROVE_URL", "https://example.com/review")

    if not token or not chat:
        print("Set dulu TELEGRAM_BOT_TOKEN dan TELEGRAM_CHAT_ID sebelum tes kirim.")
    else:
        hasil = send_clip_for_review(sample_payload, token, chat, base_url)
        print("Terkirim ke Telegram:", hasil.get("ok"))