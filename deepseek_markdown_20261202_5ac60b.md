# 2-Hour Build Plan (On the Train)

**Hour 1: The Engine**
- 0:00 - 0:15: Initialize FastAPI app. Write the `/api/analyze-telemetry` endpoint.
- 0:15 - 0:45: Integrate the Google GenAI Python SDK. Write the multimodal prompt. Test it locally with pre-recorded audio and images.
- 0:45 - 1:00: Dockerize the backend. Push to Google Artifact Registry. Deploy to Cloud Run.

**Hour 2: The Interface**
- 1:00 - 1:30: Build the React frontend (or use a simple HTML/JS page served by FastAPI to save time). Create the UI for the "Ghost Report" and the audio capture logic.
- 1:30 - 1:45: Connect the frontend to the live Cloud Run backend URL. Fix CORS issues (allow all origins!).
- 1:45 - 2:00: Run the final test. Record the demo video on the train. Submit the URL.