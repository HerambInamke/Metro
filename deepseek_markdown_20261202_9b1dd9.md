# TRD: The Ghost Conductor

## Technical Stack
- **Frontend:** Next.js / React (hosted on Cloud Run)
- **Backend:** Python FastAPI (hosted on Cloud Run)
- **AI Model:** `gemini-1.5-flash` (for speed and multimodal support)
- **Deployment:** Google Cloud Run (Dockerized)

## Core Technical Challenges
1. **Audio Processing:** We don't need speech-to-text. We need *acoustic analysis*. The prompt must instruct Gemini to act as an audio engineer, looking for decibel spikes, rhythmic anomalies, and crowd tone.
2. **Privacy:** The image analysis must be explicitly prompted to *ignore* faces and focus on the density of the crowd, the floor, and the structural environment.
3. **Latency:** Processing audio and image simultaneously takes a few seconds. We use `gemini-1.5-flash` for the fastest possible time-to-report.

## API Limits
- Max audio length per request: 15 seconds.
- Max image size: 1MB.
- We must ensure the Cloud Run instance has the correct IAM permissions and API keys injected as environment variables.