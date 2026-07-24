"""
env_loader.py
--------------
Central place to load all secrets from the .env file.
No API key is ever hard-coded in the source. Every module that needs
a credential should import `settings` from here instead of calling
os.environ directly.
"""
import os
from dotenv import load_dotenv

load_dotenv()  # reads .env from project root


class Settings:
    # AI model
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # Meta (Facebook / Instagram)
    META_APP_ID: str = os.getenv("META_APP_ID", "")
    META_APP_SECRET: str = os.getenv("META_APP_SECRET", "")
    META_PAGE_ACCESS_TOKEN: str = os.getenv("META_PAGE_ACCESS_TOKEN", "")
    META_PAGE_ID: str = os.getenv("META_PAGE_ID", "")
    META_IG_BUSINESS_ACCOUNT_ID: str = os.getenv("META_IG_BUSINESS_ACCOUNT_ID", "")

    # YouTube
    YOUTUBE_CLIENT_ID: str = os.getenv("YOUTUBE_CLIENT_ID", "")
    YOUTUBE_CLIENT_SECRET: str = os.getenv("YOUTUBE_CLIENT_SECRET", "")
    YOUTUBE_REFRESH_TOKEN: str = os.getenv("YOUTUBE_REFRESH_TOKEN", "")

    # TikTok
    TIKTOK_CLIENT_KEY: str = os.getenv("TIKTOK_CLIENT_KEY", "")
    TIKTOK_CLIENT_SECRET: str = os.getenv("TIKTOK_CLIENT_SECRET", "")
    TIKTOK_ACCESS_TOKEN: str = os.getenv("TIKTOK_ACCESS_TOKEN", "")

    # Simple app login (MVP only — replace with real auth for production)
    APP_ADMIN_USER: str = os.getenv("APP_ADMIN_USER", "admin")
    APP_ADMIN_PASSWORD: str = os.getenv("APP_ADMIN_PASSWORD", "change_me")

    @classmethod
    def missing_platform_keys(cls) -> dict:
        """Returns which platforms are not fully configured, for UI warnings."""
        return {
            "Meta (Facebook/Instagram)": not all(
                [cls.META_PAGE_ACCESS_TOKEN, cls.META_PAGE_ID]
            ),
            "YouTube": not all(
                [cls.YOUTUBE_CLIENT_ID, cls.YOUTUBE_CLIENT_SECRET, cls.YOUTUBE_REFRESH_TOKEN]
            ),
            "TikTok": not all([cls.TIKTOK_CLIENT_KEY, cls.TIKTOK_ACCESS_TOKEN]),
            "OpenAI / LLM": not bool(cls.OPENAI_API_KEY),
        }


settings = Settings()
