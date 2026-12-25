# Documentary Studio GPU Pipeline (Option 2)

GPU-accelerated documentary video pipeline by **RANAsVFX** using **ModernGL (OpenGL 3.30)** + **AMD `h264_amf` (`vbr_peak 6M`)** + **Option 2 `faster-whisper` voice sync**.

## What's Backed Up Here
- **`skills-backup/`**: Exact copies of your global Antigravity skills:
  - `documentary-voice-sync-gpu/SKILL.md` (Option 2 whole-video `faster-whisper` sync + Option 1 `-c copy` splice)
  - `gpu-opengl-overlay-optimization/SKILL.md` (GPU `GL_LINE_STRIP` strings, dirty-flag overlay cache, RX 580 AMF defaults)
- **`02-videos/db-cooper-1971/`**: Full Option 2 reference implementation:
  - `transcribe_whisper.py` — extracts real word/segment timestamps from Urdu/English WAV (`faster-whisper`, CPU `int8`, bypasses PyAV 19 keyword bug via 16kHz FFmpeg numpy input)
  - `apply_whisper_timeline.py` — anchors all 59 scenes strictly to real Whisper timestamps + rebuilds `-17 LUFS / -1.5 dBTP` SFX mix (NO looping `projector` noise)
  - `render_gl.py` — ModernGL OpenGL 3.30 + FFmpeg `h264_amf` (`vbr_peak 6M`, `yuv420p`) renderer (~54 fps on AMD RX 580 2048SP)
  - `rebuild_shifted_mix.py` — fast SFX shift/remux helper for Option 1 `-c copy` holds
  - `research.md`, `script.md`, `script_spoken_roman_urdu.txt`, `prompts_50_images.md`, `timeline.json`, `STATUS.md`
- **`02-videos/_ledger.md`**: Anti-template ledger tracking completed topics
- **Studio Guides**: `PRODUCTION-PRESET.md` *(exact video format, Roman Urdu script rules, male soothing Google AI Studio voiceover prompt, GPU AMF & Option 2 `faster-whisper` defaults)*, `MASTER-PROMPT.md`, `CLAUDE.md`, `START-HERE.md`

## Restore on a New PC
1. Copy `skills-backup/*` into `C:\Users\<USER>\.gemini\config\skills\`.
2. Create an isolated `faster-whisper` venv with `uv`:
   ```powershell
   uv venv 02-videos\db-cooper-1971\.venv_whisper --python 3.12
   uv pip install --python 02-videos\db-cooper-1971\.venv_whisper\Scripts\python.exe faster-whisper
   ```
3. Run **Option 2** workflow for every new video:
   1. Transcribe voiceover WAV via `transcribe_whisper.py`
   2. Anchor all scenes in `timeline.json` to real spoken timestamps
   3. Rebuild `mix.wav` (`-17 LUFS / -1.5 dBTP`, NO `projector` noise)
   4. Render once via `render_gl.py` (`ModernGL` + `h264_amf vbr_peak 6M`, `yuv420p`)

> **Note:** Heavy binary assets (`*.mp4`, `*.wav`, `*.png`, `*.jpg`, `.venv_whisper/`, `99-exports/`) are excluded via `.gitignore`.
