import base64
from fastapi.testclient import TestClient
import main

client = TestClient(main.app)
b = lambda data: base64.b64encode(data).decode()
calls = []
main.ask_gemini = lambda prompt, *a: calls.append(prompt) or main.Report(
    crowd_stress_index=8, audio_anomaly="PA inaudible", visual_anomaly="Normal", operational_verdict="Send staff.")

def post(**kw):
    body = {"audio_base64": b(b"RIFF"), "image_base64": b(b"\xff\xd8"), "station_from": "Civil Court", "station_to": "Maan", "coach_number": 4}
    return client.post("/api/analyze-telemetry", json={**body, **kw})

def test_ok():
    r = post()
    assert r.status_code == 200 and r.json()["crowd_stress_index"] == 8
    assert "Civil Court to Maan, coach 4" in calls[-1]

def test_bad_base64():
    assert post(audio_base64="not base64!").status_code == 400

def test_empty():
    assert post(image_base64="").status_code == 400

def test_image_too_big():
    assert post(image_base64=b(b"x" * (main.MAX_IMAGE_BYTES + 1))).status_code == 413

def test_bad_mime():
    assert post(audio_mime="text/html").status_code == 400

def test_index():
    assert "Start Silent Ride" in client.get("/").text
