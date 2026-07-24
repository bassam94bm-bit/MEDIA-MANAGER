"""
app.py
------
Media Manager — AI Multi-Agent Social Media Automation Platform (MVP)

Run with:
    streamlit run app.py
"""
import streamlit as st

from utils.branding import (
    configure_page,
    render_header,
    render_sidebar_logo,
    render_white_label_uploader,
)
from utils.env_loader import settings
from utils.input_validator import (
    validate_and_sanitize_idea,
    validate_url,
    validate_platform_selection,
)
from agents.crew import run_content_pipeline, PLATFORMS
from api_clients.meta_client import MetaClient
from api_clients.youtube_client import YouTubeClient
from api_clients.tiktok_client import TikTokClient

# ---- MUST be the first Streamlit call ----
configure_page()
# Bypass login and start the app directly on the dashboard for demo/MVP.
# WARNING: This forcibly disables auth flow. Re-enable require_login() for production.
try:
    st.session_state.setdefault("authenticated", True)
except Exception:
    # When importing or running in a non-Streamlit context, session_state may not be available
    pass

import textwrap

# Inject Tailwind CDN and glassmorphism UI overrides for a launch-ready MVP demo
st.markdown(
    textwrap.dedent(
        """
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
:root { font-family: 'Inter', ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial; }
/* Glassmorphism and high-contrast overrides */
.glass { background: rgba(255,255,255,0.04) !important; -webkit-backdrop-filter: blur(10px) !important; backdrop-filter: blur(10px) !important; border: 1px solid rgba(59,130,246,0.12) !important; border-radius: 12px !important; box-shadow: 0 8px 30px rgba(2,6,23,0.6) !important; color: #FFFFFF !important; padding: 16px !important; }
.tw-card { background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01)) !important; border-radius: 12px !important; padding: 18px !important; border: 1px solid rgba(59,130,246,0.08) !important; box-shadow: 0 6px 24px rgba(2,6,23,0.55) !important; color: #FFFFFF !important; margin-bottom: 18px !important; }
.stApp input, .stApp textarea, .stApp select, .stApp option, .stApp .stTextInput input, .stApp .stTextArea textarea { color: #FFFFFF !important; background: rgba(255,255,255,0.02) !important; border: 1px solid rgba(59,130,246,0.10) !important; padding: 10px !important; border-radius: 10px !important; }
.stApp input::placeholder, .stApp textarea::placeholder { color: #FFFFFF !important; opacity: 0.95 !important; }
.stApp div[data-testid="stWidgetLabel"], .stApp label { color: #FFFFFF !important; font-weight:700 !important; }
div.stButton > button { background: linear-gradient(90deg,#3B82F6,#2563EB) !important; color: #FFFFFF !important; border-radius: 10px !important; padding: 10px 16px !important; border: none !important; box-shadow: 0 10px 30px rgba(59,130,246,0.12) !important; font-weight:700 !important; }
div.stButton > button:hover { transform: translateY(-2px) !important; }
section[data-testid="stSidebar"] { background: rgba(255,255,255,0.02) !important; }
section[data-testid="stSidebar"] * { color: #FFFFFF !important; }
.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp span { color: #FFFFFF !important; }
.mm-badge-approve { background: rgba(16,185,129,0.12); color: #10B981; padding:6px 8px; border-radius:8px; font-weight:700; }
.mm-badge-reject { background: rgba(239,68,68,0.12); color: #EF4444; padding:6px 8px; border-radius:8px; font-weight:700; }
.stApp { background: #090D16 !important; }
</style>
        """
    ),
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Simple login gate (MVP-level auth; swap for a real auth provider in prod)
# ---------------------------------------------------------------------------
def require_login():
    if st.session_state.get("authenticated"):
        return True

    render_header("Sign in to continue")
    with st.form("login_form"):
        user = st.text_input("Username")
        pw = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Sign in")
    if submitted:
        if user == settings.APP_ADMIN_USER and pw == settings.APP_ADMIN_PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Invalid credentials.")
    return False


if not require_login():
    st.stop()


# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------
render_sidebar_logo()
# High-contrast toggle: lets a user force bright white text for better readability
high_contrast = st.sidebar.checkbox("High contrast (white text)", key="high_contrast_toggle")
if high_contrast:
    st.markdown(
        """
        <style>
        /* Force white text and high-contrast inputs when the toggle is enabled */
        .stApp * { color: #FFFFFF !important; }
        .stApp input, .stApp textarea, .stApp select, .stApp option, .stApp button {
            color: #FFFFFF !important;
            background-color: #0e1117 !important;
            border-color: #2a2f3a !important;
        }
        input::placeholder, textarea::placeholder, ::-webkit-input-placeholder,
        ::-moz-placeholder, :-ms-input-placeholder, :-moz-placeholder {
            color: #FFFFFF !important;
            opacity: 1 !important;
        }
        </style>
        """, unsafe_allow_html=True,
    )
page = st.sidebar.radio(
    "Navigate",
    ["🚀 Create Content", "✅ Review & Publish Queue", "🎨 White-Labeling", "⚙️ Connections"],
)

missing = settings.missing_platform_keys()
if any(missing.values()):
    not_ready = [k for k, v in missing.items() if v]
    st.sidebar.warning("Not configured yet:\n" + "\n".join(f"- {n}" for n in not_ready))

if st.sidebar.button("Log out"):
    st.session_state.authenticated = False
    st.rerun()

# session state for the human-in-the-loop queue
st.session_state.setdefault("review_queue", [])  # list of dicts: {id, content, platforms, status}

render_header()
# Tailwind-styled hero header for a polished SaaS look
st.markdown("""
<div style='display:flex;align-items:center;justify-content:space-between;margin-bottom:18px'>
  <div>
    <h1 style='margin:0;font-size:20px;color:#FFFFFF;font-weight:800'>Media Manager</h1>
    <div style='color:rgba(255,255,255,0.65);font-size:13px'>AI-powered social media content creation & scheduling</div>
  </div>
  <div style='display:flex;gap:10px;align-items:center'>
    <div style='font-size:13px;color:rgba(255,255,255,0.85)'>Theme</div>
    <a href='#' style='background:linear-gradient(90deg,#3B82F6,#2563EB);padding:8px 12px;border-radius:10px;color:#fff;font-weight:700;text-decoration:none;'>Launch demo</a>
  </div>
</div>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Page: Create Content
# ---------------------------------------------------------------------------
if page == "🚀 Create Content":
    st.markdown("<div class='tw-card'>", unsafe_allow_html=True)
    st.markdown("<h2 class='tw-hero' style='font-size:20px;margin:0 0 8px 0;font-weight:800;color:#FFFFFF'>New content idea</h2>", unsafe_allow_html=True)
    idea = st.text_area(
        "Paste your raw idea, notes, or script",
        height=160,
        placeholder="e.g. Announce our new summer collection launching this Friday...",
    )
    target_platforms = st.multiselect(
        "Target platforms", options=[p.capitalize() for p in PLATFORMS],
        default=[p.capitalize() for p in PLATFORMS],
    )

    generate = st.button("✨ Generate with AI Agents", type="primary", disabled=not idea.strip())
    st.markdown("</div>", unsafe_allow_html=True)

    if generate:
        # Validate inputs
        is_valid, idea_error = validate_and_sanitize_idea(idea)
        if not is_valid:
            st.error(f"Idea validation failed: {idea_error}")
        else:
            is_valid_platforms, platform_error = validate_platform_selection([p.lower() for p in target_platforms])
            if not is_valid_platforms:
                st.error(f"Platform selection failed: {platform_error}")
            elif not settings.OPENAI_API_KEY:
                st.error("OPENAI_API_KEY is not set in .env. Add it before generating content.")
            else:
                with st.spinner("Content Creator → Compliance → Publisher agents working..."):
                    try:
                        result_text = run_content_pipeline(idea, [p.lower() for p in target_platforms])
                        item = {
                            "id": len(st.session_state.review_queue) + 1,
                            "idea": idea,
                            "platforms": target_platforms,
                            "content": result_text,
                            "status": "pending",  # pending | approved | rejected
                        }
                        st.session_state.review_queue.append(item)
                        st.success("Draft generated. Go to 'Review & Publish Queue' to approve it.")
                    except Exception as e:
                        st.error(f"Agent pipeline failed: {e}")


# ---------------------------------------------------------------------------
# Page: Review & Publish Queue  (Human-in-the-Loop)
# ---------------------------------------------------------------------------
elif page == "✅ Review & Publish Queue":
    st.subheader("Human-in-the-Loop Review Queue")

    if not st.session_state.review_queue:
        st.info("No drafts yet. Generate one from 'Create Content'.")

    for item in reversed(st.session_state.review_queue):
        with st.container():
            st.markdown("<div class='tw-card'>", unsafe_allow_html=True)
            st.markdown(f"<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:8px'><strong style='font-size:16px;color:#FFFFFF'>Draft #{item['id']}</strong><small style='color:rgba(255,255,255,0.65)'>Platforms: {', '.join(item['platforms'])}</small></div>", unsafe_allow_html=True)

            status = item["status"]
            badge_class = {
                "pending": "",
                "approved": "mm-badge-approve",
                "rejected": "mm-badge-reject",
            }[status]
            if status != "pending":
                st.markdown(f"<span class='{badge_class}'>Status: {status.upper()}</span>",
                             unsafe_allow_html=True)

            edited = st.text_area(
                "Content (editable before approval)",
                value=item["content"],
                height=260,
                key=f"edit_{item['id']}",
            )

            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("✅ Approve", key=f"approve_{item['id']}"):
                    item["content"] = edited
                    item["status"] = "approved"
                    st.rerun()
            with col2:
                if st.button("✏️ Save Edit", key=f"save_{item['id']}"):
                    item["content"] = edited
                    st.success("Edit saved.")
            with col3:
                if st.button("❌ Reject", key=f"reject_{item['id']}"):
                    item["status"] = "rejected"
                    st.rerun()

            if item["status"] == "approved":
                st.divider()
                st.caption(
                    "Publishing requires a real media URL (image/video hosted "
                    "publicly) since platform APIs pull from a URL, not a local file."
                )
                media_url = st.text_input(
                    "Public media URL (image for FB/IG, video for TikTok/YouTube)",
                    key=f"media_{item['id']}",
                )
                publish_targets = st.multiselect(
                    "Publish now to:", item["platforms"], key=f"targets_{item['id']}"
                )
                if st.button("📤 Publish approved content", key=f"publish_{item['id']}"):
                    # Validate media URL if provided
                    if publish_targets and media_url:
                        is_valid_url, url_error = validate_url(media_url)
                        if not is_valid_url:
                            st.error(f"Media URL validation failed: {url_error}")
                        else:
                            with st.spinner("Publishing..."):
                                for platform in publish_targets:
                                    p = platform.lower()
                                    if p == "facebook":
                                        res = MetaClient().publish_facebook_post(item["content"], media_url)
                                    elif p == "instagram":
                                        res = MetaClient().publish_instagram_post(media_url, item["content"])
                                    elif p == "tiktok":
                                        res = TikTokClient().publish_video(media_url, item["content"])
                                    elif p == "youtube":
                                        st.warning(
                                            "YouTube upload requires a local file path on the server "
                                            "running this app (not a URL). Use the API client directly "
                                            "or extend this UI with a file uploader."
                                        )
                                        continue
                                    else:
                                        continue

                                    if res.get("success"):
                                        st.success(f"{platform}: published")
                                    else:
                                        st.error(f"{platform} failed: {res.get('error')}")

            st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Page: White-Labeling
# ---------------------------------------------------------------------------
elif page == "🎨 White-Labeling":
    st.markdown("<div class='tw-card'>", unsafe_allow_html=True)
    render_white_label_uploader()
    st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Page: Connections (read-only status of .env configuration)
# ---------------------------------------------------------------------------
elif page == "⚙️ Connections":
    st.subheader("Platform Connections")
    st.write("Status is read from your `.env` file. No keys are ever shown or stored in the UI.")
    status = settings.missing_platform_keys()
    for name, is_missing in status.items():
        icon = "🔴 Not configured" if is_missing else "🟢 Configured"
        st.markdown(f"**{name}**: {icon}")
    st.caption(
        "To connect a platform, add its keys to your `.env` file (see `.env.example`) "
        "and restart the app. Keys are never written into source code."
    )
