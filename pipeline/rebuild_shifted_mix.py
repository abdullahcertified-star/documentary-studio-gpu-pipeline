#!/usr/bin/env python3
"""
Rebuild mix.wav with documentary SFX shifted to match Option 1 (-c copy) freeze-frame holds,
keeping the voiceover track untouched and NO looping projector noise.

Usage:
  python pipeline/rebuild_shifted_mix.py \
    --timeline 02-videos/<slug>/timeline.json \
    --vo 02-videos/<slug>/vo/vo_48k.wav \
    --sfx-dir 00-setup/engine/public/sfx \
    --out 02-videos/<slug>/vo/mix_fixed.wav \
    --shifts "162.0:8.0,192.0:7.0"
"""
import os, json, math, wave, argparse, subprocess
import numpy as np

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeline", required=True)
    ap.add_argument("--vo", required=True, help="48kHz mono WAV voiceover (untouched)")
    ap.add_argument("--sfx-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--total-dur", type=float, default=0.0, help="0 = use timeline total_dur")
    ap.add_argument("--shifts", default="", help="Comma-separated hold_time:add_sec pairs")
    args = ap.parse_args()

    shifts = []
    if args.shifts.strip():
        for pair in args.shifts.split(","):
            t_s, d_s = pair.strip().split(":")
            shifts.append((float(t_s), float(d_s)))

    tl = json.load(open(args.timeline, encoding="utf-8"))
    scenes = tl["scenes"]
    total_dur = args.total_dur or float(tl["total_dur"])
    MIX_SR = 48000
    nsamp = int(math.ceil(total_dur * MIX_SR))
    mix = np.zeros(nsamp, dtype=np.float32)

    with wave.open(args.vo, "rb") as w:
        vo_pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    mix[:min(nsamp, len(vo_pcm))] += vo_pcm[:nsamp]

    def shift_t(orig_t):
        t = orig_t
        for hold_t, add_s in shifts:
            if t >= hold_t:
                t += add_s
        return t

    tmp_dir = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(tmp_dir, exist_ok=True)

    def load_sfx(name, gain_db=0.0):
        src = os.path.join(args.sfx_dir, f"{name}.wav")
        if not os.path.exists(src):
            return None
        tmp = os.path.join(tmp_dir, f"_sfx_{name}.wav")
        if not os.path.exists(tmp):
            subprocess.run(
                ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src,
                 "-ac", "1", "-ar", str(MIX_SR), "-c:a", "pcm_s16le", tmp],
                check=True,
            )
        with wave.open(tmp, "rb") as w:
            a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        return a * (10.0 ** (gain_db / 20.0))

    def place(arr, orig_t):
        if arr is None or orig_t < 0:
            return
        t_sec = shift_t(orig_t)
        if t_sec >= total_dur:
            return
        s0 = int(round(t_sec * MIX_SR))
        s1 = min(nsamp, s0 + len(arr))
        if s1 > s0:
            mix[s0:s1] += arr[:s1 - s0]

    sfx_paper = load_sfx("paper", -16.5)
    sfx_whip = load_sfx("whip", -15.5)
    sfx_carriage = load_sfx("carriage", -21.0)
    keys = [load_sfx(f"key{k}", -20.5) for k in range(4)]

    for i, sc in enumerate(scenes):
        t0 = sc["t0"]
        if i > 0 and sc.get("chapter_start"):
            place(sfx_whip, max(0.0, t0 - 0.18))
            place(sfx_carriage, t0 + 0.92)
        place(sfx_paper, t0 + 0.08)
        for ci in range(6):
            place(keys[(i + ci) % 4], t0 + 0.30 + ci * 0.055)

    mix = np.clip(mix, -0.99, 0.99)
    raw_mix = os.path.join(tmp_dir, "_mix_shifted_raw.wav")
    with wave.open(raw_mix, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(MIX_SR)
        w.writeframes((mix * 32767.0).astype(np.int16).tobytes())

    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", raw_mix,
         "-af", "loudnorm=I=-17:TP=-1.5:LRA=11",
         "-c:a", "pcm_s16le", "-ar", str(MIX_SR), args.out],
        check=True,
    )
    print(f"Wrote {args.out} ({total_dur:.2f}s, -17 LUFS, NO projector noise)")

if __name__ == "__main__":
    main()
