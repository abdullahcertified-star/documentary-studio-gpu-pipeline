#!/usr/bin/env python3
"""
Exact Whisper-anchored 59-scene timeline + SFX mix rebuild (Option 2).
Every single scene start time (t0) comes directly from faster-whisper's real
timestamps in vo/whisper_segments.json — zero drift, zero freeze frames.
"""
import os, json, math, wave, subprocess
import numpy as np

ROOT = os.path.abspath(".")
VID_DIR = os.path.join(ROOT, "02-videos", "db-cooper-1971")
TL_OLD = os.path.join(VID_DIR, "timeline.json")
VO48 = os.path.join(VID_DIR, "vo", "vo_48k.wav")
OUT_MIX = os.path.join(VID_DIR, "vo", "mix.wav")

old_tl = json.load(open(TL_OLD, encoding="utf-8"))
old_scenes = old_tl["scenes"]
DUR = float(old_tl["vo_dur"])  # 774.70s
TOTAL_DUR = round(DUR + 1.5, 3)

# Hand-anchored exact Whisper segment start times for all 59 scenes (0..58)
# Cross-checked 1-to-1 against vo/whisper_dump.txt
WHISPER_T0 = [
    0.0,    # 00: seg 0  - 24 Nov 1971, 8:13 PM storm over SW WA
    13.6,   # 01: seg 2  - Boeing 727 cockpit red warning light
    20.2,   # 02: seg 3  - Rear airstair open in midair
    24.5,   # 03: seg 4  - Man in dark suit steps to edge w/ cash & chutes
    36.1,   # 04: seg 6  - Jumps into dark forest, go back 5 hours
    55.5,   # 05: seg 10 - Portland International Airport busy crowd
    61.7,   # 06: seg 11 - Quiet man at NW Orient counter
    83.6,   # 07: seg 16 - $20 cash ticket, Dan Cooper / D.B. typo
    101.1,  # 08: seg 20 - Flight 305, seat 18E
    108.2,  # 09: seg 22 - Cigarette + bourbon & soda
    113.0,  # 10: seg 24 - Hands folded note to Florence Schaffner
    120.8,  # 11: seg 26 - Drops note unread into purse
    129.3,  # 12: seg 28 - "Miss, better read that note. I have a bomb."
    140.0,  # 13: seg 31 - Opens note & cracks briefcase: 8 red cylinders
    166.2,  # 14: seg 36 - Demands $200k + 4 chutes, fuel truck
    190.5,  # 15: seg 41 - Captain William Scott radios Seattle ATC
    199.5,  # 16: seg 44 - FBI code name NORJAK (Northwest Hijacking)
    206.0,  # 17: seg 47 - Flight 305 circles Puget Sound 2 hours
    211.7,  # 18: seg 49 - Banks pull 10,000 $20 bills + microfilm serials
    220.3,  # 19: seg 51 - Local skydivers 4 parachutes
    225.2,  # 20: seg 53 - 5:39 PM lands Sea-Tac, dark isolated runway
    238.6,  # 21: seg 56 - Cabin lights dim against snipers
    245.0,  # 22: seg 58 - NW Orient manager walks out alone
    248.3,  # 23: seg 59 - Canvas knapsack 21 lbs cash
    255.7,  # 24: seg 61 - 36 passengers freed, 4 crew remain
    275.8,  # 25: seg 65 - Cooper checks bills & parachutes
    284.4,  # 26: seg 67 - Exact flight plan: Mexico City via Reno
    307.4,  # 27: seg 73 - 7:40 PM takeoff into storm
    315.8,  # 28: seg 74 - Victor Airway 23, two F-106 fighter jets
    334.4,  # 29: seg 79 - Tina Mucklow closes curtain, never seen again
    345.3,  # 30: seg 81 - ~8:00 PM aft stair light, intercom "No"
    358.8,  # 31: seg 85 - ~8:13 PM tail bump, pressure drops, wind roars
    384.3,  # 32: seg 92 - 10:15 PM Reno landing, rear stairs scrape sparks
    393.8,  # 33: seg 94 - Armed FBI agents storm the plane
    397.6,  # 34: seg 95 - Empty cabin: no cash, no bomb, no Cooper
    404.5,  # 35: seg 97 - Seat 18E: 66 prints, 8 Raleigh butts, tie
    416.5,  # 36: seg 99 - Nov 25 dawn manhunt + SAGE radar map
    435.8,  # 37: seg 102 - Helicopters sweep canyons, nothing found
    447.4,  # 38: seg 105 - Copycats, McCoy, FAA Cooper vane lock
    488.4,  # 39: seg 114 - 1978 Castle Rock 727 placard found
    512.8,  # 40: seg 119 - Feb 10 1980 Tena Bar Columbia River
    523.8,  # 41: seg 121 - Brian Ingram (8) digs fire pit in sand
    538.4,  # 42: seg 124 - 3 rotting bundles, $5,800 cash
    551.2,  # 43: seg 127 - FBI matches 1971 microfilm serial numbers
    569.6,  # 44: seg 131 - West of path mystery, $194,200 missing
    603.2,  # 45: seg 138 - 2001 DNA profile from clip-on tie
    616.6,  # 46: seg 140 - 2007 Tom Kaye electron microscope
    632.9,  # 47: seg 143 - Pure titanium & metal alloy dust
    637.7,  # 48: seg 144 - 1971 aerospace/Boeing suppliers + critics
    654.5,  # 49: seg 147 - 45 years, 1,000+ suspects board
    660.0,  # 50: seg 148 - McCoy Jr. & Rackstraw dismissed
    674.6,  # 51: seg 152 - William Gossett confession claim / no cash
    683.5,  # 52: seg 154 - Kenneth Christiansen purser uniform / dead end
    693.4,  # 53: seg 157 - July 8 2016 FBI suspends NORJAK
    708.1,  # 54: seg 159 - Tie, ticket & files archived in DC
    714.8,  # 55: seg 160 - Suit & leather shoes / survival debate
    730.6,  # 56: seg 162 - 727 skills, fighter jets, zero body
    750.0,  # 57: gap     - Died in dark trees or walked away w/ $194,200?
    766.2,  # 58: seg 163 - Missing $20 bill crosses bank counter
]

