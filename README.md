# Media Manager — AI Multi-Agent Social Media Automation (MVP)

An AI multi-agent platform (Streamlit + CrewAI) that turns a raw idea into
platform-tailored content for Facebook, Instagram, TikTok, and YouTube —
with a human-in-the-loop approval step before anything is published.

## Project structure

```
media_manager/
├── app.py                     # Streamlit UI entrypoint
├── agents/
│   └── crew.py                 # CrewAI: Content Creator, Compliance, Publisher agents
├── api_clients/
│   ├── meta_client.py          # Facebook + Instagram (Graph API)
│   ├── youtube_client.py       # YouTube Data API v3
│   └── tiktok_client.py        # TikTok Content Posting API
├── utils/
│   ├── branding.py              # Dark theme + white-labeling (logo upload)
│   └── env_loader.py            # Loads all secrets from .env
├── assets/
│   └── logo.png                 # Put your default logo here (not included)
├── requirements.txt
├── .env.example
└── README.md
```

## 1. Install

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Configure secrets

```bash
cp .env.example .env
```

Fill in `.env` with your real keys. **Never commit `.env` to git.**

Required at minimum to generate content:
- `OPENAI_API_KEY`

Required per platform to actually publish:
- Facebook/Instagram: `META_PAGE_ACCESS_TOKEN`, `META_PAGE_ID`, `META_IG_BUSINESS_ACCOUNT_ID`
- YouTube: `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`
- TikTok: `TIKTOK_CLIENT_KEY`, `TIKTOK_ACCESS_TOKEN`

## 3. Add your logo

Drop your default logo at `assets/logo.png`. If it's missing, the app
falls back to a 🤖 favicon and skips the header image gracefully.

## 4. Run locally

```bash
streamlit run app.py
```

Default login (change these in `.env`):
- Username: `admin`
- Password: `change_me`

## 5. Deploy to Streamlit Community Cloud

1. Push this repo to GitHub (make sure `.env` is in `.gitignore` — it is, by default).
2. On [share.streamlit.io](https://share.streamlit.io), create a new app pointing to `app.py`.
3. In the app's **Settings → Secrets**, paste the contents of your `.env`
   file (Streamlit Cloud uses the same `KEY=value` format via `st.secrets`,
   but this codebase reads from `os.environ`/`.env` via `python-dotenv`,
   which also works if you set them as **Environment variables** in the
   advanced deploy settings).
4. Deploy. Free tier is sufficient for this MVP (no heavy compute; the
   CrewAI agents just make LLM API calls).

## How the Human-in-the-Loop flow works

1. **Create Content** → you type an idea, pick target platforms, click
   "Generate with AI Agents".
2. The **Content Creator Agent** drafts per-platform copy → the
   **Compliance & Quality Agent** reviews/fixes it → the **Publisher Agent**
   formats final fields — all before a human ever sees it.
3. **Review & Publish Queue** → a manager can **Approve**, **Edit**, or
   **Reject** the draft. Nothing is sent to any social platform until
   a human clicks **Approve** and then **Publish**.

## Notes & next steps for production

- Swap the simple username/password gate for real auth (e.g. Streamlit's
  built-in auth, Auth0, or your identity provider).
- Add persistent storage (Postgres/SQLite) for the review queue instead
  of in-memory `st.session_state`.
- Add a scheduler (e.g. APScheduler or a cron worker) for "schedule for
  later" instead of only "publish now".
- YouTube uploads need a local video file on the server; wire up
  `st.file_uploader` + `api_clients/youtube_client.py::upload_video`.
