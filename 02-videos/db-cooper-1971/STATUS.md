# Project Status: D.B. Cooper (`db-cooper-1971`)

- **Topic**: 7 — D.B. Cooper: The 1971 Skyjacking (NORJAK)
- **Language**: Simple Roman Urdu narration (`774.70s` + `1.5s` tail = `776.20s` / `12:56.20`)
- **Scenes**: **59 archival scenes** (50 original from `D:\wav` + **9 brand-new generated visuals** in Chapters 8 & 9)
- **Sync**: **`faster-whisper` (`base`, CPU `int8`, `ur` -> timestamped English) real segment/word alignment** (`165` segments / `1,778` words) — **zero drift, zero freeze frames**!
- **Audio**: `-17 LUFS / -1.5 dBTP` documentary SFX mix (`vo/mix.wav`, **NO** looping `projector` noise)
- **Final Output**: `99-exports/db-cooper-1971-whisper-gpu.mp4` (`1920x1080`, `30 fps`, `h264_amf vbr_peak 6M`, `yuv420p`)
- **Renderer**: ModernGL (`OpenGL 3.30` + GPU `GL_LINE_STRIP` strings + dirty-flag overlay cache) on AMD Radeon RX 580 2048SP (**7.2 min**, **54.1 fps**)
- **Last updated**: 2026-12-26
