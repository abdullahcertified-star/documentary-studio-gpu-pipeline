#!/usr/bin/env python3
"""
Transcribe any documentary voiceover WAV using faster-whisper (CPU int8)
to extract real word- and segment-level timestamps.
Feeds 16kHz numpy audio via FFmpeg to avoid PyAV 19 keyword errors.

Usage:
  python pipeline/transcribe_whisper.py --wav path/to/vo.wav --out-dir 02-videos/<slug>/vo
"""
import os, json, time, argparse, subprocess, wave
import numpy as np
from faster_whisper import WhisperModel

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wav", required=True, help="Path to voiceover WAV/MP3 file")
    ap.add_argument("--out-dir", required=True, help="Output directory for whisper JSON files")
    ap.add_argument("--model", default="base", help="Whisper model size (tiny/base/small)")
    ap.add_argument("--language", default="ur", help="Source audio language (e.g. ur, en, hi)")
    ap.add_argument("--task", default="translate", choices=["transcribe", "translate"])
    ap.add_argument("--prompt", default="", help="Optional initial prompt with key proper nouns")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    wav16 = os.path.join(args.out_dir, "_whisper_16k.wav")
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", args.wav,
         "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", wav16],
        check=True,
    )
    with wave.open(wav16, "rb") as w:
        audio_np = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

    t0 = time.time()
    print(f"Loaded 16kHz audio ({len(audio_np)/16000:.2f}s). Loading faster-whisper '{args.model}' (CPU int8)...", flush=True)
    model = WhisperModel(args.model, device="cpu", compute_type="int8")

    segments, info = model.transcribe(
        audio_np,
        language=args.language,
        task=args.task,
        beam_size=1,
        vad_filter=False,
        condition_on_previous_text=False,
        word_timestamps=True,
        initial_prompt=args.prompt or None,
    )
    print(f"Detected language: {info.language} (p={info.language_probability:.2f})", flush=True)

    seg_list, word_list = [], []
    for i, seg in enumerate(segments):
        seg_list.append({"i": i, "start": round(seg.start, 3), "end": round(seg.end, 3), "text": seg.text.strip()})
        if seg.words:
            for wd in seg.words:
                word_list.append({"start": round(wd.start, 3), "end": round(wd.end, 3), "word": wd.word.strip()})
        if i % 20 == 0:
            print(f"  seg {i:3d} @ {seg.start:6.1f}s: {seg.text.strip()[:70]}", flush=True)

    with open(os.path.join(args.out_dir, "whisper_segments.json"), "w", encoding="utf-8") as f:
        json.dump(seg_list, f, indent=2, ensure_ascii=False)
    with open(os.path.join(args.out_dir, "whisper_words.json"), "w", encoding="utf-8") as f:
        json.dump(word_list, f, indent=2, ensure_ascii=False)
    with open(os.path.join(args.out_dir, "whisper_dump.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(
            f"{x['i']:3d} | {x['start']:6.1f}s ({int(x['start']//60)}:{x['start']%60:04.1f}) | {x['text']}"
            for x in seg_list
        ))

    print(f"DONE in {time.time()-t0:.1f}s | {len(seg_list)} segments | {len(word_list)} words", flush=True)

if __name__ == "__main__":
    main()
