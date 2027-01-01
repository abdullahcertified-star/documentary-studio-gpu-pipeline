---
name: tiktok-space-shorts-gpu
description: Builds high-retention 9:16 (1080x1920 @ 60 fps) Space, Physics & Universe TikTok/Shorts videos on AMD RX 580 using ModernGL 3D depth-map parallax, Option 2 (faster-whisper) word sync, pure obsidian aesthetics, HCI safe zones, clean no-whoosh SFX, and glowing karaoke captions.
---

# TikTok / YouTube Shorts Space & Physics Pipeline (`9:16`, 60 fps, RX 580)

Permanent studio split:
- **TikTok / Shorts (`9:16`, `1080×1920 @ 60 fps`, ~1–2.5 min):** Pure **Space, Physics & Universe** photorealistic AI stills with **clean obsidian ULTRA GPU preset** below.
- **Full Long YouTube Documentaries (`16:9`, 10–20 min):** Sarajevo-1914 archival dossier desk (`dossier-title-and-timecards` + `documentary-voice-sync-gpu`).

## Mandatory Sync & Audio Rules
1. **Option 2 (`faster-whisper`) ONLY** (`F:\jarvis\.venv\Scripts\python.exe pipeline\transcribe_whisper.py --wav ... --out-dir ...`). Never rely solely on `silencedetect`.
2. **NO transition whoosh (`"sheeee"`) SFX** between images.
3. **Subtle Studio SFX Only:** Soft deep sub-bass booms on 3–5 major reveals + delicate crystalline digital/quantum ticks on tech/physics beats.
4. **BGM Default:** `background music.mp3` with **last 10 seconds trimmed**, **`-24 dB`**, `4s` fade-in, `6s` fade-out, brief **`-6 dB` tension dip** right before the closing question, normalized **`-17 LUFS / -1.5 dBTP`**.

## Mandatory Aesthetics & Visual Discipline
- **True Obsidian Blacks:** NO sweeping yellow sunbeams, NO horizontal amber lens glints, NO hazy yellow cross-dissolve blooms.
- **Glow ONLY Where It Belongs:** Subtle natural highlight halation ONLY on blazing bright cores (`>0.84` luminance, strength `~0.08`).
- **Small Crisp Particles ONLY:** Never use large blurry foreground bokeh circles. Use 3 layers of small twinkling pinpoint stars & fine gold dust.
- **True 3D Depth-Map Parallax:** Generate smooth multi-scale depth maps (`depth_maps/*.png`) per scene so foreground objects float across the deep space void with zero seasick wobble.
- **Cold-Open Hook (`0.0–2.8s`):** Fast subtle zoom-hit + crisp title slam + gentle micro-impact pulse.
- **Variety:** Alternate macro close-ups and vast cosmic wide shots every 1–2 scenes; keep 1 motivated accent palette per topic.

## Mandatory HCI & Platform Safe Zones (`1080×1920`)
- **Top HUD Pill:** `y = 190` (clears phone notches & "Following · For You" tabs).
- **Bottom Caption Stack (Lifted +130px):**
  - Kicker (`01 / 15`): `H - 495`
  - Serif Title: `H - 450`
  - Expanding Hairline Divider: `H - 372`
  - Subtitle: `H - 344`
- **Scrim:** Smooth lower gradient (`smoothstep(0.50, 0.90, uv.y)`) for WCAG AA+ legibility without hard boxes.
- **Short Scannable Subtitles:** Max **4–7 words per line** so eye + voice align effortlessly with low cognitive load.
- **Bottom Progress Bar:** Sleek golden hairline tracking live retention across the video.
- **Right Edge:** Keep captions, HUD badges, and primary focal elements clear of `x > 900px` (TikTok/Reels button column).

## GPU Encode Settings (AMD Radeon RX 580 2048SP)
- `ModernGL` OpenGL 3.30 standalone context + FFmpeg `h264_amf`, `vflip,format=yuv420p`, `-rc vbr_peak -b:v 8M -maxrate 10M -bufsize 16M`, `-c:a aac -b:a 192k -movflags +faststart`.
- Always verify at least 2 extracted MP4 check frames (orientation, safe zones, pure obsidian blacks, zero large blobs).
