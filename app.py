import os
import tempfile
from pathlib import Path
import gdown
import streamlit as st
from evaluator import evaluate_class_video

ALLOWED_EXTENSIONS = ["mp4", "mov", "m4v", "webm", "mkv", "avi", "mp3", "wav", "m4a"]

st.set_page_config(page_title="8x8 Class Quality Assessor", page_icon="🎓", layout="wide")
st.title("🎓 8x8 Online Class Quality Assessor")
st.caption("Multimodal evaluation across Transcript, Audio, Video, and Screen Signals powered by Google Gemini.")

def _secret(name: str) -> str | None:
    """Read a key from .streamlit/secrets.toml, ignoring it if the file is absent."""
    try:
        return st.secrets.get(name)
    except Exception:
        return None


# Sidebar Settings
api_key = (
    os.getenv("GEMINI_API_KEY")
    or _secret("GEMINI_API_KEY")
    or st.sidebar.text_input("Gemini API Key", type="password")
)
model_name = st.sidebar.selectbox(
    "Gemini Model", ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.1-pro-preview"], index=0
)
st.sidebar.info("Privacy: Uploaded recordings are processed ephemerally and deleted immediately after analysis.")

# Primary Recording Input
input_mode = st.radio("Recording Source:", ["Upload File", "Google Drive Link"], horizontal=True)
uploaded_video = None
drive_link = ""

if input_mode == "Upload File":
    uploaded_video = st.file_uploader("Upload class recording", type=ALLOWED_EXTENSIONS)
else:
    drive_link = st.text_input("Paste shareable Google Drive video link:")

# Optional Transcript Helper
uploaded_vtt = st.file_uploader(
    "Optional: Upload .vtt subtitle file (for extra dialogue accuracy; vocal tone & visuals are analyzed directly from the video)",
    type=["vtt"],
)

if st.button("Assess Class Quality", type="primary"):
    if not api_key:
        st.error("Please enter your Gemini API key in the sidebar or set GEMINI_API_KEY in Streamlit Secrets.")
        st.stop()

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        media_path = tmp_path / "recording.mp4"

        try:
            with st.spinner("1/2 Loading class recording..."):
                if input_mode == "Upload File" and uploaded_video:
                    suffix = Path(uploaded_video.name).suffix or ".mp4"
                    media_path = tmp_path / f"recording{suffix}"
                    media_path.write_bytes(uploaded_video.read())
                elif input_mode == "Google Drive Link" and drive_link:
                    gdown.download(drive_link, str(media_path), quiet=True, fuzzy=True)
                else:
                    st.warning("Please upload a recording file or enter a valid Google Drive link.")
                    st.stop()

                if not media_path.exists() or media_path.stat().st_size == 0:
                    st.error("Failed to load recording. Ensure the Google Drive link is set to 'Anyone with the link'.")
                    st.stop()

            vtt_content = (
                uploaded_vtt.read().decode("utf-8", errors="ignore") if uploaded_vtt else None
            )

            with st.spinner(f"2/2 Analyzing vocal tone, dialogue, camera cues, and screen signals with {model_name}..."):
                result = evaluate_class_video(
                    media_path=media_path,
                    api_key=api_key,
                    model_name=model_name,
                    vtt_text=vtt_content,
                )

            # Display Overall Rating
            badge_colors = {"Excellent": "green", "Good": "blue", "Average": "orange", "Poor": "red"}
            st.markdown(f"## Overall Rating: :{badge_colors[result.overall_rating]}[{result.overall_rating}]")
            st.info(result.summary)

            # Display 4-Signal Scorecards
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("📝 Transcript", f"{result.transcript_score}/10")
            c2.metric("🔊 Audio", f"{result.audio_score}/10")
            c3.metric("📹 Video", f"{result.video_score}/10")
            c4.metric("🖥️ Screen-Signals", f"{result.screen_score}/10")

            st.divider()

            col_left, col_right = st.columns(2)
            with col_left:
                st.subheader("✅ Key Strengths")
                for item in result.strengths:
                    st.markdown(f"- **[{item.timestamp}] {item.signal}:** {item.finding}")

            with col_right:
                st.subheader("🔧 Areas for Improvement")
                for item in result.improvements:
                    st.markdown(f"- **[{item.timestamp}] {item.signal}:** {item.finding}")

        except Exception as e:
            st.error(f"Assessment failed: {e}")