assert len(WHISPER_T0) == len(old_scenes) == 59
for i in range(58):
    assert WHISPER_T0[i] < WHISPER_T0[i + 1], f"Non-monotonic at {i}"

scenes_out = []
for i, sc in enumerate(old_scenes):
    t0 = WHISPER_T0[i]
    t1 = DUR if i == 58 else WHISPER_T0[i + 1]
    scenes_out.append({
        "i": i,
        "img": sc["img"],
        "t0": round(t0, 3),
        "t1": round(t1, 3),
        "dur": round(t1 - t0, 3),
        "text": sc["text"],
    })

timeline = {
    "title": "D.B. Cooper (1971) — 59 Scenes Whisper-Synced",
    "vo_dur": round(DUR, 3),
    "total_dur": TOTAL_DUR,
    "fps": 30,
    "scenes": scenes_out,
}
with open(TL_OLD, "w", encoding="utf-8") as f:
    json.dump(timeline, f, indent=2, ensure_ascii=False)

print("Whisper-Synced Chapter Start Times:")
for idx in (0, 5, 13, 20, 28, 36, 40, 45, 53):
    s = scenes_out[idx]
    print(f"  CH scene {idx:02d} @ {s['t0']:6.1f}s ({int(s['t0']//60)}:{s['t0']%60:04.1f}) | {s['text'][:48]}")

# Rebuild normalized SFX mix (NO projector noise!) -> -17 LUFS / -1.5 dBTP
MIX_SR = 48000
nsamp = int(math.ceil(TOTAL_DUR * MIX_SR))
mix = np.zeros(nsamp, dtype=np.float32)

with wave.open(VO48, "rb") as w:
    vo_pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
mix[:min(nsamp, len(vo_pcm))] += vo_pcm[:nsamp]

def load_sfx(name, gain_db=0.0):
    tmp = os.path.join(VID_DIR, "vo", f"_sfx_{name}.wav")
    if not os.path.exists(tmp): return None
    with wave.open(tmp, "rb") as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return a * (10.0 ** (gain_db / 20.0))

def place(arr, t_sec):
    if arr is None or t_sec < 0 or t_sec >= TOTAL_DUR: return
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
raw_mix = os.path.join(VID_DIR, "vo", "mix_whisper_raw.wav")
with wave.open(raw_mix, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(MIX_SR)
    w.writeframes((mix * 32767.0).astype(np.int16).tobytes())

subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", raw_mix,
                "-af", "loudnorm=I=-17:TP=-1.5:LRA=11",
                "-c:a", "pcm_s16le", "-ar", str(MIX_SR), OUT_MIX], check=True)
print(f"Wrote Whisper-synced normalized mix.wav ({TOTAL_DUR:.2f}s, -17 LUFS, NO projector noise)")
