#!/usr/bin/env python3
"""
Apply exact DP forced-pause line timestamps (line_timestamps_dp.json) to the
59-scene D.B. Cooper timeline and rebuild SFX mix.wav (NO projector noise).
"""
import os, json, math, wave, subprocess
import numpy as np

ROOT = os.path.abspath(".")
VID_DIR = os.path.join(ROOT, "02-videos", "db-cooper-1971")
SFX_DIR = os.path.join(ROOT, "00-setup", "engine", "public", "sfx")
WAV_SRC = r"D:\wav\Generated Audio December 25, 2026 - 11_42PM.wav"

dp_lines = json.load(open(os.path.join(VID_DIR, "line_timestamps_dp.json"), encoding="utf-8"))
PLAN = [
    ("scene_01.jpg", 0, 1), ("scene_02.jpg", 2, 2), ("scene_03.jpg", 3, 3),
    ("scene_04.jpg", 4, 5), ("scene_05.jpg", 6, 9), ("scene_06.jpg", 10, 10),
    ("scene_07.jpg", 11, 14), ("scene_08.jpg", 15, 17), ("scene_09.jpg", 18, 18),
    ("scene_10.jpg", 19, 19), ("scene_11.jpg", 20, 20), ("scene_12.jpg", 21, 21),
    ("scene_13.jpg", 22, 23), ("scene_14.jpg", 24, 28), ("scene_15.jpg", 29, 33),
    ("scene_16.jpg", 34, 34), ("scene_17.jpg", 35, 35), ("scene_18.jpg", 36, 36),
    ("scene_19.jpg", 37, 37), ("scene_20.jpg", 38, 38), ("scene_21.jpg", 39, 40),
    ("scene_22.jpg", 41, 41), ("scene_23.jpg", 42, 42), ("scene_24.jpg", 43, 43),
    ("scene_25.jpg", 44, 47), ("scene_26.jpg", 48, 49), ("scene_27.jpg", 50, 54),
    ("scene_28.jpg", 55, 55), ("scene_29.jpg", 56, 58), ("scene_30.jpg", 59, 60),
    ("scene_31.jpg", 61, 63), ("scene_32.jpg", 64, 67), ("scene_33.jpg", 68, 69),
    ("scene_34.jpg", 70, 70), ("scene_35.jpg", 71, 72), ("scene_36.jpg", 73, 73),
    ("scene_37.jpg", 74, 76), ("scene_38.jpg", 77, 78), ("scene_39.jpg", 79, 86),
    ("scene_40.jpg", 87, 90), ("scene_41.jpg", 91, 92), ("scene_42.jpg", 93, 95),
    ("scene_43.jpg", 96, 97), ("scene_44.jpg", 98, 101), ("scene_45.jpg", 102, 108),
    ("ch8_dna_lab.jpg", 109, 110), ("scene_46.jpg", 111, 112), ("scene_47.jpg", 113, 113),
    ("ch8_titanium_hangar.jpg", 114, 116), ("scene_48.jpg", 117, 117),
    ("ch8_mccoy_desk.jpg", 118, 119), ("ch8_gossett_lockbox.jpg", 120, 120),
    ("ch8_christiansen_locker.jpg", 121, 122), ("ch9_fbi_podium_2016.jpg", 123, 124),
    ("scene_49.jpg", 125, 125), ("ch9_forest_shoes.jpg", 126, 127),
    ("ch9_cascades_canyons.jpg", 128, 130), ("scene_50.jpg", 131, 131),
    ("ch9_bank_bill_noir.jpg", 132, 132),
]

with wave.open(WAV_SRC, "rb") as w:
    dur = w.getnframes() / float(w.getframerate())

scenes_out = []
for i, (img_name, a, b) in enumerate(PLAN):
    # Start right before first word of line a (0.0 for scene 0), end right before next scene starts
    t0 = 0.0 if i == 0 else max(0.0, dp_lines[a]["t0"] - 0.08)
    t1 = dur if i == len(PLAN) - 1 else max(t0 + 0.5, dp_lines[PLAN[i + 1][1]]["t0"] - 0.08)
    scenes_out.append({
        "i": i, "img": img_name, "t0": round(t0, 3), "t1": round(t1, 3),
        "dur": round(t1 - t0, 3),
        "text": " ".join(dp_lines[k]["text"] for k in range(a, b + 1)),
    })

timeline = {"title": "D.B. Cooper (1971) — 59 Scenes DP-Synced", "vo_dur": round(dur, 3),
            "total_dur": round(dur + 1.5, 3), "fps": 30, "scenes": scenes_out}
with open(os.path.join(VID_DIR, "timeline.json"), "w", encoding="utf-8") as f:
    json.dump(timeline, f, indent=2, ensure_ascii=False)

print("Chapter Start Times (EXACT DP SYNC):")
for idx in (0, 5, 13, 20, 28, 36, 40, 45, 53):
    s = scenes_out[idx]
    print(f"  Scene {idx:02d} @ {s['t0']:6.2f}s ({s['t0']/60:.2f}m) | {s['text'][:52]}")

# Rebuild SFX mix (NO projector rattle!) -> -17 LUFS / -1.5 dBTP
MIX_SR = 48000
total_dur = dur + 1.5
nsamp = int(math.ceil(total_dur * MIX_SR))
mix = np.zeros(nsamp, dtype=np.float32)

vo48 = os.path.join(VID_DIR, "vo", "vo_48k.wav")
with wave.open(vo48, "rb") as w:
    vo_pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
mix[:len(vo_pcm)] += vo_pcm

def load_sfx(name, gain_db=0.0):
    tmp = os.path.join(VID_DIR, "vo", f"_sfx_{name}.wav")
    if not os.path.exists(tmp): return None
    with wave.open(tmp, "rb") as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return a * (10.0 ** (gain_db / 20.0))

def place(arr, t_sec):
    if arr is None or t_sec < 0: return
    s0 = int(round(t_sec * MIX_SR))
    if s0 >= nsamp: return
    s1 = min(nsamp, s0 + len(arr))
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

for i, sc in enumerate(scenes_out):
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
raw_mix = os.path.join(VID_DIR, "vo", "mix_raw.wav")
with wave.open(raw_mix, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(MIX_SR)
    w.writeframes((mix * 32767.0).astype(np.int16).tobytes())

out_mix = os.path.join(VID_DIR, "vo", "mix.wav")
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", raw_mix,
                "-af", "loudnorm=I=-17:TP=-1.5:LRA=11",
                "-c:a", "pcm_s16le", "-ar", str(MIX_SR), out_mix], check=True)
print(f"Wrote DP-synced normalized mix.wav ({total_dur:.2f}s, -17 LUFS)")
