import base64
import binascii
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# Model id changes over time; set GEMINI_MODEL to the one you deploy with.
MODEL = os.environ.get("GEMINI_MODEL", "gemini-flash-latest")
MAX_IMAGE_BYTES = 1_000_000  # TRD: max image 1MB
MAX_AUDIO_BYTES = 2_000_000  # ~15s of 16kHz mono WAV is ~480KB; headroom for uploaded clips

PROMPT = """You are the Ghost Conductor, an AI operational monitor for the Pune Metro.
You are receiving an ambient audio snippet and a visual frame from a moving train coach ({where}).

Analyze the relationship between the sound and the visual.
1. Audio: act as an audio engineer, not a transcriber. Assess the ambient noise level (crowd chatter, train rumble). Note any missing expected sounds (e.g., PA announcements) or abnormal sounds (scraping, rhythmic knocking).
2. Vision: assess crowd density (focus on the aisle and floor, DO NOT identify or describe individuals). Look for obstructions.
3. Combine both: state conclusions that only follow from the two together (e.g., dense crowd + loud coach + faint PA = announcements are not reaching passengers).

operational_verdict is one sentence for Metro staff."""


class Report(BaseModel):
    crowd_stress_index: int = Field(ge=1, le=10)
    audio_anomaly: str
    visual_anomaly: str
    operational_verdict: str


class Telemetry(BaseModel):
    station_from: str = ""
    station_to: str = ""
    coach_number: int | None = None
    audio_base64: str
    image_base64: str
    audio_mime: str = "audio/wav"
    image_mime: str = "image/jpeg"


def decode(b64: str, limit: int, name: str) -> bytes:
    try:
        data = base64.b64decode(b64, validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(400, f"{name} is not valid base64")
    if not data:
        raise HTTPException(400, f"{name} is empty")
    if len(data) > limit:
        raise HTTPException(413, f"{name} exceeds {limit} bytes")
    return data


def ask_gemini(prompt: str, audio: bytes, audio_mime: str, image: bytes, image_mime: str) -> Report:
    client = genai.Client()  # reads GEMINI_API_KEY
    resp = client.models.generate_content(
        model=MODEL,
        contents=[
            prompt,
            types.Part.from_bytes(data=audio, mime_type=audio_mime),
            types.Part.from_bytes(data=image, mime_type=image_mime),
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json", response_schema=Report
        ),
    )
    return Report.model_validate_json(resp.text)


app = FastAPI(title="The Ghost Conductor")


@app.post("/api/analyze-telemetry", response_model=Report)
def analyze(t: Telemetry) -> Report:
    if not t.audio_mime.startswith("audio/") or not t.image_mime.startswith("image/"):
        raise HTTPException(400, "unsupported media type")
    audio = decode(t.audio_base64, MAX_AUDIO_BYTES, "audio")
    image = decode(t.image_base64, MAX_IMAGE_BYTES, "image")
    where = ", ".join(
        p for p in [
            f"{t.station_from} to {t.station_to}" if t.station_from and t.station_to else "",
            f"coach {t.coach_number}" if t.coach_number else "",
        ] if p
    ) or "location unknown"
    try:
        return ask_gemini(PROMPT.format(where=where), audio, t.audio_mime, image, t.image_mime)
    except HTTPException:
        raise
    except Exception as e:  # surface Gemini/key errors to the dashboard instead of a bare 500
        raise HTTPException(502, f"Gemini call failed: {e}")


@app.get("/")
def index():
    return FileResponse(Path(__file__).parent / "index.html")
