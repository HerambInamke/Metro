# The Ghost Conductor

### Every passenger's phone already rides the Pune Metro. What if each one could tell the control room how the coach feels?

**Track:** Urban Mobility (Crowd insights)

**Try it:** [Live app on Cloud Run](https://YOUR-CLOUD-RUN-URL) · **Code:** [GitHub repository](https://github.com/YOUR-USERNAME/YOUR-REPO)

---

## The idea in one line

Most commuter apps serve the passenger. This one turns that around: the passenger helps the Metro. A rider opts in, taps one button, and their phone listens and looks for 15 seconds. Gemini then tells operations staff what that coach is like right now.

## Why we built it

Ride Pune Metro at 9 a.m. and you'll notice a few things no CCTV feed records. The announcement is lost under the crowd noise, so nobody hears which side the doors open. The aisle is packed so tight that people can't get off at their stop. On one stretch, something under the coach makes a scraping noise.

Right now Pune Metro finds out about these things in three ways:

- **CCTV.** It shows the coach but can't hear it, and someone has to be watching the screen.
- **Manual inspections.** These are thorough but infrequent, and they cost staff hours.
- **Complaints.** These arrive late, describe things loosely, and only come from people annoyed enough to write in.

All three react after the fact. None of them measures what the rider actually goes through.

Meanwhile every coach already holds hundreds of microphones and cameras in people's pockets. The Ghost Conductor puts that existing hardware to use without installing a single new sensor.

## What it does

1. A rider opens the app, enters their segment (for example **Civil Court → Maan, Coach 4**) and taps **Start Silent Ride**.
2. For 15 seconds the phone records ambient audio while a live waveform shows it's listening. At the end it grabs one frame of the aisle and floor from the rear camera.
3. Both go to Gemini in **one multimodal request**.
4. A few seconds later the app shows a coach health report:
   - **Crowd stress index** (1 to 10, coloured green, amber or red)
   - **Audio anomaly**, e.g. "PA announcement barely audible over crowd noise"
   - **Visual anomaly**, e.g. "aisle fully occupied, standing passengers blocking door zone"
   - **Operational verdict**, one sentence written for Metro staff
5. Each reading is added to a running **route history** so you can watch conditions change from segment to segment.

There's also a **demo mode** that takes a recorded clip and an aisle photo instead of live capture, so judges can try it from a laptop without riding the Metro.

## Why Gemini, and why multimodal really matters here

You could build a weaker version with two separate models: one to count heads in a photo, one to measure decibels. You'd end up with two numbers and no understanding.

What makes this project work is that Gemini reasons **across** sound and image together. Look at this case:

> The image shows a crowded aisle. The audio has heavy crowd chatter. A PA chime is there but the words are swamped.
>
> **Verdict:** "Announcements are not reaching passengers in Coach 4; consider louder in-coach PA or a platform-side reminder at Maan."

Neither input supports that finding alone. A crowded photo is just a crowded photo, and a loud clip is just a loud clip. The insight only shows up when you combine them, and that's exactly what a single multimodal prompt allows.

Two design choices matter:

- **We never transcribe the audio.** Speech-to-text throws away everything that isn't words. We pass the raw waveform so Gemini can act as an audio engineer and pick up rumble, rhythmic knocking, scraping, crowd tone, and whether an announcement is audible at all.
- **We ask for structured output.** Gemini returns JSON that matches a fixed schema, so results go straight into a dashboard without fragile text parsing.

## How we built it

The stack is small on purpose. The less there is, the less can break during a live demo.

| Layer | What we used |
|---|---|
| Model | Gemini Flash through the `google-genai` SDK, with the model set by an env var so it can be swapped without a redeploy |
| Backend | Python + FastAPI, one endpoint: `POST /api/analyze-telemetry` |
| Frontend | One `index.html` with plain JavaScript, Web Audio API and `getUserMedia`, no framework or build step |
| Hosting | Docker container on **Google Cloud Run** |
| Tests | `pytest` suite covering input validation and error paths |

**On the phone:**
- Audio is captured at 16 kHz mono and packed into a WAV file in the browser. 15 seconds comes to roughly 480 KB.
- The camera frame is downscaled to 640 px and compressed as JPEG so it stays well under the upload limit even on a weak 4G connection between stations.

**On the server:**
- Every upload is validated before Gemini sees it: correct base64, non-empty, a real `audio/*` or `image/*` type, and capped at 2 MB for audio and 1 MB for images. Bad input gets a clear 400 or 413 instead of a crash.
- Station and coach details are added to the prompt so the verdict can name the exact location.
- The response is enforced with a Pydantic schema (`crowd_stress_index` must be an integer from 1 to 10), passed to Gemini as `response_schema` and checked again on the way back.
- If Gemini fails, for example because of a bad key or a timeout, the app returns a readable 502 that appears in the UI instead of a blank 500.

## Privacy is built in, not added later

Asking people to point their phone around a train only works if they trust it. So:

- **Opt-in only.** Nothing records until the rider taps the button, and the browser's own permission prompt appears first.
- **No faces.** The prompt explicitly tells Gemini to look at the aisle and floor, **not to identify or describe individuals**, and riders are told to point the camera at the floor.
- **No speech is transcribed.** We want the sound of the coach, not anyone's conversation.
- **One frame, not video.** We collect only what the analysis needs.

## Why it matters

**For Metro operations,** feedback on coach conditions arrives continuously from the people inside the coaches, not weeks later through a complaint form. A cluster of high stress scores on one segment at 9 a.m. shows where to add a train. A repeated "rhythmic knocking" note on the same stretch of track is an early hint for maintenance. A coach where the PA keeps getting flagged as inaudible is a concrete, fixable problem.

**For riders,** the things that wear them down every day, like crushing crowds, missed announcements and odd noises, finally get counted, without anyone writing a complaint.

**For the city,** it costs no hardware and no installation, and it scales automatically: more riders means more coverage. The same approach would work for PMPML buses or any other transit system in India.

## What's next

This build is a working proof of concept. We're upfront about what it doesn't do yet:

- **A shared authority dashboard.** Route history currently stays on the rider's own device. The next step is storing readings centrally (e.g. Firestore) and showing a line-wide heatmap of coaches and segments over time.
- **Automatic location.** Detect the station from GPS or timing instead of asking the rider to type it.
- **Trend alerts.** Flag a segment when several independent riders report the same anomaly, which filters out one-off noise.
- **Background mode.** Let riders contribute passively during the whole trip, with a clear on/off switch.

## Try it yourself

1. Open the [live app](https://YOUR-CLOUD-RUN-URL) on your phone.
2. Enter a segment and coach number and tap **Start Silent Ride**. Allow mic and camera.
3. Point the camera at the floor or aisle and wait 15 seconds.
4. Read your coach's health report.

On a laptop, open **Demo mode**, upload any audio clip and a photo of a crowded space, and press the same button.

---

*The Ghost Conductor: no new hardware, just the phones already on board.*
