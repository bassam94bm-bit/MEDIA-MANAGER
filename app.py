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
from agents.crew import run_content_pipeline, PLATFORMS
from api_clients.meta_client import MetaClient
from api_clients.youtube_client import YouTubeClient
from api_clients.tiktok_client import TikTokClient

# ---- MUST be the first Streamlit call ----
configure_page()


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


# ---------------------------------------------------------------------------
# Page: Create Content
# ---------------------------------------------------------------------------
if page == "🚀 Create Content":
    st.markdown("<div class='mm-card'>", unsafe_allow_html=True)
    st.subheader("New content idea")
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
        if not settings.OPENAI_API_KEY:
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
            st.markdown("<div class='mm-card'>", unsafe_allow_html=True)
            st.markdown(f"**Draft #{item['id']}** — platforms: {', '.join(item['platforms'])}")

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
                    with st.spinner("Publishing..."):
                        for platform in publish_targets:
                            p = platform.lower()
                            if p == "facebook":
                                res = MetaClient().publish_facebook_post(item["content"], media_url or None)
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
                                st.success(f"{platform}: published ✅")
                            else:
                                st.error(f"{platform} failed: {res.get('error')}")

            st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Page: White-Labeling
# ---------------------------------------------------------------------------
elif page == "🎨 White-Labeling":
    st.markdown("<div class='mm-card'>", unsafe_allow_html=True)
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
