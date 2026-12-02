# How It Works

The Ghost Conductor relies on Gemini's ability to process **interleaved multimodal inputs**. 

1. **The Audio:** The app records 15 seconds of raw PCM audio. We don't transcribe it (which would lose the acoustic context). We send the raw audio file directly to Gemini.
2. **The Image:** We grab a single frame of the train aisle.
3. **Cross-Modal Reasoning:** This is where the magic happens. Gemini looks at the image, sees a dense crowd, and listens to the audio. It realizes the decibel level is high, but the PA announcement is barely a whisper. It infers: *"This coach is loud, and the announcement system is ineffective."*
4. **Agentic Output:** Gemini acts as an agent, generating a formatted operational verdict without human intervention.