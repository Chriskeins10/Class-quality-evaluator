import time
from pathlib import Path
from google import genai
from google.genai import types
from prompts import RUBRIC_PROMPT
from schemas import ClassAssessment


def evaluate_class_video(
    media_path: Path,
    api_key: str,
    model_name: str = "gemini-3.5-flash-lite",
    vtt_text: str | None = None,
) -> ClassAssessment:
    """Upload recording to Gemini, run multimodal evaluation, and purge remote file immediately."""
    client = genai.Client(api_key=api_key)
    uploaded_asset = None

    try:
        uploaded_asset = client.files.upload(file=str(media_path))

        while uploaded_asset.state.name == "PROCESSING":
            time.sleep(3)
            uploaded_asset = client.files.get(name=uploaded_asset.name)

        if uploaded_asset.state.name == "FAILED":
            raise RuntimeError("Gemini failed to process the uploaded video file.")

        contents: list[object] = [uploaded_asset, RUBRIC_PROMPT]
        if vtt_text:
            contents.append(
                "Optional Reference Subtitle Transcript (.vtt) to assist with spoken dialogue accuracy "
                "(rely on the video audio track for vocal tone, pacing, and energy):\n"
                f"{vtt_text[:30000]}"
            )

        response = client.models.generate_content(
            model=model_name,
            contents=contents,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ClassAssessment,
                temperature=0.2,
            ),
        )
        return ClassAssessment.model_validate_json(response.text)

    finally:
        # Strict child-privacy cleanup: immediately delete the file from Gemini servers
        if uploaded_asset is not None:
            try:
                client.files.delete(name=uploaded_asset.name)
            except Exception:
                pass
