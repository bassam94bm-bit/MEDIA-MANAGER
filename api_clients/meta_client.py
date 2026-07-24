"""
meta_client.py
--------------
Thin wrapper around the Meta Graph API for publishing to a
Facebook Page and an Instagram Business Account.

Docs: https://developers.facebook.com/docs/graph-api
"""
import requests
from utils.env_loader import settings

GRAPH_URL = "https://graph.facebook.com/v20.0"


class MetaClient:
    def __init__(self):
        self.page_id = settings.META_PAGE_ID
        self.ig_account_id = settings.META_IG_BUSINESS_ACCOUNT_ID
        self.token = settings.META_PAGE_ACCESS_TOKEN

    def is_configured(self) -> bool:
        return bool(self.page_id and self.token)

    def publish_facebook_post(self, message: str, image_url: str | None = None) -> dict:
        """Publish a text (optionally with image) post to the connected Facebook Page."""
        if not self.is_configured():
            return {"success": False, "error": "Meta credentials not configured in .env"}

        endpoint = f"{GRAPH_URL}/{self.page_id}/feed"
        payload = {"message": message, "access_token": self.token}

        if image_url:
            endpoint = f"{GRAPH_URL}/{self.page_id}/photos"
            payload = {"url": image_url, "caption": message, "access_token": self.token}

        try:
            resp = requests.post(endpoint, data=payload, timeout=30)
            resp.raise_for_status()
            return {"success": True, "data": resp.json()}
        except requests.RequestException as e:
            return {"success": False, "error": str(e)}

    def publish_instagram_post(self, image_url: str, caption: str) -> dict:
        """
        Two-step Instagram publish flow:
        1. Create a media container.
        2. Publish the container.
        """
        if not self.ig_account_id or not self.token:
            return {"success": False, "error": "Instagram credentials not configured in .env"}

        try:
            container_resp = requests.post(
                f"{GRAPH_URL}/{self.ig_account_id}/media",
                data={
                    "image_url": image_url,
                    "caption": caption,
                    "access_token": self.token,
                },
                timeout=30,
            )
            container_resp.raise_for_status()
            creation_id = container_resp.json().get("id")

            publish_resp = requests.post(
                f"{GRAPH_URL}/{self.ig_account_id}/media_publish",
                data={"creation_id": creation_id, "access_token": self.token},
                timeout=30,
            )
            publish_resp.raise_for_status()
            return {"success": True, "data": publish_resp.json()}
        except requests.RequestException as e:
            return {"success": False, "error": str(e)}
