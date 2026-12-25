#!/usr/bin/env python3
"""
Prep D.B. Cooper (1971) assets, exact line-by-line silence-snapped timeline,
historical 1971 Pacific Northwest map JSON, and SFX-mixed audio (NO projector noise).
"""
import os, re, json, math, wave, subprocess
import numpy as np
from PIL import Image

ROOT = os.path.abspath(".")
WAV_SRC = r"D:\wav\Generated Audio December 25, 2026 - 11_42PM.wav"
IMG_DIR = r"D:\wav"
VID_DIR = os.path.join(ROOT, "02-videos", "db-cooper-1971")
PUB_DIR = os.path.join(ROOT, "00-setup", "engine", "public", "db-cooper-1971")
SFX_DIR = os.path.join(ROOT, "00-setup", "engine", "public", "sfx")
SCRIPT_TXT = os.path.join(VID_DIR, "script_spoken_roman_urdu.txt")
SILENCE_TXT = os.path.join(VID_DIR, "vo", "silence.txt")
GEOJSON = os.path.join(ROOT, "01-assets", "maps", "world_1960.geojson")

os.makedirs(PUB_DIR, exist_ok=True)
os.makedirs(os.path.join(VID_DIR, "vo"), exist_ok=True)

# Exact 50-scene line mapping (0-indexed inclusive line ranges from script_spoken_roman_urdu.txt)
SCENE_LINES = [
    (0, 1),     # 00: 24 Nov 1971, 8:13 PM storm over SW WA
    (2, 2),     # 01: Cockpit red warning light
    (3, 3),     # 02: Rear airstair open in midair
    (4, 5),     # 03: Man in suit steps to edge w/ cash & chutes
    (6, 9),     # 04: Jumps into dark forest, go back 5 hours
    (10, 10),   # 05: Portland Int'l Airport busy crowd
    (11, 14),   # 06: Quiet man at NW Orient counter
    (15, 17),   # 07: $20 cash ticket, Dan Cooper / D.B. typo
    (18, 18),   # 08: Boards Flight 305, seat 18E
    (19, 19),   # 09: Cigarette + bourbon & soda
    (20, 20),   # 10: Hands folded note to Florence Schaffner
    (21, 21),   # 11: Drops note unread into purse
    (22, 23),   # 12: "Miss, behtar hoga... bomb hai."
    (24, 28),   # 13: Cracks open briefcase: 8 red cylinders, wires, battery
    (29, 33),   # 14: Demands $200k + 4 chutes, Captain Scott radios ATC
    (34, 34),   # 15: Seattle ATC radar
    (35, 35),   # 16: FBI code name NORJAK
    (36, 36),   # 17: Flight 305 circles Puget Sound for 2 hrs
    (37, 37),   # 18: Banks pull 10,000 $20 bills + microfilm serials
    (38, 38),   # 19: Local skydivers 4 parachutes
    (39, 40),   # 20: 5:39 PM lands Sea-Tac, dark isolated runway
    (41, 41),   # 21: Cabin lights dim against snipers
    (42, 42),   # 22: NW Orient manager walks out alone
    (43, 43),   # 23: Canvas knapsack 21 lbs cash
    (44, 47),   # 24: 36 passengers walk down front stairs, 4 crew stay
    (48, 49),   # 25: Cooper checks bills & straps parachute harness
    (50, 54),   # 26: Exact flight plan: Mexico City via Reno, <10k ft
    (55, 55),   # 27: 7:40 PM takeoff into storm
    (56, 58),   # 28: Victor Airway 23, two F-106 fighter jets trail unseen
    (59, 60),   # 29: Tina Mucklow closes curtain, never seen again
    (61, 63),   # 30: ~8:00 PM aft stair light, intercom "Nahi"
    (64, 67),   # 31: ~8:13 PM tail bump, pressure drops, wind roars
    (68, 69),   # 32: 10:15 PM Reno landing, stairs scrape sparks
    (70, 70),   # 33: Armed FBI storm the plane
    (71, 72),   # 34: Cabin completely empty
    (73, 73),   # 35: 66 prints, 8 Raleigh butts, J.C. Penney clip-on tie
    (74, 76),   # 36: Nov 25 dawn manhunt Ariel & Lake Merwin + SAGE radar
    (77, 78),   # 37: Helicopters sweep canyons, nothing found
    (79, 86),   # 38: Copycats, Richard McCoy, FAA Cooper vane lock
    (87, 90),   # 39: 1978 Castle Rock hunter finds 727 placard
    (91, 92),   # 40: Feb 10 1980 Tena Bar Columbia River
    (93, 95),   # 41: Brian Ingram (8) digs fire pit in sand
    (96, 97),   # 42: 3 rotting bundles, $5,800 cash
    (98, 101),  # 43: FBI matches 1971 microfilm serials
    (102, 108), # 44: Tena Bar west of radar path, Lewis River flood theory, $194,200 missing
    (109, 111), # 45: 2001 DNA + 2007 Tom Kaye electron microscope
    (112, 116), # 46: >100k particles, pure titanium aerospace clue + critics
    (117, 122), # 47: 1,000+ suspects vetted (McCoy, Rackstraw, Gossett, Christiansen)
    (123, 125), # 48: July 8 2016 FBI suspends NORJAK, files archived in DC
    (126, 132), # 49: Died in storm or walked away w/ $194,200?
]

