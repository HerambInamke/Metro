# The Ghost Conductor

Zero-hardware multimodal telemetry for the Pune Metro. Commuters opt in, and their phone becomes a passive sensor: 15 seconds of raw coach audio plus one aisle photo go to Gemini in a single multimodal request. Gemini reasons across both and returns a coach health report (crowd stress, audio anomaly, visual anomaly, operational verdict) for Metro operations teams.

Built for **Build with Gemini: Pune Metro Edition** (GDG Pune), Urban Mobility track. The Kaggle writeup is in [`kaggle-writeup.md`](kaggle-writeup.md).

## How it works

```
Phone browser ── 15s WAV + 1 JPEG (base64) ──> FastAPI on Cloud Run ──> Gemini (audio + image, one call)
      ▲                                                                       │
      └──────────── Ghost Conductor Report (structured JSON) <────────────────┘
```

- `main.py`: API (`POST /api/analyze-telemetry`, `GET /healthz`) and static page serving.
- `index.html`, `app.js`: dashboard. Live capture (mic + rear camera), or **demo mode** with recorded clips.
- Privacy: audio is analysed acoustically, never transcribed; the prompt forbids identifying people; nothing is stored server-side.

## Run locally

```bash
pip install -r requirements.txt
export GEMINI_API_KEY=your-key        # Windows: set GEMINI_API_KEY=your-key
python -m uvicorn main:app --reload
```

Open http://localhost:8000. Live capture works on `localhost` or HTTPS; use demo mode (WAV/MP3/OGG/FLAC/AAC/AIFF + a photo) to test without a train.

## Deploy to Cloud Run

```bash
gcloud run deploy ghost-conductor --source . --region asia-south1 \
  --allow-unauthenticated --max-instances 2 \
  --set-env-vars GEMINI_API_KEY=your-key
```

For production, keep the key in Secret Manager (`--set-secrets GEMINI_API_KEY=gemini-key:latest`) instead of a plain env var.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | (required) | Gemini API key |
| `GEMINI_MODEL` | `gemini-flash-latest` | Model id |
| `RATE_LIMIT_PER_MIN` | `20` | Max Gemini calls per minute per instance |

## Security

- Strict CSP (no inline scripts), `frame-ancestors 'none'`, camera/mic limited to this origin, HSTS, `nosniff`.
- Request body capped at 4.5 MB; audio ≤ 2 MB, image ≤ 1 MB; audio/image formats allow-listed.
- Station text length-limited and marked as data in the prompt.
- Global per-instance rate limit; with `--max-instances` this caps Gemini spend. It is not per-user: add auth before a public launch.
- Gemini errors are logged server-side and never returned to the client. API docs endpoints are disabled.
- Container runs as a non-root user with pinned dependencies.

## Tests

```bash
pip install pytest httpx
python -m pytest -q
```
