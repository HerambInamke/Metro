const $ = id => document.getElementById(id);
const SECONDS = 15, RATE = 16000;
const status = msg => $('status').textContent = msg;
const b64 = buf => { let s = ''; const b = new Uint8Array(buf); for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode(...b.subarray(i, i + 0x8000)); return btoa(s); };

function wav(samples, rate) {
  const v = new DataView(new ArrayBuffer(44 + samples.length * 2)), w = (o, s) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  w(0, 'RIFF'); v.setUint32(4, 36 + samples.length * 2, true); w(8, 'WAVEfmt '); v.setUint32(16, 16, true);
  v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, rate, true); v.setUint32(28, rate * 2, true);
  v.setUint16(32, 2, true); v.setUint16(34, 16, true); w(36, 'data'); v.setUint32(40, samples.length * 2, true);
  samples.forEach((x, i) => v.setInt16(44 + i * 2, Math.max(-1, Math.min(1, x)) * 0x7fff, true));
  return v.buffer;
}

// Downscale to 640px wide JPEG so the frame stays under the backend's 1MB limit.
function jpeg(source, w, h) {
  const c = document.createElement('canvas'), s = Math.min(1, 640 / w);
  c.width = w * s; c.height = h * s; c.getContext('2d').drawImage(source, 0, 0, c.width, c.height);
  return c.toDataURL('image/jpeg', 0.7).split(',')[1];
}

function drawWave(analyser) {
  const cv = $('wave'), g = cv.getContext('2d'), d = new Uint8Array(analyser.fftSize);
  cv.style.display = 'block';
  (function loop() {
    if (cv.style.display === 'none') return;
    analyser.getByteTimeDomainData(d); cv.width = cv.clientWidth; cv.height = 48;
    g.strokeStyle = '#8ab4f8'; g.beginPath();
    d.forEach((y, i) => g[i ? 'lineTo' : 'moveTo'](i / d.length * cv.width, y / 255 * 48)); g.stroke();
    requestAnimationFrame(loop);
  })();
}

async function liveCapture() {
  if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia)
    throw new Error('Live capture needs HTTPS (or localhost). Use the Cloud Run URL, or demo mode.');
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true, video: { facingMode: 'environment' } });
  const ctx = new AudioContext({ sampleRate: RATE }), src = ctx.createMediaStreamSource(stream);
  // shortcut: ScriptProcessorNode is deprecated but universally supported; move to AudioWorklet if it is ever removed.
  const proc = ctx.createScriptProcessor(4096, 1, 1), chunks = [], analyser = ctx.createAnalyser();
  proc.onaudioprocess = e => chunks.push(new Float32Array(e.inputBuffer.getChannelData(0)));
  src.connect(analyser); src.connect(proc); proc.connect(ctx.destination); drawWave(analyser);
  const cam = $('cam'); cam.srcObject = stream; await cam.play();
  for (let t = SECONDS; t > 0; t--) { status(`Listening… ${t}s (point the camera at the aisle floor)`); await new Promise(r => setTimeout(r, 1000)); }
  const image = jpeg(cam, cam.videoWidth, cam.videoHeight);
  stream.getTracks().forEach(t => t.stop()); proc.disconnect(); await ctx.close();
  const all = new Float32Array(chunks.reduce((n, c) => n + c.length, 0)); let o = 0; chunks.forEach(c => { all.set(c, o); o += c.length; });
  return { audio_base64: b64(wav(all, RATE)), audio_mime: 'audio/wav', image_base64: image, image_mime: 'image/jpeg' };
}

async function fileCapture(af, imf) {
  const img = await createImageBitmap(imf);
  return { audio_base64: b64(await af.arrayBuffer()), audio_mime: af.type || 'audio/wav',
           image_base64: jpeg(img, img.width, img.height), image_mime: 'image/jpeg' };
}

$('go').onclick = async () => {
  const af = $('audioFile').files[0], imf = $('imageFile').files[0];
  $('go').disabled = true; $('report').hidden = true;
  try {
    if (!!af !== !!imf) throw new Error('Demo mode needs both an audio clip and a photo.');
    const media = af ? await fileCapture(af, imf) : await liveCapture();
    $('wave').style.display = 'none'; status('Gemini is listening and looking…');
    const body = { station_from: $('from').value, station_to: $('to').value, coach_number: +$('coach').value || null, ...media };
    const res = await fetch('/api/analyze-telemetry', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal: AbortSignal.timeout(90000) });
    const r = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(Array.isArray(r.detail) ? r.detail.map(d => d.msg).join('; ') : r.detail || `Server error ${res.status}`);
    $('stress').textContent = r.crowd_stress_index;
    $('stress').style.color = r.crowd_stress_index >= 7 ? 'var(--bad)' : r.crowd_stress_index >= 4 ? 'var(--warn)' : 'var(--ok)';
    $('audio').textContent = r.audio_anomaly; $('visual').textContent = r.visual_anomaly; $('verdict').textContent = r.operational_verdict;
    $('report').hidden = false; status('');
    const h = $('history'); if (h.firstElementChild?.textContent === 'No readings yet.') h.innerHTML = '';
    const li = document.createElement('li');
    li.textContent = `${new Date().toLocaleTimeString()} · ${body.station_from} → ${body.station_to} · Coach ${body.coach_number ?? '?'} · Stress ${r.crowd_stress_index}/10`;
    h.prepend(li);
  } catch (e) {
    $('wave').style.display = 'none';
    status('Error: ' + (e.name === 'TimeoutError' ? 'the analysis took too long, try again.' : e.name === 'NotAllowedError' ? 'mic/camera permission was denied.' : e.message));
  } finally { $('go').disabled = false; }
};
