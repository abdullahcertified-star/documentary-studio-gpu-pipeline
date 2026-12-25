---
name: gpu-opengl-overlay-optimization
description: Eliminates CPU bottlenecks in future GPU-accelerated documentary and video renders by drawing connecting strings/paths as OpenGL lines, caching static text/overlay textures with a dirty flag when nothing changes, and pairing GPU rendering with hardware video encoding (AMD AMF h264_amf / ANGLE). Use when designing, optimizing, or refactoring documentary video pipelines or custom GPU renderers.
---

# GPU OpenGL Line & Cached Text Overlay Optimization

## Core Principle
Never re-rasterize unchanged text, labels, stamps, or vector strings on the CPU every frame. Move geometry to GPU line primitives and cache static/unchanged UI overlays as GPU textures.

## 1. Draw Connecting Strings & Vector Marks as OpenGL Lines
- Instead of stroking curves/strings on a CPU canvas (Pillow / SVG `feGaussianBlur` / Canvas2D) per frame:
  - Sample quadratic/bezier sagging strings into vertex arrays `(x, y)` once when endpoints or sway change.
  - Upload to a GPU Vertex Buffer Object (VBO) and render using `GL_LINE_STRIP` (or instanced quads for thick red pen strokes/arrows with anti-aliasing in a fragment shader).
  - Animate draw-in progress via a single shader uniform `u_progress` (`0.0..1.0`) — zero buffer re-uploads during animation.
- Benefit: Constant `O(1)` CPU cost per frame for all strings, grid lines, and map borders.

## 2. Cache Text & Label Overlay Textures (Dirty Flag)
- Maintain a cached RGBA GPU texture for the text/label overlay (typewriter redaction-tape labels, date cards, scene counters, stamps).
- Track a cache key (e.g., hash of active visible text strings + cursor blink state + stamp state).
- **Only re-rasterize and re-upload (`glTexSubImage2D` / `tex.write`) when the key changes.**
  - While a typewriter label is actively typing: update only when the displayed character count `n` changes (`12–30 cps`, NOT every frame at 30/60 fps!).
  - Once typing completes and cursor stops blinking: **0 CPU rasterization, 0 texture uploads** for the rest of the scene.
- Draw the cached texture as a single fullscreen or bounding-box textured quad on the GPU.

## 3. Pair With Hardware Video Encoding (AMD RX 580 Default)
- **Always prefer ModernGL (`OpenGL 330`) + FFmpeg `h264_amf` over Remotion / Chromium headless** for documentary renders (~40 fps, ~9 min for a 12-minute video vs. 2+ hours on Chromium).
- **AMD GPUs (e.g., RX 580 2048SP):**
  - FFmpeg: `-vf "vflip,format=yuv420p" -c:v h264_amf -quality quality -rc vbr_peak -b:v 6M -maxrate 8M -bufsize 12M -c:a aac -b:a 192k -movflags +faststart`
  - **Use `vbr_peak` (`6M`), NOT `cqp 20/22`**, when live film grain is active (keeps a 12-min video around ~530 MB instead of 3.5+ GB).
  - Always place `format=yuv420p` before `h264_amf` after `overlay`/`subtitles` filters so FFmpeg never feeds `argb` into AMF (which swaps channels / breaks colors).
  - **Do NOT put `vflip` on FFmpeg** for clips rendered straight from Pillow top-down images without flipped OpenGL UVs; verify 1 frame right-side-up after rendering.
- **Audio SFX Default:**
  - **Skip the looping `projector` ("tape recorder") background rattle.**
  - **Keep all other SFX** (typewriter `key0–key3`, `carriage` ding, rolling `tick`/`beep`, `stamp`, `boom`, `burst`, `paper`, `whip`, `pen`, `plane`), loudness-normalized to `-17 LUFS / -1.5 dBTP`.
- **Remotion / Chromium fallback (only if explicitly requested):**
  - Always pass `--gl=angle --hardware-acceleration=if-possible` and use chunked resumable rendering (`60 s` chunks).
  - Note: Chromium's React/SVG `feGaussianBlur` filters still run largely on CPU, so prefer the native OpenGL + cached-overlay + `h264_amf` path when maximum GPU speed is required.

## 4. Verification Checklist
- Align scenes strictly line-by-line to the spoken script (never even-split across chapters); verify map overlays are bounded to the map viewport so they never bleed onto photo cards.
- Render QA frames (`--test-frames`) and inspect a contact sheet across all scenes before/after final export (zero overlaps, readable cream-backed stamps, strings behind prints, exact `textbbox` tape/strikethrough alignment).
- Confirm cache hit rate / ~40 fps render speed on RX 580.
- Confirm final MP4 has exact duration (`voice + tail`), `1920x1080` (or `1080x1920`), `30 fps`, `yuv420p`, right-side-up orientation, and `-16..-18 LUFS` audio with no looping `projector` noise.