# Step 1: Copy all 50 images to engine public folder
print("Copying 50 images from D:\\wav -> public/db-cooper-1971/ ...")
for i in range(50):
    src = os.path.join(IMG_DIR, f"input_file_{i}.png")
    dst = os.path.join(PUB_DIR, f"scene_{i+1:02d}.jpg")
    im = Image.open(src).convert("RGB")
    im.save(dst, "JPEG", quality=94, optimize=True)
print("  Done copying 50 images.")

# Step 2: Inspect WAV duration and parse silence pauses
with wave.open(WAV_SRC, "rb") as w:
    sr = w.getframerate()
    nframes = w.getnframes()
    dur = nframes / float(sr)
print(f"Voiceover WAV: {sr} Hz, {dur:.2f}s ({dur/60:.2f} min)")

pauses = []
raw_sil = open(SILENCE_TXT, "rb").read()
txt = raw_sil.decode("utf-16", errors="ignore") if raw_sil[:2] in (b"\xff\xfe", b"\xfe\xff") else raw_sil.decode("utf-8", errors="ignore")
for m in re.finditer(r"silence_start:\s*([0-9.]+).*?silence_end:\s*([0-9.]+)", txt, re.S):
    s0, s1 = float(m.group(1)), float(m.group(2))
    pauses.append((s0, s1, 0.5 * (s0 + s1)))
print(f"Parsed {len(pauses)} silence intervals.")

# Step 3: Exact line-by-line proportional alignment snapped to nearest pause
with open(SCRIPT_TXT, "r", encoding="utf-8") as f:
    lines = [ln.strip() for ln in f.readlines() if ln.strip()]
print(f"Loaded {len(lines)} spoken script lines.")
assert SCENE_LINES[-1][1] == len(lines) - 1, f"Last line index mismatch: {SCENE_LINES[-1][1]} vs {len(lines)-1}"

def line_weight(ln):
    # Weight by spoken chars + realistic Google AI Studio dramatic pause weights
    base = len(re.sub(r"\s+", "", ln))
    return base + ln.count(".") * 22 + ln.count("?") * 22 + ln.count(",") * 9 + 12

weights = [sum(line_weight(lines[k]) for k in range(a, b + 1)) for a, b in SCENE_LINES]
total_w = float(sum(weights))
cum = 0.0
raw_cuts = [0.0]
for w in weights[:-1]:
    cum += w
    raw_cuts.append(dur * (cum / total_w))
raw_cuts.append(dur)

