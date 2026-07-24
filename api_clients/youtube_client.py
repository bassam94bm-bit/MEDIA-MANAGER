"""
youtube_client.py
------------------
Wrapper around the YouTube Data API v3 for uploading Shorts/videos.

Docs: https://developers.google.com/youtube/v3/guides/uploading_a_video
"""
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow  # noqa: F401 (kept for future OAuth flow UI)
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from utils.env_loader import settings

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


class YouTubeClient:
    def __init__(self):
        self.client_id = settings.YOUTUBE_CLIENT_ID
        self.client_secret = settings.YOUTUBE_CLIENT_SECRET
        self.refresh_token = settings.YOUTUBE_REFRESH_TOKEN

    def is_configured(self) -> bool:
        return bool(self.client_id and self.client_secret and self.refresh_token)

    def _get_service(self):
        creds = Credentials(
            token=None,
            refresh_token=self.refresh_token,
            client_id=self.client_id,
            client_secret=self.client_secret,
            token_uri="https://oauth2.googleapis.com/token",
            scopes=SCOPES,
        )
        return build("youtube", "v3", credentials=creds)

    def upload_video(
        self,
        file_path: str,
        title: str,
        description: str,
        tags: list[str] | None = None,
        privacy_status: str = "private",
    ) -> dict:
        if not self.is_configured():
            return {"success": False, "error": "YouTube credentials not configured in .env"}

        try:
            youtube = self._get_service()
            body = {
                "snippet": {
                    "title": title,
                    "description": description,
                    "tags": tags or [],
                    "categoryId": "22",
                },
                "status": {"privacyStatus": privacy_status},
            }
            media = MediaFileUpload(file_path, chunksize=-1, resumable=True)
            request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
            response = request.execute()
            return {"success": True, "data": response}
        except Exception as e:  # broad: surfaces API/auth errors to the UI
            return {"success": False, "error": str(e)}
