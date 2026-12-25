#!/usr/bin/env python3
"""
Upgrade D.B. Cooper (1971) from 50 -> 59 synced scenes by adding the 9 newly
generated archival visuals across Chapters 8 & 9.
Rebuilds timeline.json (exact pause-snapped line-by-line sync) and mix.wav.
"""
import os, re, json, math, wave, subprocess
import numpy as np
from PIL import Image

ROOT = os.path.abspath(".")
ART_DIR = r"C:\Users\Abdullah_\.gemini\antigravity\brain\0815e138-c4a6-42dc-b954-14a9560a3727"
WAV_SRC = r"D:\wav\Generated Audio December 25, 2026 - 11_42PM.wav"
VID_DIR = os.path.join(ROOT, "02-videos", "db-cooper-1971")
PUB_DIR = os.path.join(ROOT, "00-setup", "engine", "public", "db-cooper-1971")
SFX_DIR = os.path.join(ROOT, "00-setup", "engine", "public", "sfx")
SCRIPT_TXT = os.path.join(VID_DIR, "script_spoken_roman_urdu.txt")
SILENCE_TXT = os.path.join(VID_DIR, "vo", "silence.txt")

# Copy 9 new generated images to public/db-cooper-1971/
EXTRAS = {
    "ch8_dna_lab.jpg": "ch8_dna_lab_1798225510943.jpg",
    "ch8_titanium_hangar.jpg": "1971_titanium_aerospace_hangar_1798225517059.jpg",
    "ch8_mccoy_desk.jpg": "db_cooper_1972_desk_evidence_1798225514083.jpg",
    "ch8_gossett_lockbox.jpg": "attic_lockbox_evidence_1798225513990.jpg",
    "ch8_christiansen_locker.jpg": "1971_purser_locker_room_1798225524073.jpg",
    "ch9_fbi_podium_2016.jpg": "seattle_press_briefing_2016_1798225518251.jpg",
    "ch9_forest_shoes.jpg": "pnw_forest_shoes_documentary_1798225513744.jpg",
    "ch9_cascades_canyons.jpg": "cascades_aerial_documentary_1798225514554.jpg",
    "ch9_bank_bill_noir.jpg": "vintage_1969_20_dollar_bill_noir_1798225523520.jpg",
}
print("Copying 9 new Ch8/Ch9 archival images -> public/db-cooper-1971/ ...")
for dst_name, src_name in EXTRAS.items():
    im = Image.open(os.path.join(ART_DIR, src_name)).convert("RGB").resize((1344, 756), Image.LANCZOS)
    im.save(os.path.join(PUB_DIR, dst_name), "JPEG", quality=94, optimize=True)
print("  Done copying 9 images.")

