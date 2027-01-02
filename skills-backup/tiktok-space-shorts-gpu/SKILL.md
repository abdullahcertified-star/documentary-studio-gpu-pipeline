---
name: tiktok-space-shorts-gpu
description: Builds high-retention 9:16 (1080x1920 @ 60 fps) Space, Physics & Universe TikTok/Shorts videos on AMD RX 580 using ModernGL 3D depth-map parallax, Option 2 (faster-whisper) word sync, pure obsidian aesthetics, micro-sharpen clarity, HCI safe zones, clean no-whoosh SFX, glowing karaoke captions, and animated vector explainer diagrams.
---

# TikTok / YouTube Shorts Space & Physics Pipeline (`9:16`, 60 fps, RX 580 — v2 Explainer)

Permanent studio split:
- **TikTok / Shorts (`9:16`, `1080×1920 @ 60 fps`, ~1–2.5 min):** Pure **Space, Physics & Universe** photorealistic AI stills with **v2 Obsidian Explainer GPU preset** below.
- **Full Long YouTube Documentaries (`16:9`, 10–20 min):** Sarajevo-1914 archival dossier desk (`dossier-title-and-timecards` + `documentary-voice-sync-gpu`).

## Mandatory Sync & Audio Rules
1. **Option 2 (`faster-whisper` + `silencedetect` + Contact-Sheet Visual Check):**
   - Transcribe with `F:\jarvis\.venv\Scripts\python.exe pipeline\transcribe_whisper.py --wav ... --out-dir ...`.
   - Always generate a labeled `contact_sheet.jpg` of all scene images and inspect it visually **before** finalizing `SCENES` (never trust filenames blindly).
   - Cross-check every `faster-whisper` spoken-keyword timestamp against FFmpeg `silencedetect` pause boundaries so every scene lands on the exact spoken phrase with zero early/late drift.
2. **NO transition whoosh (`"sheeee"`) SFX** between images.
3. **Subtle Studio SFX Only:** Soft deep sub-bass booms on 3–5 major reveals + delicate crystalline digital/quantum ticks on tech/physics beats.
4. **BGM Default:** `background music.mp3` with **last 10 seconds trimmed**, **`-24 dB`**, `4s` fade-in, `6s` fade-out, brief **`-6 dB` tension dip** right before the closing question, normalized **`-17 LUFS / -1.5 dBTP`**.

## Mandatory Aesthetics, Clarity & Visual Discipline
- **True Obsidian Blacks:** NO sweeping yellow sunbeams, NO horizontal amber lens glints, NO hazy yellow cross-dissolve blooms.
- **Glow ONLY Where It Belongs:** Subtle natural highlight halation ONLY on blazing bright cores (`>0.84` luminance, strength `~0.08`).
- **Crisp Micro-Sharpen Pass (GPU):** Subtle GLSL unsharp-mask (`0.34` strength) before encoding so upscaled AI stills look razor-sharp 1080p/4K IMAX.
- **Small Crisp Particles ONLY:** Never use large blurry foreground bokeh circles. Use 3 layers of small twinkling pinpoint stars & fine gold dust.
- **True 3D Depth-Map Parallax:** Smooth multi-scale depth maps (`depth_maps/*.png`) per scene so foreground objects float across the deep space void with zero seasick wobble.
- **Cold-Open Hook (`0.0–2.8s`):** Fast subtle zoom-hit + crisp title slam + gentle micro-impact pulse.
- **Variety:** Alternate macro close-ups and vast cosmic wide shots every 1–2 scenes; keep 1 motivated accent palette per topic.

## Mandatory v2 Animated Visual Explainers (Dirty-Flagged RGBA Overlay)
- **Deep Obsidian Glass Panels:** Use rich dark backing (`alpha ~232`) with thin gold/cyan borders + subtle outer rim shadow so busy starfields never bleed behind diagrams.
- **Animated Vector Diagrams** placed in top safe zone (`y = 190..455`) matching spoken concepts (e.g., timelines, branching odds trees, speed-limit gauge bars, render-cone frustums).
- **Rolling Number Counters:** Animate stats smoothly to their exact final rounded value (e.g., `1972 -> 2026`, `P(REAL) ≈ 1/1 -> 1/1,000,000,000`, `c = 299,792 km/s`).
- **Shadowed Hairline Callout Pointers:** Thin gold leader line + 2-word label with dark drop shadow pointing straight at key image details.
- **Minimal Act Dots:** Replace plain `03 / 15` text with 4 sleek dots + act name (`HOOK · PROOF · PHYSICS · QUESTION`).
- **Ending A/B Poll Card (Last 4–5s):** Clean minimalist comment-boosting poll inside HCI safe zones (`[A] ...` vs `[B] ...`).

## Mandatory HCI & Platform Safe Zones (`1080×1920`)
- **Top HUD / Explainer Zone:** Starts at `y = 190` (clears phone notches & "Following · For You" tabs).
- **Zero-Blink Caption Transitions (Mandatory):** Never preview/fade in the next scene's caption (`capB`) during `u_mix` cross-dissolves (resets `inA` to `0` on scene cut and causes a blink/double-flash). Always fade `capA` smoothly out before the cut and set `capB = 0.0` so each caption slides in **once, cleanly** on its own scene.
- **Bottom Caption Stack (Lifted +130px):**
  - Act Dots: `H - 498`
  - Serif Title: `H - 450`
  - Expanding Hairline Divider: `H - 372`
  - Subtitle: `H - 344`
- **Scrim:** Smooth lower gradient (`smoothstep(0.50, 0.90, uv.y)`) for WCAG AA+ legibility.
- **Short Scannable Subtitles:** Max **4–7 words per line** with smooth left-to-right glowing karaoke highlight.
- **Bottom Progress Bar:** Sleek golden hairline tracking live retention.
- **Right Edge:** Keep captions, HUD badges, and primary focal elements clear of `x > 900px` (TikTok/Reels button column).

## GPU Encode Settings (AMD Radeon RX 580 2048SP)
- `ModernGL` OpenGL 3.30 standalone context + dirty-flagged `u_dyn` explainer texture (refresh every 2 frames = 30 Hz UI animation at 55 fps render speed).
- FFmpeg `h264_amf`, `vflip,format=yuv420p`, `-rc vbr_peak -b:v 8M -maxrate 10M -bufsize 16M`, `-c:a aac -b:a 192k -movflags +faststart`.
- Always verify extracted MP4 check frames (orientation, safe zones, deep glass readability, crisp micro-sharpen, zero large blobs).
