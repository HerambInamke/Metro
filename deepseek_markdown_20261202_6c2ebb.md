# API Architecture

## POST `/api/analyze-telemetry`
Receives the audio and image from the client, sends it to Gemini, and returns the parsed JSON.

**Request:**
```json
{
  "station_from": "Civil Court",
  "station_to": "Maan",
  "coach_number": 4,
  "audio_base64": "...",
  "image_base64": "..."
}