# Snap interior cuts to nearest NATURAL SENTENCE PAUSE (strongly preferring >= 0.45s pauses!)
snapped = [0.0]
for i in range(1, 50):
    target = raw_cuts[i]
    min_t = snapped[-1] + 4.8
    max_t = dur - (50 - i) * 4.8
    best = target
    best_score = 999.0
    for s0, s1, mid in pauses:
        if mid < min_t or mid > max_t:
            continue
        d = abs(mid - target)
        plen = s1 - s0
        if d <= 5.5:
            # Reward longer natural sentence pauses over tiny mid-phrase breaths
            score = d - min(1.5, plen) * 1.15
            if score < best_score:
                best_score = score
                best = s1 - 0.08  # Cut right before next spoken word starts!
    snapped.append(round(max(min_t, min(max_t, best)), 3))
snapped.append(round(dur, 3))

scenes_out = []
for i in range(50):
    t0, t1 = snapped[i], snapped[i + 1]
    scenes_out.append({
        "i": i,
        "img": f"scene_{i+1:02d}.jpg",
        "t0": t0,
        "t1": t1,
        "dur": round(t1 - t0, 3),
        "text": " ".join(lines[k] for k in range(SCENE_LINES[i][0], SCENE_LINES[i][1] + 1)),
    })

timeline = {
    "title": "D.B. Cooper (1971)",
    "vo_dur": round(dur, 3),
    "total_dur": round(dur + 1.5, 3),
    "fps": 30,
    "scenes": scenes_out,
}
with open(os.path.join(VID_DIR, "timeline.json"), "w", encoding="utf-8") as f:
    json.dump(timeline, f, indent=2, ensure_ascii=False)
print(f"Wrote timeline.json (50 scenes, min={min(s['dur'] for s in scenes_out):.2f}s, max={max(s['dur'] for s in scenes_out):.2f}s)")

# Step 4: Build Pacific Northwest 1971 map JSON from world_1960.geojson
print("Building Pacific Northwest map_1971.json ...")
with open(GEOJSON, "r", encoding="utf-8") as f:
    geo = json.load(f)

lon0, lon1 = -128.0, -112.0
lat_bot, lat_top = 37.5, 50.5
c = math.cos(math.radians(0.5 * (lat_bot + lat_top)))
k = 3840.0 / ((lon1 - lon0) * c)
mw = int(round((lon1 - lon0) * c * k))
mh = int(round((lat_top - lat_bot) * k))

def proj(lon, lat):
    return ((lon - lon0) * c * k, (lat_top - lat) * k)

def ring_to_path(ring):
    parts = []
    for idx, (lon, lat) in enumerate(ring):
        x, y = proj(lon, lat)
        parts.append(f"{'M' if idx == 0 else 'L'}{x:.1f},{y:.1f}")
    return "".join(parts) + "Z"

shapes = {}
for feat in geo.get("features", []):
    props = feat.get("properties", {})
    name = props.get("NAME") or props.get("name") or props.get("ADMIN") or "Region"
    if name not in ("United States", "United States of America", "Canada", "Mexico"):
        continue
    geom = feat.get("geometry", {})
    gtype = geom.get("type")
    coords = geom.get("coordinates", [])
    polys = [coords] if gtype == "Polygon" else (coords if gtype == "MultiPolygon" else [])
    d_str = []
    for poly in polys:
        if not poly:
            continue
        ring = poly[0]
        # Keep rings overlapping our bbox
        xs = [pt[0] for pt in ring]
        ys = [pt[1] for pt in ring]
        if max(xs) < lon0 - 1 or min(xs) > lon1 + 1 or max(ys) < lat_bot - 1 or min(ys) > lat_top + 1:
            continue
        d_str.append(ring_to_path(ring))
    if d_str:
        shapes[name] = " ".join(d_str)

map_data = {
    "w": mw,
    "h": mh,
    "proj": {"lon0": lon0, "lon1": lon1, "latBot": lat_bot, "latTop": lat_top, "c": c, "k": k},
    "shapes": shapes,
    "places": {
        "SEATTLE (SEA-TAC)": [-122.3088, 47.4502],
        "PORTLAND (PDX)": [-122.5975, 45.5887],
        "ARIEL DROP ZONE": [-122.58, 45.95],
        "CASTLE ROCK '78": [-122.63, 46.28],
        "TENA BAR '80": [-122.76, 45.78],
        "RENO, NEVADA": [-119.7681, 39.4991],
    },
}
with open(os.path.join(PUB_DIR, "map_1971.json"), "w", encoding="utf-8") as f:
    json.dump(map_data, f)