# Exact 59-scene mapping: (img_filename, start_line_0based, end_line_0based_incl)
PLAN = [
    ("scene_01.jpg", 0, 1),       # 00: 24 Nov 1971, 8:13 PM storm over SW WA
    ("scene_02.jpg", 2, 2),       # 01: Cockpit red warning light
    ("scene_03.jpg", 3, 3),       # 02: Rear airstair open in midair
    ("scene_04.jpg", 4, 5),       # 03: Man in suit steps to edge w/ cash & chutes
    ("scene_05.jpg", 6, 9),       # 04: Jumps into dark forest, go back 5 hours
    ("scene_06.jpg", 10, 10),     # 05: Portland Int'l Airport busy crowd
    ("scene_07.jpg", 11, 14),     # 06: Quiet man at NW Orient counter
    ("scene_08.jpg", 15, 17),     # 07: $20 cash ticket, Dan Cooper / D.B. typo
    ("scene_09.jpg", 18, 18),     # 08: Boards Flight 305, seat 18E
    ("scene_10.jpg", 19, 19),     # 09: Cigarette + bourbon & soda
    ("scene_11.jpg", 20, 20),     # 10: Hands folded note to Florence Schaffner
    ("scene_12.jpg", 21, 21),     # 11: Drops note unread into purse
    ("scene_13.jpg", 22, 23),     # 12: "Miss, behtar hoga... bomb hai."
    ("scene_14.jpg", 24, 28),     # 13: Cracks open briefcase: 8 red cylinders
    ("scene_15.jpg", 29, 33),     # 14: Demands $200k + 4 chutes, radio ATC
    ("scene_16.jpg", 34, 34),     # 15: Seattle ATC radar
    ("scene_17.jpg", 35, 35),     # 16: FBI code name NORJAK
    ("scene_18.jpg", 36, 36),     # 17: Flight 305 circles Puget Sound
    ("scene_19.jpg", 37, 37),     # 18: Banks pull 10,000 $20 bills + microfilm
    ("scene_20.jpg", 38, 38),     # 19: Local skydivers 4 parachutes
    ("scene_21.jpg", 39, 40),     # 20: 5:39 PM lands Sea-Tac, dark runway
    ("scene_22.jpg", 41, 41),     # 21: Cabin lights dim against snipers
    ("scene_23.jpg", 42, 42),     # 22: NW Orient manager walks out alone
    ("scene_24.jpg", 43, 43),     # 23: Canvas knapsack 21 lbs cash
    ("scene_25.jpg", 44, 47),     # 24: 36 passengers freed, 4 crew stay
    ("scene_26.jpg", 48, 49),     # 25: Cooper checks bills & straps harness
    ("scene_27.jpg", 50, 54),     # 26: Exact flight plan: Mexico City via Reno
    ("scene_28.jpg", 55, 55),     # 27: 7:40 PM takeoff into storm
    ("scene_29.jpg", 56, 58),     # 28: Victor Airway 23, F-106 fighters
    ("scene_30.jpg", 59, 60),     # 29: Tina Mucklow closes curtain
    ("scene_31.jpg", 61, 63),     # 30: ~8:00 PM aft stair light, "Nahi"
    ("scene_32.jpg", 64, 67),     # 31: ~8:13 PM tail bump, pressure drops
    ("scene_33.jpg", 68, 69),     # 32: 10:15 PM Reno landing sparks
    ("scene_34.jpg", 70, 70),     # 33: Armed FBI storm the plane
    ("scene_35.jpg", 71, 72),     # 34: Cabin completely empty
    ("scene_36.jpg", 73, 73),     # 35: 66 prints, 8 Raleigh butts, clip-on tie
    ("scene_37.jpg", 74, 76),     # 36: Nov 25 dawn manhunt + SAGE radar
    ("scene_38.jpg", 77, 78),     # 37: Helicopters sweep canyons
    ("scene_39.jpg", 79, 86),     # 38: Copycats, McCoy, FAA Cooper vane lock
    ("scene_40.jpg", 87, 90),     # 39: 1978 Castle Rock 727 placard
    ("scene_41.jpg", 91, 92),     # 40: Feb 10 1980 Tena Bar Columbia River
    ("scene_42.jpg", 93, 95),     # 41: Brian Ingram (8) digs fire pit
    ("scene_43.jpg", 96, 97),     # 42: 3 rotting bundles, $5,800 cash
    ("scene_44.jpg", 98, 101),    # 43: FBI matches 1971 microfilm serials
    ("scene_45.jpg", 102, 108),   # 44: West of path mystery, $194,200 missing
    # --- EXPANDED CHAPTER 8 (8 unique scenes!) ---
    ("ch8_dna_lab.jpg", 109, 110),           # 45: 2001 DNA profile from clip-on tie
    ("scene_46.jpg", 111, 112),              # 46: 2007 Tom Kaye electron microscope
    ("scene_47.jpg", 113, 113),              # 47: Pure titanium & metal alloy dust
    ("ch8_titanium_hangar.jpg", 114, 116),   # 48: 1971 aerospace/Boeing suppliers + critics
    ("scene_48.jpg", 117, 117),              # 49: 45 years, 1,000+ suspects board
    ("ch8_mccoy_desk.jpg", 118, 119),        # 50: McCoy Jr. & Rackstraw dismissed
    ("ch8_gossett_lockbox.jpg", 120, 120),   # 51: Gossett confession claim / no cash
    ("ch8_christiansen_locker.jpg", 121, 122), # 52: Christiansen purser uniform / dead end
    # --- EXPANDED CHAPTER 9 (6 unique scenes!) ---
    ("ch9_fbi_podium_2016.jpg", 123, 124),   # 53: July 8 2016 FBI suspends NORJAK
    ("scene_49.jpg", 125, 125),              # 54: Tie, ticket & files archived in DC
    ("ch9_forest_shoes.jpg", 126, 127),      # 55: Dress shoes in rain / survival debate
    ("ch9_cascades_canyons.jpg", 128, 130),  # 56: 727 skills, fighter jets, zero body
    ("scene_50.jpg", 131, 131),              # 57: Died in trees or $194,200?
    ("ch9_bank_bill_noir.jpg", 132, 132),    # 58: Final missing $20 bill on bank counter
]

