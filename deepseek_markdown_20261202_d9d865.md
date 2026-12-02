# PRD: The Ghost Conductor

## Target User
**Primary:** Pune Metro Operations & Safety Directors (Metro Bhavan).
**Secondary (Sensor):** Daily commuters on the Pink Line.

## User Stories
- As a Metro Operator, I want to know which coaches are experiencing high crowd stress without relying on manual radio reports.
- As a Metro Operator, I want to identify track sections with abnormal acoustic signatures (e.g., scraping, flat spots) before they cause damage.
- As a Commuter, I want my commute to passively contribute to city infrastructure without invading my privacy (no faces recorded).

## MVP Features (For Hackathon)
1. **Passive Audio Recording:** A 15-second ambient audio capture (no voices, just soundscape).
2. **Visual Snapshot:** A single photo of the coach floor/aisle (no faces) to judge crowd density.
3. **The Multimodal API Call:** Sending the audio + image to Gemini.
4. **The Ghost Report Dashboard:** A clean, Google-style UI showing the "Health" of the coach (Stress Index, Audio Anomaly, Maintenance Alert).

## Out of Scope (For Now)
- Real-time live streaming to the cloud (we simulate this by uploading batches).
- Face recognition or identity tracking.