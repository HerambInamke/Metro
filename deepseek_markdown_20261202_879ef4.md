# System Architecture

[User Phone / Browser]
  │
  ├──> Captures 15s Audio (Base64)
  ├──> Captures 1 Frame (JPEG)
  │
  ▼
[FastAPI Backend - Cloud Run]
  │
  ├──> Formats prompt with multimodal payload
  ├──> Calls Gemini 1.5 Flash API
  │
  ▼
[Gemini Multimodal Engine]
  │
  ├──> Analyzes audio (Rhythm, volume, stress)
  ├──> Analyzes image (Density, aisle obstruction)
  │
  ▼
[Structured JSON Output] (Returned to Backend)
  │
  ▼
[React Frontend Dashboard]
  ├──> Renders the "Ghost Conductor Report"
  └──> Shows Stress Index, Audio Anomaly Warnings, and Maintenance Flags.