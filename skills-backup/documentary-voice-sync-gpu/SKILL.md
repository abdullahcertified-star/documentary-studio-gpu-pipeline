---
name: documentary-voice-sync-gpu
description: Syncs documentary scenes and SFX to voiceover with mandatory GPU acceleration, engaging Sadaltager / Gemini 3.8 Flash Lite TTS pacing, BGM tension dips before major twists, proportional image density, and Option 2 (faster-whisper) / Option 1 (-c copy splice) workflows.
---

# Documentary Voice Sync & Pacing (GPU Mandatory — v2)

Always choose the right workflow based on how many scenes are out of sync, and **always use GPU acceleration** (ModernGL OpenGL 3.30 + FFmpeg `h264_amf` on AMD RX 580; `h264_nvenc` on NVIDIA).

## Decision Rule
- **Many scenes drifted across the whole video** -> **Option 2** (whole-video sync in one shot, ~9-10 min, zero freeze frames, SFX matched).
- **1-3 specific timestamps need a quick hold/shift** (e.g., "hold pic 14 until 2:50") -> **Option 1** (FFmpeg `-c copy` splice + SFX remux, ~10-30 sec).

---

## Voiceover Style & Pacing (Proven Previous-Video Default — `Sadaltager`)
- **Smooth, natural investigative documentary flow:** Write clean, calm, authoritative everyday Roman Urdu — matching **Project Azorian (1974)** and **Operation Trojan Shield / ANOM (2021)**. Avoid overly theatrical `"Click."` / `"Tring..."` sound effects in text, excessive ellipses, or choppy fragmented lines.
- **No raw hashes / ciphertext read aloud:** NEVER include ugly raw cipher strings (`lxxt>...`), long PGP key IDs (`7A35090F`), or gibberish tokens in spoken scripts — describe them naturally and display exact hashes/IDs cleanly via `render_gl.py` on-screen overlays.
- **Aligned strictly to image prompts:** Structure every paragraph chronologically to match the exact visual batches so every spoken moment lands cleanly on its image.
- **Default Google AI Studio Style Prompt:**
  `"Calm, deep, authoritative investigative documentary narrator. Measured suspenseful pacing, crisp pronunciation, subtle dramatic pauses before dates and big reveals. Natural everyday Roman Urdu delivery, zero hype or shouting."`

## Proportional Image Density
- **Cold Open (30–60s) & Climax:** **`~5–7s` per image** (6–8 rapid visuals in the cold open matching exact bold spoken phrases/logos).
- **Body Acts:** **`~9–12s` per image**.

---

## Mandatory GPU & Audio Rules
- **Never** use CPU software encoding (`libx264`) or full-video `-filter_complex` re-encodes when a stream-copy splice works.
- **AMD GPUs (e.g., RX 580 2048SP):**
  - Video render: ModernGL (`OpenGL 3.30`) + FFmpeg `-vf "format=yuv420p" -c:v h264_amf -quality quality -rc vbr_peak -b:v 6M -maxrate 8M -bufsize 12M -movflags +faststart`.
  - Always place `format=yuv420p` before `h264_amf`.
  - Use `vbr_peak` (`6M`), not `cqp`, when live film grain is active.
- **Do NOT put `vflip` on FFmpeg** unless the OpenGL FBO is upside-down; verify 1 frame right-side-up after rendering.
- **Audio SFX Default:** Skip looping `projector` ("tape recorder") noise. Keep all other SFX (`key0-3`, `carriage`, `paper`, `whip`, `pen`, `string`, `stamp`, `boom`, `plane`, `tick`), normalized to `-17 LUFS / -1.5 dBTP`.
- **Background Music Default (when provided):** Loop cleanly with the **last 10 seconds trimmed**, mixed softly at **`-24 dB`** (`4s` fade-in, `6s` fade-out) beneath narration and SFX.
- **Tension Dips (Mandatory Polish):** Apply brief **BGM/SFX tension dips** (subtle drop ~`-6 dB` for `1.2–2.0s` right before major twists/reveals, never wall-to-wall identical transitions).

---

## Option 2: Whole-Video Sync (One Shot, ~9-10 min)
Use when drift affects the whole video (e.g., dramatic TTS pauses causing scenes to run ahead of the voice).

1. **Transcribe with `faster-whisper` (use GPU if CUDA/ROCm is available; otherwise CPU `int8` for transcription only):**
   - Extract real word/segment timestamps directly from the voiceover WAV.
   - Align every script line / scene boundary to the **actual spoken words** (never estimate globally by character count across a long TTS file).
2. **Update `timeline.json`:**
   - Set each scene's `t0` / `t1` right before the first spoken word of that scene.
3. **Rebuild `mix.wav` (SFX matched to new cuts, brief tension dips before major reveals, NO `projector` noise):**
   - Place `paper`, `whip`, `key0-3`, `carriage`, `stamp`, `boom`, `pen`, `string`, `tick` at the updated `timeline.json` timestamps.
   - Mix `background music.mp3` (last 10s trimmed, `-24 dB`, `4s` fade-in, `6s` fade-out, brief tension dips before major twists).
   - Normalize via FFmpeg `loudnorm=I=-17:TP=-1.5:LRA=11`.
4. **One clean GPU render (~7 min for 13 min @ 1080p30 on RX 580):**
   - Render via ModernGL + `h264_amf` (`vbr_peak 6M`, `yuv420p`).
   - Extract 2-3 check frames (early, middle, late) to verify right-side-up orientation and visual/subtitle alignment.

---

## Option 1: Quick Fix for 1-3 Spots (~10-30 sec)
Use when only 1-3 specific images need to hold longer until their spoken line arrives.

1. **Never re-encode the entire video with `-filter_complex`!**
2. **Split with `-c copy`** (instant, near-zero CPU/time):
   - Extract `before.mp4` (`0:00` -> hold point) with `-c copy`.
   - Extract `after.mp4` (hold point -> end) with `-c copy`.
   - Note: Stream-copy cuts snap to the nearest keyframe (~1-2s). For a frame-exact cut, re-encode only the single 2-3s GOP around the cut with `h264_amf`.
3. **Encode ONLY the tiny freeze-frame clip on GPU (`h264_amf`):**
   - Grab the exact settled frame at the hold point (PNG/JPG).
   - Encode only `N` seconds (e.g., `6.5s` = 195 frames) with matching codec params: `h264_amf`, `1920x1080`, `30 fps`, `yuv420p`.
4. **Concatenate instantly with `-f concat -safe 0 -i list.txt -c copy`** and trim total video duration to match the voiceover + tail.
5. **ALWAYS re-sync the SFX audio (`mix.wav`):**
   - Shift all SFX cues at and after each hold point by the exact hold duration (`+hold_sec`), keeping the **voiceover track untouched**.
   - Remux the rebuilt `mix.wav` onto the spliced MP4 using **`-c:v copy -c:a aac -b:a 192k`** (takes ~2-3 seconds; zero video re-encoding).