print(f"  Wrote map_1971.json ({mw}x{mh}, shapes={list(shapes.keys())})")

# Step 5: Mix clean documentary SFX (NO projector rattle!) under voiceover -> loudnorm -17 LUFS
print("Mixing SFX (no projector noise) under voiceover ...")
MIX_SR = 48000
tail = 1.5
total_dur = dur + tail
nsamp = int(math.ceil(total_dur * MIX_SR))
mix = np.zeros(nsamp, dtype=np.float32)

# Resample VO to 48k mono via ffmpeg
vo48 = os.path.join(VID_DIR, "vo", "vo_48k.wav")
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", WAV_SRC,
                "-ac", "1", "-ar", str(MIX_SR), "-c:a", "pcm_s16le", vo48], check=True)
with wave.open(vo48, "rb") as w:
    vo_pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
mix[:len(vo_pcm)] += vo_pcm

def load_sfx(name, gain_db=0.0):
    p = os.path.join(SFX_DIR, f"{name}.wav")
    if not os.path.exists(p):
        return None
    tmp = os.path.join(VID_DIR, "vo", f"_sfx_{name}.wav")
    if not os.path.exists(tmp):
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", p,
                        "-ac", "1", "-ar", str(MIX_SR), "-c:a", "pcm_s16le", tmp], check=True)
    with wave.open(tmp, "rb") as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return a * (10.0 ** (gain_db / 20.0))

def place(arr, t_sec):
    if arr is None or t_sec < 0:
        return
    s0 = int(round(t_sec * MIX_SR))
    if s0 >= nsamp:
        return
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

# Chapter start scene indices
ch_starts = {0, 5, 13, 20, 28, 36, 40, 45, 48}
stamp_scenes = {16: "NORJAK", 24: "RELEASED", 34: "VANISHED", 38: "COOPER VANE", 43: "MATCHED", 48: "SUSPENDED"}
plane_scenes = {0, 17, 27, 28, 32}
boom_scenes = {4, 31, 48}
pen_scenes = {13, 26, 35, 38, 42, 46}
stat_scenes = {18, 24, 42, 44, 46}

for i, sc in enumerate(scenes_out):
    t0 = sc["t0"]
    # Print drop / whip transition
    if i in ch_starts and i > 0:
        place(sfx_whip, max(0.0, t0 - 0.18))
    place(sfx_paper, t0 + 0.08)
    # Subtle typewriter key ticks on label reveal
    for c_i in range(6):
        k = keys[(i + c_i) % 4]
        place(k, t0 + 0.30 + c_i * 0.055)
    if i in ch_starts:
        place(sfx_carriage, t0 + 0.92)
    if i in stamp_scenes:
        place(sfx_stamp, t0 + min(2.4, sc["dur"] * 0.38))
    if i in boom_scenes:
        place(sfx_boom, t0 + min(1.8, sc["dur"] * 0.25))
    if i in plane_scenes:
        place(sfx_plane, t0 + 0.2)
    if i in pen_scenes:
        place(sfx_pen, t0 + min(1.4, sc["dur"] * 0.25))
    if i in (44, 47):
        place(sfx_string, t0 + 1.0)
    if i in stat_scenes:
        for tk in range(5):
            place(sfx_tick, t0 + 1.6 + tk * 0.12)

mix = np.clip(mix, -0.99, 0.99)
raw_mix = os.path.join(VID_DIR, "vo", "mix_raw.wav")
with wave.open(raw_mix, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(MIX_SR)
    w.writeframes((mix * 32767.0).astype(np.int16).tobytes())

out_mix = os.path.join(VID_DIR, "vo", "mix.wav")
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", raw_mix,
                "-af", "loudnorm=I=-17:TP=-1.5:LRA=11",
                "-c:a", "pcm_s16le", "-ar", str(MIX_SR), out_mix], check=True)
print(f"Wrote normalized mix.wav ({total_dur:.2f}s, -17 LUFS, NO projector noise)")
