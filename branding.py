"""
branding.py
-----------
Handles the "Media Manager" identity and the White-Labeling feature:
- Loads the default logo.png
- Lets a manager upload a client_logo.png that overrides the default
  logo everywhere in the app for that browser session / deployment.
- Injects a professional dark-mode CSS theme.
"""
import os
from pathlib import Path
import streamlit as st
from PIL import Image

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
DEFAULT_LOGO_PATH = ASSETS_DIR / "logo.png"
CLIENT_LOGO_PATH = ASSETS_DIR / "client_logo.png"

APP_NAME = "Media Manager"


def get_active_logo_path() -> Path | None:
    """Client logo (white-label) takes priority over the default logo."""
    if CLIENT_LOGO_PATH.exists():
        return CLIENT_LOGO_PATH
    if DEFAULT_LOGO_PATH.exists():
        return DEFAULT_LOGO_PATH
    return None


def configure_page():
    """Must be the first Streamlit call in app.py."""
    logo_path = get_active_logo_path()
    favicon = str(logo_path) if logo_path else "🤖"
    st.set_page_config(
        page_title=APP_NAME,
        page_icon=favicon,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _inject_dark_theme_css()


def _inject_dark_theme_css():
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #0e1117;
            color: #f0f2f6;
        }
        section[data-testid="stSidebar"] {
            background-color: #161a23;
            border-right: 1px solid #2a2f3a;
        }
        .mm-header {
            display: flex;
            align-items: center;
            gap: 14px;
            padding: 10px 0 20px 0;
            border-bottom: 1px solid #2a2f3a;
            margin-bottom: 20px;
        }
        .mm-header h1 {
            font-size: 1.6rem;
            margin: 0;
            color: #ffffff;
        }
        div.stButton > button {
            border-radius: 8px;
            border: 1px solid #3a3f4b;
            background-color: #1c2029;
            color: #f0f2f6;
        }
        div.stButton > button:hover {
            border-color: #6c63ff;
            color: #6c63ff;
        }
        .mm-card {
            background-color: #161a23;
            border: 1px solid #2a2f3a;
            border-radius: 12px;
            padding: 18px;
            margin-bottom: 16px;
        }
        .mm-badge-approve {color:#22c55e; font-weight:600;}
        .mm-badge-edit {color:#eab308; font-weight:600;}
        .mm-badge-reject {color:#ef4444; font-weight:600;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(subtitle: str = "AI Multi-Agent Social Media Automation"):
    logo_path = get_active_logo_path()
    cols = st.columns([1, 6])
    with cols[0]:
        if logo_path:
            st.image(str(logo_path), width=64)
    with cols[1]:
        st.markdown(
            f"<div class='mm-header'><h1>{APP_NAME}</h1></div>",
            unsafe_allow_html=True,
        )
    st.caption(subtitle)


def render_sidebar_logo():
    logo_path = get_active_logo_path()
    if logo_path:
        st.sidebar.image(str(logo_path), width=140)
    st.sidebar.markdown(f"### {APP_NAME}")


def render_white_label_uploader():
    """White-labeling control: lets a manager upload/replace the client logo."""
    st.subheader("🎨 White-Labeling")
    st.write(
        "Upload your organization's logo to replace the default Media Manager "
        "branding across the app for your team."
    )
    uploaded = st.file_uploader(
        "Upload client logo (PNG, recommended square, max 2MB)",
        type=["png"],
        key="client_logo_uploader",
    )
    if uploaded is not None:
        if uploaded.size > 2 * 1024 * 1024:
            st.error("File too large. Please upload a PNG under 2MB.")
            return
        ASSETS_DIR.mkdir(parents=True, exist_ok=True)
        image = Image.open(uploaded).convert("RGBA")
        image.save(CLIENT_LOGO_PATH, format="PNG")
        st.success("Client logo saved. Reload the app to see it everywhere.")
        st.rerun()

    if CLIENT_LOGO_PATH.exists():
        st.write("Current client logo:")
        st.image(str(CLIENT_LOGO_PATH), width=120)
        if st.button("Remove client logo (restore default branding)"):
            os.remove(CLIENT_LOGO_PATH)
            st.success("Client logo removed.")
            st.rerun()
