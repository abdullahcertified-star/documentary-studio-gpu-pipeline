#!/usr/bin/env python3
"""
Transcribe D.B. Cooper voiceover WAV using faster-whisper (CPU int8)
to extract real word- and segment-level timestamps.
"""
import os, json, time, subprocess, wave
import numpy as np
from faster_whisper import WhisperModel

WAV_SRC = r"D:\wav\Generated Audio December 25, 2026 - 11_42PM.wav"
OUT_DIR = r"d:\Documentary Videos studio by RANAsVFX\02-videos\db-cooper-1971\vo"
os.makedirs(OUT_DIR, exist_ok=True)

# Resample WAV to 16kHz mono float32 numpy array via FFmpeg (avoids PyAV 19 keyword issue)
wav16 = os.path.join(OUT_DIR, "_whisper_16k.wav")
if not os.path.exists(wav16):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", WAV_SRC,
                    "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", wav16], check=True)
with wave.open(wav16, "rb") as w:
    audio_np = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

t0 = time.time()
print(f"Loaded 16kHz audio ({len(audio_np)/16000:.2f}s). Loading faster-whisper 'base' model (CPU int8)...", flush=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

prompt = (
    "24 November 1971, 8:13 PM, Boeing 727, Portland International Airport, "
    "Northwest Orient, Dan Cooper, D.B. Cooper, Flight 305, seat 18E, Florence Schaffner, "
    "NORJAK, Seattle-Tacoma, Tina Mucklow, Victor Airway 23, F-106, Reno Nevada, "
    "Ariel, Lake Merwin, Richard McCoy, Cooper Vane, Castle Rock, 1978, "
    "10 February 1980, Brian Ingram, Tena Bar, 5800 dollars, 194200, "
    "Tom Kaye, titanium, Robert Rackstraw, William Gossett, Kenneth Christiansen, 8 July 2016."
)

print("Transcribing full Urdu WAV -> English timestamps (774.70s)...", flush=True)
segments, info = model.transcribe(
    audio_np,
    language="ur",
    task="translate",
    beam_size=1,
    vad_filter=True,
    word_timestamps=True,
    initial_prompt=prompt,
)
print(f"Detected language: {info.language} (p={info.language_probability:.2f})", flush=True)

seg_list = []
word_list = []
for i, seg in enumerate(segments):
    seg_list.append({
        "i": i,
        "start": round(seg.start, 3),
        "end": round(seg.end, 3),
        "text": seg.text.strip(),
    })
    if seg.words:
        for w in seg.words:
            word_list.append({
                "start": round(w.start, 3),
                "end": round(w.end, 3),
                "word": w.word.strip(),
            })
    if i % 20 == 0:
        print(f"  seg {i:3d} @ {seg.start:6.1f}s: {seg.text.strip()[:70]}", flush=True)

with open(os.path.join(OUT_DIR, "whisper_segments.json"), "w", encoding="utf-8") as f:
    json.dump(seg_list, f, indent=2, ensure_ascii=False)
with open(os.path.join(OUT_DIR, "whisper_words.json"), "w", encoding="utf-8") as f:
    json.dump(word_list, f, indent=2, ensure_ascii=False)

print(f"DONE in {time.time()-t0:.1f}s | {len(seg_list)} segments | {len(word_list)} words", flush=True)
