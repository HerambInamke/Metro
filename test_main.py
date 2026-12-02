import base64

import pytest
from fastapi.testclient import TestClient
from google.genai import types

import main

client = TestClient(main.app)
b = lambda data: base64.b64encode(data).decode()
calls = []
REPORT = main.Report(crowd_stress_index=8, audio_anomaly="PA inaudible", visual_anomaly="Normal",
                     operational_verdict="Send staff.")


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setattr(main, "ask_gemini", lambda prompt, *a: calls.append((prompt, *a)) or REPORT)
    main._hits.clear()


def post(**kw):
    body = {"audio_base64": b(b"RIFF"), "image_base64": b(b"\xff\xd8"), "station_from": "Civil Court",
            "station_to": "Maan", "coach_number": 4}
    return client.post("/api/analyze-telemetry", json={**body, **kw})


def test_ok():
    r = post(audio_mime="audio/mpeg")
    assert r.status_code == 200 and r.json()["crowd_stress_index"] == 8
    prompt, _, audio_mime, _, _ = calls[-1]
    assert "Civil Court to Maan, coach 4" in prompt and audio_mime == "audio/mp3"


@pytest.mark.parametrize("kw,code", [
    ({"audio_base64": "not base64!"}, 400),
    ({"image_base64": ""}, 400),
    ({"image_base64": b(b"x" * (main.MAX_IMAGE_BYTES + 1))}, 413),
    ({"audio_base64": b(b"x" * (main.MAX_AUDIO_BYTES + 1))}, 413),
    ({"audio_mime": "audio/x-made-up"}, 415),
    ({"image_mime": "image/svg+xml"}, 415),
    ({"station_from": "x" * 61}, 422),
    ({"coach_number": 99}, 422),
])
def test_rejects_bad_input(kw, code):
    assert post(**kw).status_code == code


def test_body_cap():
    r = client.post("/api/analyze-telemetry", content=b"x", headers={"content-length": str(main.MAX_BODY_BYTES + 1)})
    assert r.status_code == 413
    bad = client.post("/api/analyze-telemetry", content=b"x", headers={"content-length": "abc"})
    assert bad.status_code == 413


def test_missing_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    assert post().status_code == 503
    assert client.get("/healthz").json() == {"ok": True, "gemini_configured": False}


def test_rate_limit(monkeypatch):
    monkeypatch.setattr(main, "RATE_LIMIT_PER_MIN", 2)
    assert [post().status_code for _ in range(3)] == [200, 200, 429]


def test_gemini_error_not_leaked(monkeypatch):
    def boom(*a):
        raise RuntimeError("secret internal detail")
    monkeypatch.setattr(main, "ask_gemini", boom)
    r = post()
    assert r.status_code == 502 and "secret" not in r.text


def test_pages_and_headers():
    r = client.get("/")
    assert "Start Silent Ride" in r.text and '<script src="/app.js">' in r.text
    assert "script-src 'self'" in r.headers["content-security-policy"]
    assert r.headers["x-content-type-options"] == "nosniff"
    js = client.get("/app.js")
    assert js.status_code == 200 and js.headers["content-type"].startswith("text/javascript")
    assert client.get("/docs").status_code == 404


def test_gemini_request_shape():
    # Builds the real SDK request objects offline, so an SDK signature change fails here, not in prod.
    cfg = types.GenerateContentConfig(response_mime_type="application/json", response_schema=main.Report)
    part = types.Part.from_bytes(data=b"RIFF", mime_type="audio/wav")
    assert cfg.response_schema is main.Report and part.inline_data.mime_type == "audio/wav"
    assert main.Report.model_validate_json(REPORT.model_dump_json()) == REPORT
    assert types.HttpOptions(api_version="v1beta", timeout=main.GEMINI_TIMEOUT_MS).timeout == 60_000
