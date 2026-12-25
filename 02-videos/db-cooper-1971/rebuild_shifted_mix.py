#!/usr/bin/env python3
"""
Rebuild mix.wav with SFX shifted to match the two splice holds in
db-cooper-1971-FIXED2-gpu.mp4 (+8.0s at 162.0s / pic 14, +7.0s at 192.0s / pic 16),
keeping the voiceover untouched and NO projector noise.
"""
import os, json, math, wave, subprocess
import numpy as np

ROOT = os.path.abspath(".")
VID_DIR = os.path.join(ROOT, "02-videos", "db-cooper-1971")
TL_PATH = os.path.join(VID_DIR, "timeline.json")
VO48 = os.path.join(VID_DIR, "vo", "vo_48k.wav")
OUT_MIX = os.path.join(VID_DIR, "vo", "mix_fixed2.wav")

tl = json.load(open(TL_PATH, encoding="utf-8"))
SCENES = tl["scenes"]
TOTAL_DUR = 776.20
MIX_SR = 48000
nsamp = int(math.ceil(TOTAL_DUR * MIX_SR))
mix = np.zeros(nsamp, dtype=np.float32)

# Untouched voiceover
with wave.open(VO48, "rb") as w:
    vo_pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
mix[:min(nsamp, len(vo_pcm))] += vo_pcm[:nsamp]

def shift_t(orig_t):
    # Match Patch 1 (+8.0s at orig 162.0s) and Patch 2 (+7.0s at FIXED 192.0s -> orig 184.0s)
    t = orig_t
    if t >= 162.0:
        t += 8.0
    if t >= 192.0:
        t += 7.0
    return t

def load_sfx(name, gain_db=0.0):
    tmp = os.path.join(VID_DIR, "vo", f"_sfx_{name}.wav")
    if not os.path.exists(tmp): return None
    with wave.open(tmp, "rb") as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return a * (10.0 ** (gain_db / 20.0))

def place(arr, orig_t):
    if arr is None or orig_t < 0: return
    t_sec = shift_t(orig_t)
    if t_sec >= TOTAL_DUR: return
    s0 = int(round(t_sec * MIX_SR))
    s1 = min(nsamp, s0 + len(arr))
    if s1 > s0:
        mix[s0:s1] += arr[:s1 - s0]

sfx_paper = load_sfx("paper", -16.5)
sfx_whip = load_sfx("whip", -15.5)
sfx_stamp = load_sfx("stamp", -11.5)
sfx_boom = load_sfx("boom", -10.5)
sfx_pen = load_sfx("pen", -15.5)
sfx_string = load_sfx("string", -16.0)
sfx_carriage = load_sfx("carriage", -21.0)
sfx_plane = load_sfx("plane", -19.0)
sfx_tick = load_sfx("tick", -22.0)
keys = [load_sfx(f"key{k}", -20.5) for k in range(4)]

ch_starts = {0, 5, 13, 20, 28, 36, 40, 45, 53}
stamp_scenes = {16, 24, 34, 38, 43, 53}
plane_scenes = {0, 17, 27, 28, 32}
boom_scenes = {4, 31, 53}
pen_scenes = {13, 26, 35, 38, 42, 47, 50}
stat_scenes = {14, 18, 24, 42, 44}

for i, sc in enumerate(SCENES):
    t0 = sc["t0"]
    if i in ch_starts and i > 0:
        place(sfx_whip, max(0.0, t0 - 0.18))
    place(sfx_paper, t0 + 0.08)
    for ci in range(6):
        place(keys[(i + ci) % 4], t0 + 0.30 + ci * 0.055)
    if i in ch_starts: place(sfx_carriage, t0 + 0.92)
    if i in stamp_scenes: place(sfx_stamp, t0 + min(2.4, sc["dur"] * 0.38))
    if i in boom_scenes: place(sfx_boom, t0 + min(1.8, sc["dur"] * 0.25))
    if i in plane_scenes: place(sfx_plane, t0 + 0.2)
    if i in pen_scenes: place(sfx_pen, t0 + min(1.4, sc["dur"] * 0.25))
    if i in (44, 49, 52): place(sfx_string, t0 + 1.0)
    if i in stat_scenes:
        for tk in range(5): place(sfx_tick, t0 + 1.6 + tk * 0.12)

mix = np.clip(mix, -0.99, 0.99)
raw_mix = os.path.join(VID_DIR, "vo", "mix_fixed2_raw.wav")
with wave.open(raw_mix, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(MIX_SR)
    w.writeframes((mix * 32767.0).astype(np.int16).tobytes())

subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", raw_mix,
                "-af", "loudnorm=I=-17:TP=-1.5:LRA=11",
                "-c:a", "pcm_s16le", "-ar", str(MIX_SR), OUT_MIX], check=True)
print(f"Wrote shifted normalized mix_fixed2.wav ({TOTAL_DUR:.2f}s, -17 LUFS, NO projector noise)")
