"""
tiktok_client.py
-----------------
Wrapper around the TikTok Content Posting API.

Docs: https://developers.tiktok.com/doc/content-posting-api-get-started
"""
import requests
from utils.env_loader import settings

TIKTOK_API_BASE = "https://open.tiktokapis.com/v2"


class TikTokClient:
    def __init__(self):
        self.access_token = settings.TIKTOK_ACCESS_TOKEN

    def is_configured(self) -> bool:
        return bool(self.access_token)

    def publish_video(self, video_url: str, caption: str) -> dict:
        """
        Initiates a PULL_FROM_URL video post. TikTok will fetch the video
        from `video_url` (must be a publicly reachable, verified domain).
        """
        if not self.is_configured():
            return {"success": False, "error": "TikTok credentials not configured in .env"}

        endpoint = f"{TIKTOK_API_BASE}/post/publish/video/init/"
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }
        payload = {
            "post_info": {
                "title": caption,
                "privacy_level": "SELF_ONLY",  # safest default for MVP; adjust per approved use case
            },
            "source_info": {
                "source": "PULL_FROM_URL",
                "video_url": video_url,
            },
        }
        try:
            resp = requests.post(endpoint, json=payload, headers=headers, timeout=30)
            resp.raise_for_status()
            return {"success": True, "data": resp.json()}
        except requests.RequestException as e:
            return {"success": False, "error": str(e)}