with wave.open(WAV_SRC, "rb") as w:
    sr = w.getframerate()
    dur = w.getnframes() / float(sr)

raw_sil = open(SILENCE_TXT, "rb").read()
txt = raw_sil.decode("utf-16", errors="ignore") if raw_sil[:2] in (b"\xff\xfe", b"\xfe\xff") else raw_sil.decode("utf-8", errors="ignore")
pauses = [(float(m.group(1)), float(m.group(2)), 0.5*(float(m.group(1))+float(m.group(2))))
          for m in re.finditer(r"silence_start:\s*([0-9.]+).*?silence_end:\s*([0-9.]+)", txt, re.S)]

lines = [ln.strip() for ln in open(SCRIPT_TXT, encoding="utf-8") if ln.strip()]
assert PLAN[-1][2] == len(lines) - 1, f"Last line mismatch: {PLAN[-1][2]} vs {len(lines)-1}"

def line_weight(ln):
    base = len(re.sub(r"\s+", "", ln))
    return base + ln.count(".") * 22 + ln.count("?") * 22 + ln.count(",") * 9 + 12

weights = [sum(line_weight(lines[k]) for k in range(a, b + 1)) for _, a, b in PLAN]
total_w = float(sum(weights))
cum = 0.0
raw_cuts = [0.0]
for w in weights[:-1]:
    cum += w
    raw_cuts.append(dur * (cum / total_w))
raw_cuts.append(dur)

N = len(PLAN)
snapped = [0.0]
for i in range(1, N):
    target = raw_cuts[i]
    min_t = snapped[-1] + 4.5
    max_t = dur - (N - i) * 4.5
    best = target
    best_score = 999.0
    for s0, s1, mid in pauses:
        if mid < min_t or mid > max_t:
            continue
        d = abs(mid - target)
        plen = s1 - s0
        if d <= 5.5:
            score = d - min(1.5, plen) * 1.15
            if score < best_score:
                best_score = score
                best = s1 - 0.08
    snapped.append(round(max(min_t, min(max_t, best)), 3))
snapped.append(round(dur, 3))

scenes_out = []
for i, (img_name, a, b) in enumerate(PLAN):
    t0, t1 = snapped[i], snapped[i + 1]
    scenes_out.append({
        "i": i, "img": img_name, "t0": t0, "t1": t1, "dur": round(t1 - t0, 3),
        "text": " ".join(lines[k] for k in range(a, b + 1)),
    })

timeline = {"title": "D.B. Cooper (1971) — 59 Scenes", "vo_dur": round(dur, 3),
            "total_dur": round(dur + 1.5, 3), "fps": 30, "scenes": scenes_out}
with open(os.path.join(VID_DIR, "timeline.json"), "w", encoding="utf-8") as f:
    json.dump(timeline, f, indent=2, ensure_ascii=False)
print(f"Wrote 59-scene timeline.json (Ch8-9 scenes: {len(scenes_out)-45} scenes, avg dur={(dur-snapped[45])/14:.1f}s)")

# Mix SFX (NO projector rattle!) -> -17 LUFS / -1.5 dBTP
MIX_SR = 48000
total_dur = dur + 1.5
nsamp = int(math.ceil(total_dur * MIX_SR))
mix = np.zeros(nsamp, dtype=np.float32)

vo48 = os.path.join(VID_DIR, "vo", "vo_48k.wav")
if not os.path.exists(vo48):
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", WAV_SRC,
                    "-ac", "1", "-ar", str(MIX_SR), "-c:a", "pcm_s16le", vo48], check=True)
with wave.open(vo48, "rb") as w:
    vo_pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
mix[:len(vo_pcm)] += vo_pcm

def load_sfx(name, gain_db=0.0):
    p = os.path.join(SFX_DIR, f"{name}.wav")
    if not os.path.exists(p): return None
    tmp = os.path.join(VID_DIR, "vo", f"_sfx_{name}.wav")
    if not os.path.exists(tmp):
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", p,
                        "-ac", "1", "-ar", str(MIX_SR), "-c:a", "pcm_s16le", tmp], check=True)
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
print(f"Wrote normalized 59-scene mix.wav ({total_dur:.2f}s, -17 LUFS, NO projector noise)")
