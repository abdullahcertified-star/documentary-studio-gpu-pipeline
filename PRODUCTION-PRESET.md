# Studio Production Preset — RANAsVFX Documentary Default

> Use this exact preset for every new documentary video.

## 1. Script & Language
- **Language:** Simple, everyday conversational **Roman Urdu** (Pakistani spoken style — NO difficult/heavy Persian or Arabic words).
- **Length:** ~10–13 minutes (`~1,500–2,000` Roman Urdu words), structured into **8–9 chapters** for camera worlds.
- **Files:** `script.md` (with chapter headers) + `script_spoken_roman_urdu.txt` (pure spoken text, numbers/dates spelled as spoken).

## 2. Voiceover Preset (Google AI Studio)
- **Tool:** `https://aistudio.google.com/generate-speech`
- **Voice:** **Male**, warm, soothing, rhythmic documentary storytelling voice (e.g., `Sadaltager`, `Charon`, `Enceladus`, or `Algieba`).
- **Style Prompt (copy-paste):**
  ```text
  Warm, soothing, rhythmic male documentary storytelling voice with natural emotions, gentle suspense, subtle pauses, and clear Pakistani Urdu pronunciation in a calm engaging tone that is pleasant to listen to.
  ```
- **Audio Rules:** **No background music** under voice. Export `.wav` or `.mp3`.

## 3. Visuals & Image Prompts
- **Count:** **50–60 widescreen `16:9` images** (~10–14s avg per scene — **do NOT leave Chapters 8 & 9 sparse!**).
- **Topic-Specific Visuals:** Always include authentic **brand/subject-specific hero images** (e.g., real studio gates, signage, logo walls, badges, landmarks) so the topic is unmistakable on screen.
- **Prompt Delivery:** Batches of **10 pics per prompt** (`5–6` copy-paste blocks).
- **Intro, Time-Jump Cards & Outro (NO Blender):** Use the **Sarajevo-1914 minimalist animated format** directly inside **ModernGL + `h264_amf`** — bare dark charcoal-sepia desk, typed uppercase Courier Prime kicker, huge rolling serif year/title, crisp crimson-red dot, outward-growing hairline rules. **NO `CASE FILE · RANAsVFX ARCHIVES` or channel branding** on Intros or Outros.
- **Look:** Authentic era-matched archival photography, 35mm film grain, faded Kodachrome/press-photo realism, natural light, **no text, no watermark, no modern objects**.
- **On-Screen Elements:** Tilted cream-border prints, push-pins, drop shadows, GPU `GL_LINE_STRIP` red strings behind prints, redaction-tape typewriter labels, chapter badges (`CH 01`–`CH 09`), lower-third explanations, cold-open rolling Date Card, historical maps (viewport-clipped), cream-backed double-border rubber stamps, red-pen circles/arrows, strikethrough myth reveals, centered rolling stat cards.

## 4. Voice Sync — Mandatory Option 2 (`faster-whisper`)
- **Always use Option 2 from the very first render** (never estimate globally by character count across a long TTS file!).
  1. Transcribe the voiceover WAV with **`faster-whisper`** (`base`, CPU `int8`, `language="ur"`, `task="translate"`, `word_timestamps=True`, fed via 16kHz FFmpeg numpy array to avoid PyAV 19 errors).
  2. Anchor every scene `t0` in `timeline.json` directly to its real spoken Whisper segment timestamp.
  3. Rebuild `mix.wav` with documentary SFX (`paper`, `whip`, `key0-3`, `carriage`, `pen`, `string`, `stamp`, `boom`, `plane`, `tick`) synced to the exact cuts — **NO looping `projector` noise** — loudness-normalized via `loudnorm=I=-17:TP=-1.5:LRA=11`.
- *(Only use Option 1 FFmpeg `-c copy` stream-copy splicing if fixing 1–3 specific timestamps after a finished render.)*

## 5. Video Format & GPU Render Settings (AMD RX 580)
- **Renderer:** **ModernGL (`OpenGL 3.30`)** + dirty-flag cached RGBA overlay texture + GPU `GL_LINE_STRIP` strings.
- **Resolution & FPS:** **`1920×1080` (`16:9`), `30 fps`**, duration = `voiceover + 1.5s tail`.
- **Encoder (AMD GPU):**
  ```text
  -vf "format=yuv420p" -c:v h264_amf -quality quality -rc vbr_peak -b:v 6M -maxrate 8M -bufsize 12M -c:a aac -b:a 192k -movflags +faststart
  ```
- **Target speed:** ~50–55 fps on AMD Radeon RX 580 2048SP (~7.2 min for a 13-min 1080p video, ~575 MB).
- **Orientation check:** Do **NOT** pass `vflip` in FFmpeg unless the OpenGL FBO output is upside-down; verify early/middle/late frames from the final MP4.
