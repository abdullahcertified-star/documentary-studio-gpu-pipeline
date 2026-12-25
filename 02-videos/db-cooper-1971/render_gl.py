#!/usr/bin/env python3
"""
D.B. Cooper (1971) — GPU ModernGL (OpenGL 3.30) + FFmpeg h264_amf Documentary Renderer
Features:
- Continuous archival desk world (50 physical prints w/ cream borders, pins, drop shadows)
- GPU GL_LINE_STRIP red connecting strings behind prints
- Dirty-flag cached text/overlay RGBA texture (high GPU speed)
- Cold-open rolling Date Card (1960 -> 1971.)
- Pacific Northwest Map Moment 1 (Flight 305 route: PDX -> SEA -> Ariel -> Reno)
- Pacific Northwest Map Moment 2 (Tena Bar '80 west of radar path + Castle Rock '78)
- Cream-backed double-border rubber stamps, redaction-tape labels, strikethrough reveals
- Wobbly red-pen ellipses, arrows, callout pointers, rolling stat cards
- Chapter badges (CH 01..CH 09) & lower-third archival explanations
- Film grain, subtle flicker, vignette, burn flashes, smooth camera glides & impact shake
- Hardware AMD AMF h264_amf (vbr_peak 6M) encoding
"""
import os, sys, json, math, time, argparse, subprocess
import numpy as np
import moderngl
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1920, 1080
FPS = 30
ROOT = os.path.abspath(".")
PUB = os.path.join(ROOT, "00-setup", "engine", "public")
PUB_V = os.path.join(PUB, "db-cooper-1971")
VID_DIR = os.path.join(ROOT, "02-videos", "db-cooper-1971")
TL_PATH = os.path.join(VID_DIR, "timeline.json")
MAP_PATH = os.path.join(PUB_V, "map_1971.json")
VO_MIX = os.path.join(VID_DIR, "vo", "mix.wav")
OUT_MP4 = os.path.join(ROOT, "99-exports", "db-cooper-1971-whisper-gpu.mp4")
QA_DIR = os.path.join(VID_DIR, "qa_gl")

# ---------- Easing & Spring ----------
def clamp01(x): return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)
def ease_out(t):
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 3
def ease_in_out(t):
    t = clamp01(t)
    return 4*t*t*t if t < 0.5 else 1.0 - ((-2*t + 2)**3) / 2.0
def ease_in_out_quad(t):
    t = clamp01(t)
    return 2*t*t if t < 0.5 else 1.0 - ((-2*t + 2)**2) / 2.0

def spring_val(dt, damping=15.0, stiffness=140.0, mass=0.9):
    if dt <= 0: return 0.0
    if dt > 2.0: return 1.0
    w0 = math.sqrt(stiffness / mass)
    zeta = damping / (2.0 * math.sqrt(stiffness * mass))
    if zeta < 1.0:
        wd = w0 * math.sqrt(1.0 - zeta * zeta)
        return 1.0 - math.exp(-zeta * w0 * dt) * (math.cos(wd * dt) + (zeta * w0 / wd) * math.sin(wd * dt))
    return 1.0 - math.exp(-w0 * dt) * (1.0 + w0 * dt)

# ---------- Fonts ----------
def load_font(paths, size):
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

F_MONO_18 = load_font(["C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/courbd.ttf"], 18)
F_MONO_20 = load_font(["C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/courbd.ttf"], 20)
F_MONO_22 = load_font(["C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/courbd.ttf"], 22)
F_MONO_24 = load_font(["C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/courbd.ttf"], 24)
F_MONO_28 = load_font(["C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/courbd.ttf"], 28)
F_MONO_32 = load_font(["C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/courbd.ttf"], 32)
F_SERIF_54 = load_font(["C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/timesbd.ttf"], 54)
F_SERIF_190 = load_font(["C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/timesbd.ttf"], 190)
F_STAMP = load_font(["C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/courbd.ttf"], 56)

# ---------- Chapters & Metadata for all 50 Scenes ----------
CHAPTERS = [
    (0, 4, "CH 01", "THE JUMP"),
    (5, 12, "CH 02", "SEAT 18E"),
    (13, 19, "CH 03", "THE DEMANDS"),
    (20, 27, "CH 04", "THE EXCHANGE"),
    (28, 35, "CH 05", "INTO THE STORM"),
    (36, 39, "CH 06", "MANHUNT & VANE"),
    (40, 44, "CH 07", "TENA BAR 1980"),
    (45, 52, "CH 08", "TIE & SUSPECTS"),
    (53, 58, "CH 09", "CASE CLOSED?"),
]

# (l1, l2, red_l1, stamp, extra_fx, callout, explain)
SCENE_META = [
    ("SW WASHINGTON", "24 NOV 1971 · 8:13 PM", True, "", "date_card", "", "Freezing rain tore through the dark sky above southwest Washington."),
    ("COCKPIT ALERT", "AFT AIRSTAIR LIGHT", True, "", "circle", "RED WARNING", "Inside the Boeing 727 cockpit, a warning light suddenly flashed red."),
    ("REAR AIRSTAIR", "OPEN AT 10,000 FT", False, "", "arrow_down", "VENTRAL DOOR", "The rear ventral airstair snapped open into rushing clouds and rain."),
    ("THE LEAP", "$200,000 + 2 CHUTES", True, "", "glow", "", "A man in a business suit stepped onto the edge with $200,000 strapped tight."),
    ("VANISHED", "NO BODY · NO TRACE", True, "", "boom", "", "He jumped into the black evergreen forest and was never seen again."),
    ("PORTLAND INT'L", "THANKSGIVING EVE 1971", False, "", "", "", "Five hours earlier, Portland International Airport was packed with travelers."),
    ("TICKET COUNTER", "NORTHWEST ORIENT", False, "", "circle", "CASH BUYER", "At 2:50 PM, a calm man in his mid-40s approached the ticket desk."),
    ("ONE-WAY TICKET", "PORTLAND -> SEATTLE", True, "", "strike_name", "", "He paid $20 cash under 'Dan Cooper' — a typo turned him into D.B. Cooper."),
    ("FLIGHT 305", "SEAT 18E · REAR CABIN", False, "", "circle", "SEAT 18E", "He boarded the Boeing 727-100 and took the quiet rear corner seat."),
    ("CABIN ORDER", "BOURBON & SODA", False, "", "", "", "Right after takeoff, he lit a cigarette and ordered a bourbon and soda."),
    ("THE NOTE", "FLORENCE SCHAFFNER", True, "", "arrow_right", "FOLDED NOTE", "He handed a folded paper note to flight attendant Florence Schaffner."),
    ("UNREAD WARNING", "INTO HER PURSE", False, "", "", "", "Assuming it was a phone number, she slipped it unread into her purse."),
    ("COOL THREAT", "I HAVE A BOMB", True, "", "shake", "", "Cooper leaned close: 'Miss, you had better look at that note.'"),
    ("BRIEFCASE PEEK", "8 RED CYLINDERS", True, "", "circle", "WIRES & BATTERY", "He cracked the case open for seconds — red tubes, wires, and a battery."),
    ("THE DEMANDS", "$200K + 4 PARACHUTES", True, "", "stat_200k", "", "He demanded $200,000 in $20 bills, four chutes, and a fuel truck in Seattle."),
    ("SEATTLE ATC", "EMERGENCY ALERT", False, "", "", "", "Captain William Scott alerted air traffic control within minutes."),
    ("CODE NAME", "FBI CASE FILE", True, "NORJAK", "", "", "The FBI launched NORJAK — short for Northwest Hijacking."),
    ("PUGET SOUND", "HOLDING PATTERN · 2 HRS", False, "", "map1", "", "Flight 305 circled Puget Sound while authorities assembled the ransom."),
    ("SERIAL NUMBERS", "10,000 × $20 BILLS", False, "", "stat_10k", "", "Banks pulled 10,000 twenties and microfilmed every single serial number."),
    ("FOUR CHUTES", "2 MAIN · 2 RESERVE", False, "", "", "", "Agents rushed civilian back chutes and front reserves from local skydivers."),
    ("SEA-TAC AIRPORT", "5:39 PM LANDING", False, "", "", "", "Cooper ordered the jet parked on a dark, isolated corner of the runway."),
    ("SNIPER GUARD", "CABIN LIGHTS DIMMED", False, "", "", "", "Interior lights were dimmed so snipers outside had no clear shot."),
    ("THE DELIVERY", "LONE MANAGER", False, "", "", "", "Northwest Orient's Seattle manager walked across the rain-slick tarmac alone."),
    ("THE RANSOM BAG", "21 LBS OF CASH", True, "", "circle", "CANVAS KNAPSACK", "Inside the knapsack sat 21 pounds of banded $20 Federal Reserve notes."),
    ("PASSENGERS FREE", "36 RELEASED SAFELY", False, "RELEASED", "stat_36", "", "Cooper released all 36 passengers; four crew members remained aboard."),
    ("HARNESS CHECK", "PREPARING TO JUMP", False, "", "", "", "He inspected the bills carefully and strapped the parachute harness tight."),
    ("FLIGHT PLAN", "MEXICO CITY VIA RENO", True, "", "map1_zoom", "", "Under 10,000 ft, flaps 15°, gear down, speed around 200 mph."),
    ("SECOND TAKEOFF", "7:40 PM INTO STORM", False, "", "", "", "In pouring rain, Flight 305 climbed south into the black November night."),
    ("F-106 CHASE", "McCHORD AFB SCRAMBLE", False, "", "", "", "Two Air Force F-106 fighters trailed unseen behind the dark clouds."),
    ("LAST SIGHTING", "CURTAIN PULLED SHUT", True, "", "", "", "Cooper sent Tina Mucklow into the cockpit — nobody saw him alive again."),
    ("8:00 PM SIGNAL", "INTERCOM: 'NO'", False, "", "", "", "When the aft-stair light blinked on, Cooper calmly refused any help."),
    ("8:13 PM BUMP", "TAIL PITCHES UP", True, "", "boom", "", "The pilots felt a sharp tail bump as sudden weight dropped off the stairs."),
    ("10:15 PM RENO", "STAIRS SCRAPE SPARKS", False, "", "", "", "Flight 305 touched down in Reno with its rear airstair throwing sparks."),
    ("FBI BREACH", "ARMED ASSAULT", False, "", "", "", "Federal agents rushed the jet with weapons drawn — bracing for a bomb."),
    ("EMPTY CABIN", "SEAT 18E DESERTED", True, "VANISHED", "", "", "No cash, no bomb, no Cooper — only an empty seat and cold wind."),
    ("LEFT BEHIND", "CLIP-ON TIE & PRINTS", False, "", "circle", "66 PRINTS · TIE", "66 unknown fingerprints, 8 Raleigh butts, and a cheap J.C. Penney tie."),
    ("25 NOV DAWN", "MASSIVE MANHUNT", False, "", "map2", "", "Hundreds combed Ariel and Lake Merwin inside the Air Force radar box."),
    ("CANYON SWEEP", "ZERO TRACE FOUND", False, "", "", "", "Army Hueys swept rivers and valleys for weeks with nothing found."),
    ("APRIL 1972", "COPYCATS & FIX", True, "COOPER VANE", "arrow_right", "AIRFLOW LOCK", "After copycat Richard McCoy, the FAA mandated the Cooper vane stair lock."),
    ("1978 DISCOVERY", "CASTLE ROCK, WA", False, "", "circle", "727 PLACARD", "A deer hunter found a 727 rear-stair instruction placard in the woods."),
    ("10 FEB 1980", "TENA BAR, COLUMBIA R.", False, "", "map2_zoom", "", "Eight miles west of the radar track, a boy camped on a gray sandbar."),
    ("BRIAN INGRAM", "AGE 8 · FIRE PIT", False, "", "", "", "Digging a shallow fire pit in wet sand, Brian's hand hit rubbery packets."),
    ("THE CASH FIND", "3 ROTTING BUNDLES", True, "", "stat_5800", "", "Three crumbling bundles of $20 bills totaling $5,800 emerged from the sand."),
    ("SERIAL MATCH", "1971 MICROFILM", True, "MATCHED", "", "", "Every faded serial number matched the original 1971 ransom list."),
    ("WEST OF PATH", "LEWIS RIVER THEORY?", False, "", "stat_194k", "", "Why Tena Bar? Floods, radar drift, or burial — $194,200 stays missing."),
    ("2001 DNA TEST", "CLIP-ON TIE SAMPLE", False, "", "circle", "PARTIAL DNA", "In 2001, the FBI extracted a partial DNA profile from Cooper's black tie."),
    ("2007 SCAN", "ELECTRON MICROSCOPE", False, "", "", "", "Researcher Tom Kaye scanned over 100,000 microscopic particles on the fabric."),
    ("TITANIUM CLUE", "PURE METAL ALLOYS", True, "", "circle", "PURE TITANIUM", "Buried in the weave were rare shards of pure titanium and specialty alloys."),
    ("AEROSPACE LINK", "1971 BOEING LABS", False, "", "", "", "Pure titanium pointed to aerospace factories — though the tie may be secondhand."),
    ("1,000+ SUSPECTS", "45-YEAR MANHUNT", False, "", "board", "", "Over 45 years, federal agents investigated more than a thousand leads."),
    ("McCOY & RACKSTRAW", "AGE MISMATCH · RULED OUT", True, "", "circle", "NOT ID'D", "Copycat McCoy (29) and Rackstraw (28) were both too young with zero proof."),
    ("WILLIAM GOSSETT", "CLAIMED CONFESSION", False, "", "", "", "Gossett's family alleged a deathbed confession — no ransom bill ever linked."),
    ("KEN CHRISTIANSEN", "DEAD END · NO PROOF", False, "", "", "", "Similar sketch, ex-airline worker — yet every lead hit the same dead wall."),
    ("8 JULY 2016", "SEATTLE FBI BRIEFING", True, "SUSPENDED", "", "", "After 45 years, the FBI formally suspended active investigation of NORJAK."),
    ("CASE ARCHIVED", "WASHINGTON, D.C. VAULT", False, "", "", "", "The tie, ticket, cigarette butts, and files were sealed away in D.C."),
    ("SURVIVAL DEBATE", "SUIT & DRESS LOAFERS", True, "", "", "", "Agents leaned toward death in a freezing storm in a suit and loafers."),
    ("ZERO TRACE", "CASCADES CANYONS", False, "", "", "", "Yet he knew exact 727 settings — and no body or chute ever turned up."),
    ("OPEN QUESTION", "CLOUDS OR FOREST?", True, "", "", "", "Did D.B. Cooper die in those dark trees — or vanish with $194,200?"),
    ("UNSOLVED", "MISSING $20 BILLS", True, "", "strike_closed", "", "Until a missing bill crosses a bank counter, the answer stays suspended."),
]

def get_chapter(idx):
    for a, b, code, title in CHAPTERS:
        if a <= idx <= b:
            return f"{code} · {title}"
    return "CASE FILE · NORJAK"

# ---------- Shaders ----------
QUAD_VERT = """
#version 330
in vec2 in_pos;
in vec2 in_uv;
out vec2 v_uv;
uniform mat3 u_mvp;
void main() {
    vec3 p = u_mvp * vec3(in_pos, 1.0);
    gl_Position = vec4(p.xy, 0.0, 1.0);
    v_uv = in_uv;
}
"""
QUAD_FRAG = """
#version 330
in vec2 v_uv;
out vec4 fragColor;
uniform sampler2D u_tex;
uniform float u_alpha;
void main() {
    vec4 c = texture(u_tex, v_uv);
    fragColor = vec4(c.rgb, c.a * u_alpha);
}
"""
LINE_VERT = """
#version 330
in vec2 in_pos;
uniform mat3 u_mvp;
void main() {
    vec3 p = u_mvp * vec3(in_pos, 1.0);
    gl_Position = vec4(p.xy, 0.0, 1.0);
}
"""
LINE_FRAG = """
#version 330
out vec4 fragColor;
uniform vec4 u_color;
void main() {
    fragColor = u_color;
}
"""
POST_VERT = """
#version 330
in vec2 in_pos;
in vec2 in_uv;
out vec2 v_uv;
void main() {
    gl_Position = vec4(in_pos, 0.0, 1.0);
    v_uv = in_uv;
}
"""
POST_FRAG = """
#version 330
in vec2 v_uv;
out vec4 fragColor;
uniform sampler2D u_scene;
uniform float u_time;
uniform float u_burn;
uniform float u_fade;

float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
}

void main() {
    vec3 col = texture(u_scene, v_uv).rgb;
    float flick = 1.0 + (hash(vec2(floor(u_time * 30.0), 1.3)) - 0.5) * 0.035;
    col *= flick;
    float g = (hash(v_uv * vec2(1920.0, 1080.0) + vec2(fract(u_time * 7.3) * 100.0, fract(u_time * 13.7) * 100.0)) - 0.5) * 0.055;
    col += vec3(g);
    vec2 d = (v_uv - 0.5) * vec2(1.15, 1.08);
    float vig = smoothstep(0.95, 0.25, dot(d, d));
    col *= mix(0.42, 1.0, vig);
    if (u_burn > 0.001) {
        col = mix(col, vec3(0.98, 0.62, 0.24), clamp(u_burn, 0.0, 0.68));
    }
    col *= u_fade;
    fragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
"""

# ---------- Geometry & Map Helpers ----------
def parse_svg_polys(d):
    polys = []
    if not d: return polys
    for chunk in d.split("M"):
        chunk = chunk.strip()
        if not chunk: continue
        chunk = chunk.replace("Z", "").replace("z", "").strip()
        pts = []
        for tok in chunk.split("L"):
            tok = tok.strip()
            if not tok or "," not in tok: continue
            xs, ys = tok.split(",")[:2]
            try: pts.append((float(xs), float(ys)))
            except ValueError: pass
        if len(pts) >= 3:
            polys.append(pts)
    return polys

def map_xy(m, lon, lat):
    p = m["proj"]
    return ((lon - p["lon0"]) * p["c"] * p["k"], (p["latTop"] - lat) * p["k"])

def build_map_texture(map_data):
    mw, mh = map_data["w"], map_data["h"]
    sc = 0.5
    tw, th = int(mw * sc), int(mh * sc)
    pad = int(48 * sc)
    fw, fh = tw + 2 * pad, th + 2 * pad
    paper = Image.open(os.path.join(PUB, "paper.jpg")).convert("RGB").resize((fw, fh), Image.LANCZOS)
    base = Image.new("RGBA", (fw, fh), (238, 229, 208, 255))
    base = Image.blend(base, paper.convert("RGBA"), 0.52)
    mplate = Image.open(os.path.join(PUB, "mapplate.jpg")).convert("RGB").resize((tw, th), Image.LANCZOS)
    mplate = ImageEnhance.Brightness(mplate).enhance(0.58)
    mplate = ImageEnhance.Color(mplate).enhance(0.75)
    base.paste(mplate.convert("RGBA"), (pad, pad))

    ov = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    p = map_data["proj"]
    k = p["k"] * sc
    x = 0.0
    while x < tw:
        d.line((x, 0, x, th), fill=(40, 30, 20, 42), width=1)
        x += 2.0 * p["c"] * k
    y = 0.0
    while y < th:
        d.line((0, y, tw, y), fill=(40, 30, 20, 42), width=1)
        y += 2.0 * k

    for name, path_d in map_data["shapes"].items():
        fill = (226, 209, 168, 195) if "United States" in name else (208, 192, 152, 145)
        for poly in parse_svg_polys(path_d):
            sp = [(px * sc, py * sc) for px, py in poly]
            d.polygon(sp, fill=fill, outline=(42, 32, 20, 210))

    # Subtle stylized US state border guides (WA/OR/NV/CA/ID approximate lat/lon lines)
    def mline(p1, p2, col=(65, 48, 30, 165), w=2):
        x1, y1 = map_xy(map_data, *p1)
        x2, y2 = map_xy(map_data, *p2)
        d.line((x1*sc, y1*sc, x2*sc, y2*sc), fill=col, width=w)
    mline((-124.7, 46.25), (-116.9, 46.0))   # WA/OR Columbia
    mline((-124.5, 42.0), (-117.0, 42.0))    # OR/CA+NV
    mline((-120.0, 42.0), (-120.0, 39.0))    # CA/NV
    mline((-117.0, 49.0), (-117.0, 42.0))    # WA+OR/ID
    mline((-124.8, 49.0), (-112.0, 49.0))    # US/Canada border

    base.alpha_composite(ov, (pad, pad))
    # Dark outer vignette edge
    ed = ImageDraw.Draw(base, "RGBA")
    for ke in range(14):
        ed.rectangle((ke, ke, fw-1-ke, fh-1-ke), outline=(14, 11, 8, int(210*(1-ke/14.0))))
    return base, sc, pad

def build_print_card(src_path, paper_img, w=1040, aspect=1344/756):
    h = int(round(w / aspect))
    b = int(round(w * 0.042))
    cw, ch = w + 2 * b, h + int(round(2.1 * b))
    pad = 50
    fw, fh = cw + 2 * pad, ch + 2 * pad
    canvas = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    sh = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((pad, pad + 16, pad + cw, pad + ch + 16), fill=(0, 0, 0, 155))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(sh)
    card = Image.new("RGBA", (cw, ch), (241, 233, 214, 255))
    ptex = paper_img.resize((cw, ch), Image.LANCZOS).convert("RGBA")
    card = Image.blend(card, ptex, 0.34)
    photo = Image.open(src_path).convert("RGB").resize((w, h), Image.LANCZOS)
    photo = ImageEnhance.Contrast(photo).enhance(1.06)
    card.paste(photo.convert("RGBA"), (b, b))
    cd = ImageDraw.Draw(card, "RGBA")
    cd.rectangle((b, b, b + w, b + h), outline=(55, 40, 22, 115), width=3)
    # Red push pin
    px, py, pr = cw // 2, int(b * 0.5), 11
    cd.ellipse((px-pr+2, py-pr+4, px+pr+2, py+pr+4), fill=(0,0,0,150))
    cd.ellipse((px-pr, py-pr, px+pr, py+pr), fill=(184,38,43,255))
    cd.ellipse((px-pr//2, py-pr//2, px, py), fill=(235,115,110,255))
    canvas.alpha_composite(card, (pad, pad))
    return canvas, cw, ch, pad, b, w, h

def make_mvp(cx, cy, z, roll_deg, tx, ty, sx, sy, rot_deg, quad_w, quad_h):
    """Build 3x3 column-major MVP matrix mapping unit quad [-0.5,0.5] -> NDC."""
    def T(x, y): return np.array([[1,0,x],[0,1,y],[0,0,1]], dtype=np.float32)
    def S(x, y): return np.array([[x,0,0],[0,y,0],[0,0,1]], dtype=np.float32)
    def R(deg):
        r = math.radians(deg)
        c, s = math.cos(r), math.sin(r)
        return np.array([[c,-s,0],[s,c,0],[0,0,1]], dtype=np.float32)
    model = T(tx, ty) @ R(rot_deg) @ S(sx * quad_w, sy * quad_h)
    view = R(-roll_deg) @ S(z, z) @ T(-cx, -cy)
    # Screen space (origin center, +y down -> OpenGL NDC +y up)
    proj = np.array([[2.0/W, 0, 0], [0, -2.0/H, 0], [0, 0, 1]], dtype=np.float32)
    return (proj @ view @ model).T.copy()

def quad_bez_pts(p0, p1, p2, n=28):
    out = []
    for i in range(n + 1):
        t = i / n
        mt = 1.0 - t
        out.append((mt*mt*p0[0] + 2*mt*t*p1[0] + t*t*p2[0],
                    mt*mt*p0[1] + 2*mt*t*p1[1] + t*t*p2[1]))
    return out

def wobbly_ellipse_pts(cx, cy, rx, ry, seed, n=48):
    pts = []
    for i in range(n + 1):
        a = (i / n) * 2.0 * math.pi
        wob = 1.0 + 0.045 * math.sin(a * 3.0 + seed * 1.7) + 0.025 * math.cos(a * 5.0 - seed)
        pts.append((cx + math.cos(a) * rx * wob, cy + math.sin(a) * ry * wob))
    return pts

def draw_tape(d, txt, x, y, font, bg, fg):
    if not txt: return (x, y, 0, 0)
    bb = d.textbbox((0, 0), txt, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    px, py = 12, 6
    rx0, ry0 = x, y
    rx1, ry1 = x + tw + 2*px, y + th + 2*py
    d.rectangle((rx0 + 2, ry0 + 3, rx1 + 2, ry1 + 3), fill=(0, 0, 0, 130))
    d.rectangle((rx0, ry0, rx1, ry1), fill=bg)
    d.text((rx0 + px - bb[0], ry0 + py - bb[1]), txt, font=font, fill=fg)
    return (rx0, ry0, rx1 - rx0, ry1 - ry0)

def draw_callout(d, txt, p_from, p_to):
    d.line((p_from[0], p_from[1], p_to[0], p_to[1]), fill=(184, 38, 43, 240), width=4)
    d.ellipse((p_from[0]-6, p_from[1]-6, p_from[0]+6, p_from[1]+6), fill=(184, 38, 43, 255))
    draw_tape(d, txt, p_to[0] - 40, p_to[1] - 32, F_MONO_20, (184, 38, 43, 248), (246, 238, 224, 255))

def draw_explain_bar(d, txt, alpha):
    if not txt or alpha <= 0.02: return
    bb = d.textbbox((0, 0), txt, font=F_MONO_22)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    px, py = 24, 11
    bw, bh = tw + 2*px, th + 2*py
    x0 = (W - bw) / 2
    y0 = H - bh - 34
    a_bg = int(228 * alpha)
    a_fg = int(248 * alpha)
    d.rectangle((x0 + 3, y0 + 4, x0 + bw + 3, y0 + bh + 4), fill=(0, 0, 0, int(145 * alpha)))
    d.rectangle((x0, y0, x0 + bw, y0 + bh), fill=(14, 12, 10, a_bg))
    d.rectangle((x0, y0, x0 + 5, y0 + bh), fill=(184, 38, 43, a_bg))
    d.text((x0 + px - bb[0], y0 + py - bb[1]), txt, font=F_MONO_22, fill=(242, 233, 212, a_fg))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test-frames", action="store_true")
    args = ap.parse_args()

    with open(TL_PATH, "r", encoding="utf-8") as f:
        tl = json.load(f)
    with open(MAP_PATH, "r", encoding="utf-8") as f:
        map_data = json.load(f)

    DUR = float(tl["total_dur"])
    TOTAL_FRAMES = int(round(DUR * FPS))
    SCENES = tl["scenes"]
    ch_starts = {a for a, _, _, _ in CHAPTERS if a > 0}

    # Build world layout positions for all prints (winding archival desk path!)
    num_sc = len(SCENES)
    world_pos = []
    for i in range(num_sc):
        row = i // 5
        col = i % 5 if row % 2 == 0 else (4 - (i % 5))
        wx = col * 1450.0 + ((i * 137) % 120 - 60)
        wy = row * 980.0 + ((i * 89) % 90 - 45)
        rot = -3.6 if i % 3 == 0 else (3.1 if i % 3 == 1 else -1.8)
        world_pos.append((wx, wy, rot))

    # OpenGL headless context
    ctx = moderngl.create_standalone_context()
    ctx.enable(moderngl.BLEND)
    ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
    print(f"OpenGL initialized: {ctx.info.get('GL_RENDERER', 'GPU')}", flush=True)

    prog = ctx.program(vertex_shader=QUAD_VERT, fragment_shader=QUAD_FRAG)
    lprog = ctx.program(vertex_shader=LINE_VERT, fragment_shader=LINE_FRAG)
    pprog = ctx.program(vertex_shader=POST_VERT, fragment_shader=POST_FRAG)

    qdata = np.array([
        -0.5, -0.5, 0.0, 1.0,
         0.5, -0.5, 1.0, 1.0,
        -0.5,  0.5, 0.0, 0.0,
         0.5,  0.5, 1.0, 0.0,
    ], dtype="f4")
    qvbo = ctx.buffer(qdata.tobytes())
    vao = ctx.vertex_array(prog, [(qvbo, "2f 2f", "in_pos", "in_uv")])
    vao.mode = moderngl.TRIANGLE_STRIP

    pdata = np.array([
        -1.0, -1.0, 0.0, 0.0,
         1.0, -1.0, 1.0, 0.0,
        -1.0,  1.0, 0.0, 1.0,
         1.0,  1.0, 1.0, 1.0,
    ], dtype="f4")
    pvbo = ctx.buffer(pdata.tobytes())
    pvao = ctx.vertex_array(pprog, [(pvbo, "2f 2f", "in_pos", "in_uv")])
    pvao.mode = moderngl.TRIANGLE_STRIP

    scene_tex = ctx.texture((W, H), 3)
    scene_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
    scene_fbo = ctx.framebuffer([scene_tex])

    final_tex = ctx.texture((W, H), 3)
    final_fbo = ctx.framebuffer([final_tex])

    ov_tex = ctx.texture((W, H), 4)
    ov_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)

    # Load desk + paper + map textures
    desk_im = Image.open(os.path.join(PUB, "desk.jpg")).convert("RGB").resize((W, H), Image.LANCZOS)
    desk_im = ImageEnhance.Brightness(desk_im).enhance(0.55)
    desk_tex = ctx.texture((W, H), 3, desk_im.tobytes())

    paper_im = Image.open(os.path.join(PUB, "paper.jpg")).convert("RGB")
    map_rgba, map_sc, map_pad = build_map_texture(map_data)
    map_tex = ctx.texture(map_rgba.size, 4, map_rgba.tobytes())
    map_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)

    # Pre-build all 50 print cards onto GPU textures
    print("Uploading 50 archival print cards to GPU...", flush=True)
    prints = []
    for i, sc in enumerate(SCENES):
        card_im, cw, ch, cpad, b, pw, ph = build_print_card(os.path.join(PUB_V, sc["img"]), paper_im)
        tex = ctx.texture(card_im.size, 4, card_im.tobytes())
        tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        prints.append((tex, card_im.width, card_im.height, cw, ch, b, pw, ph))

    # Pre-build GPU GL_LINE_STRIP buffers for sagging red strings between adjacent prints
    string_vbos = []
    for i in range(num_sc - 1):
        x0, y0, _ = world_pos[i]
        x1, y1, _ = world_pos[i + 1]
        pts = quad_bez_pts((x0, y0 - 290), ((x0 + x1)*0.5, (y0 + y1)*0.5 - 120), (x1, y1 - 290), 22)
        arr = np.array(pts, dtype="f4")
        vbo = ctx.buffer(arr.tobytes())
        svao = ctx.vertex_array(lprog, [(vbo, "2f", "in_pos")])
        svao.mode = moderngl.LINE_STRIP
        string_vbos.append(svao)

    # Dirty-flag cache for screen-space RGBA overlay
    ov_cache = {"key": None}
    mvp_id = np.eye(3, dtype=np.float32)

    def render_frame(f):
        s = f / float(FPS)
        # Find active scene
        idx = 0
        for k, sc in enumerate(SCENES):
            if sc["t0"] <= s < sc["t1"]:
                idx = k
                break
            elif s >= sc["t1"]:
                idx = k
        sc = SCENES[idx]
        meta = SCENE_META[idx]
        l1, l2, is_red, stamp_txt, extra_fx, callout_txt, explain_txt = meta
        t0, t1 = sc["t0"], sc["t1"]
        dur_s = max(0.5, t1 - t0)
        dt = s - t0

        # Smooth camera glide between prev print -> curr print
        wx, wy, wrot = world_pos[idx]
        px, py, _ = world_pos[idx - 1] if idx > 0 else (wx, wy, 0.0)
        glide_t = ease_in_out(clamp01(dt / 0.85))
        cam_x = px + (wx - px) * glide_t
        cam_y = py + (wy - py) * glide_t
        # Gentle zoom pull-back mid glide + slow push while holding
        pull = math.sin(clamp01(dt / 0.85) * math.pi) * 0.22
        push = (dt / dur_s) * 0.06
        cam_z = 0.96 - pull + push
        cam_roll = (1.0 - glide_t) * (-1.4 if idx % 2 == 0 else 1.4)

        # Impact shake for bombs / stamps / bumps
        shake_t = -1.0
        if extra_fx in ("boom", "shake") and 1.0 <= dt <= 1.55:
            shake_t = dt - 1.0
        if stamp_txt and t0 + min(2.4, dur_s*0.38) <= s <= t0 + min(2.4, dur_s*0.38) + 0.45:
            shake_t = s - (t0 + min(2.4, dur_s*0.38))
        if shake_t >= 0:
            amp = 14.0 * math.exp(-shake_t * 8.0)
            cam_x += math.sin(s * 95.0) * amp
            cam_y += math.cos(s * 83.0) * amp * 0.7

        # Burn flash on chapter transitions
        burn = 0.0
        if idx in ch_starts and dt < 0.32:
            burn = (1.0 - dt / 0.32) * 0.55

        # End fade
        fade = 1.0
        if s < 0.45:
            fade = s / 0.45
        elif s > DUR - 1.2:
            fade = max(0.0, (DUR - s) / 1.2)

        # Map overlay active?
        is_map = extra_fx in ("map1", "map1_zoom", "map2", "map2_zoom")

        # 1. Draw Desk Background (GPU)
        scene_fbo.use()
        ctx.clear(0.07, 0.06, 0.05, 1.0)
        desk_tex.use(0)
        prog["u_tex"].value = 0
        prog["u_alpha"].value = 1.0
        prog["u_mvp"].write(np.array([[2,0,0],[0,-2,0],[0,0,1]], dtype=np.float32).T.tobytes())
        vao.render()

        # 2. Draw GPU GL_LINE_STRIP red strings BEHIND prints
        view_mvp = np.array([[2.0/W, 0, 0], [0, -2.0/H, 0], [0, 0, 1]], dtype=np.float32) @ \
                   np.array([[math.cos(math.radians(-cam_roll)), -math.sin(math.radians(-cam_roll)), 0],
                             [math.sin(math.radians(-cam_roll)),  math.cos(math.radians(-cam_roll)), 0],
                             [0, 0, 1]], dtype=np.float32) @ \
                   np.array([[cam_z, 0, 0], [0, cam_z, 0], [0, 0, 1]], dtype=np.float32) @ \
                   np.array([[1, 0, -cam_x], [0, 1, -cam_y], [0, 0, 1]], dtype=np.float32)
        lprog["u_mvp"].write(view_mvp.T.tobytes())
        lprog["u_color"].value = (0.72, 0.15, 0.17, 0.78)
        ctx.line_width = 2.5
        for si in range(max(0, idx - 1), min(num_sc - 1, idx + 1)):
            string_vbos[si].render()

        # 3. Draw active + neighboring physical print cards (GPU)
        if not is_map:
            for pi in range(max(0, idx - 2), min(num_sc, idx + 1)):
                tex, tw, th, cw, ch, b, pw, ph = prints[pi]
                pwx, pwy, prot = world_pos[pi]
                pdt = s - SCENES[pi]["t0"]
                if pi == idx:
                    drop = spring_val(pdt, 15.0, 140.0, 0.9)
                    psc = 1.22 + (1.0 - 1.22) * drop
                    pal = clamp01(pdt / 0.18)
                else:
                    psc = 0.92
                    pal = 0.65
                tex.use(0)
                prog["u_alpha"].value = float(pal)
                mvp = make_mvp(cam_x, cam_y, cam_z, cam_roll, pwx, pwy, psc, psc, prot, tw, th)
                prog["u_mvp"].write(mvp.tobytes())
                vao.render()
        else:
            # Draw aged paper map plate strictly centered inside safe viewport
            map_tex.use(0)
            prog["u_alpha"].value = 1.0
            mz = 1.0 if "zoom" not in extra_fx else 1.22
            mvp_m = make_mvp(0, 0, 1.0, 0.0, 0, -24, 0.88 * mz, 0.88 * mz, -0.8, 1920, 1080)
            prog["u_mvp"].write(mvp_m.tobytes())
            vao.render()

        # 4. Screen-space RGBA overlay (cached with dirty flag!)
        n1 = min(len(l1), int(max(0, dt - 0.25) * 18) + 1)
        n2 = min(len(l2), int(max(0, dt - 0.78) * 18) + 1)
        cur_on = int(s * 4) % 2
        date_step = int(min(1.0, max(0.0, (s - 0.35) / 1.4)) * 20) if idx == 0 else -1
        stat_step = int(min(1.0, max(0.0, (dt - 1.2) / 1.2)) * 20) if extra_fx.startswith("stat_") else -1
        pen_step = int(min(1.0, max(0.0, (dt - 1.1) / 0.6)) * 20) if extra_fx in ("circle", "arrow_down", "arrow_right", "strike_name", "strike_closed") else -1
        stamp_step = int(min(1.0, max(0.0, (dt - min(2.4, dur_s*0.38)) / 0.4)) * 12) if stamp_txt else -1
        map_step = int(min(1.0, max(0.0, dt / 3.0)) * 24) if is_map else -1
        al_e_step = int(min(clamp01((dt - 0.35) / 0.4), clamp01((t1 - s) / 0.35)) * 10)
        cache_key = (idx, n1, n2, cur_on if (n1 < len(l1) or n2 < len(l2)) else 0, date_step, stat_step, pen_step, stamp_step, map_step, al_e_step)

        if cache_key != ov_cache["key"]:
            ov_cache["key"] = cache_key
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov, "RGBA")

            # World-anchored top-left screen coords for the active print
            def ploc(lx, ly):
                return (W*0.5 + (lx - 540), H*0.5 + (ly - 310))

            if is_map:
                # Strict map viewport bounds (never bleed past edges!)
                vx0, vy0, vx1, vy1 = 180, 110, W - 180, H - 150
                draw_tape(d, "FLIGHT 305 · RADAR TRACK (NOV 24, 1971)" if "map1" in extra_fx else "TENA BAR MYSTERY · 1971–1980",
                          vx0 + 20, vy0 + 18, F_MONO_22, (14, 12, 10, 245), (242, 232, 208, 255))

                def mscreen(lon, lat):
                    mx, my = map_xy(map_data, lon, lat)
                    # Normalize onto viewport
                    u = mx / map_data["w"]
                    v = my / map_data["h"]
                    if "zoom" in extra_fx:
                        u = 0.5 + (u - 0.34) * 2.2
                        v = 0.5 + (v - 0.34) * 2.2
                    sx = max(vx0 + 30, min(vx1 - 30, vx0 + u * (vx1 - vx0)))
                    sy = max(vy0 + 70, min(vy1 - 40, vy0 + v * (vy1 - vy0)))
                    return (sx, sy)

                mp = clamp01(dt / 2.6)
                if "map1" in extra_fx:
                    route = [(-122.5975, 45.5887), (-122.3088, 47.4502), (-122.58, 45.95), (-119.7681, 39.4991)]
                    pts = [mscreen(lo, la) for lo, la in route]
                    for ri in range(len(pts) - 1):
                        seg_p = clamp01(mp * (len(pts) - 1) - ri)
                        if seg_p > 0:
                            ax, ay = pts[ri]
                            bx, by = pts[ri + 1]
                            d.line((ax, ay, ax + (bx-ax)*seg_p, ay + (by-ay)*seg_p), fill=(184, 38, 43, 245), width=6)
                    for name, (lo, la) in [("PORTLAND (PDX)", (-122.5975, 45.5887)),
                                           ("SEATTLE (SEA-TAC)", (-122.3088, 47.4502)),
                                           ("ARIEL DROP ZONE", (-122.58, 45.95)),
                                           ("RENO, NV", (-119.7681, 39.4991))]:
                        px_, py_ = mscreen(lo, la)
                        d.ellipse((px_-9, py_-9, px_+9, py_+9), fill=(184, 38, 43, 255), outline=(241, 233, 214, 255), width=2)
                        dy_off = 12 if "PORTLAND" in name else (-38 if "ARIEL" in name else -16)
                        draw_tape(d, name, px_ + 18, py_ + dy_off, F_MONO_18, (14, 12, 10, 240), (242, 232, 208, 255))
                else:
                    spots = [
                        ("ARIEL DROP ZONE (RADAR)", (-122.58, 45.95), (184, 38, 43, 255)),
                        ("CASTLE ROCK '78 PLACARD", (-122.63, 46.28), (218, 165, 32, 255)),
                        ("TENA BAR '80 ($5,800)", (-122.76, 45.78), (38, 130, 184, 255)),
                    ]
                    pts = [mscreen(lo, la) for _, (lo, la), _ in spots]
                    d.line((pts[0][0], pts[0][1], pts[2][0], pts[2][1]), fill=(184, 38, 43, 230), width=4)
                    for (name, (lo, la), col), (px_, py_) in zip(spots, pts):
                        d.ellipse((px_-11, py_-11, px_+11, py_+11), fill=col, outline=(241, 233, 214, 255), width=2)
                        off_y = -48 if "CASTLE" in name else (16 if "TENA" in name else -16)
                        draw_tape(d, name, px_ + 18, py_ + off_y, F_MONO_18, (14, 12, 10, 240), (242, 232, 208, 255))
                    # Legend box
                    draw_tape(d, "WEST OF FLIGHT PATH MYSTERY", vx0 + 20, vy1 - 48, F_MONO_18, (184, 38, 43, 240), (246, 238, 224, 255))
            else:
                # Typewriter labels on top-left of print
                cur1 = "_" if (n1 < len(l1) or (cur_on and dt < 2.2)) else ""
                draw_tape(d, l1[:n1] + cur1, 390, 175, F_MONO_28,
                          (184, 38, 43, 248) if is_red else (14, 12, 10, 246),
                          (246, 238, 224, 255) if is_red else (239, 230, 210, 255))
                if dt > 0.72:
                    cur2 = "_" if (n2 < len(l2) or (cur_on and dt < 2.8)) else ""
                    draw_tape(d, l2[:n2] + cur2, 390, 228, F_MONO_22, (14, 12, 10, 242), (239, 230, 210, 255))
                # Scene counter top-right of card
                draw_tape(d, f"{idx+1:02d}/{num_sc}", 1435, 175, F_MONO_20, (14, 12, 10, 225), (222, 210, 184, 255))

                # Cold open Date Card overlay (Scene 0)
                if idx == 0 and s < 4.4:
                    yv = int(round(1960 + (1971 - 1960) * ease_out(clamp01((s - 0.35) / 1.4))))
                    y_str = str(yv)
                    bb = d.textbbox((0, 0), y_str, font=F_SERIF_190)
                    tw_y = bb[2] - bb[0]
                    cx_d, cy_d = W * 0.5, H * 0.5 + 10
                    d.rectangle((cx_d - 380, cy_d - 165, cx_d + 380, cy_d + 135), fill=(12, 10, 8, 170))
                    draw_tape(d, "24 NOVEMBER · 8:13 PM", cx_d - 185, cy_d - 140, F_MONO_28, (184, 38, 43, 245), (246, 238, 224, 255))
                    d.text((cx_d - tw_y/2 + 4, cy_d - 80 + 5), y_str, font=F_SERIF_190, fill=(0, 0, 0, 160))
                    d.text((cx_d - tw_y/2, cy_d - 80), y_str, font=F_SERIF_190, fill=(242, 234, 214, 255))
                    if s >= 1.75:
                        d.text((cx_d + tw_y/2 + 6, cy_d - 80), ".", font=F_SERIF_190, fill=(184, 38, 43, 255))
                    rp = ease_out(clamp01((s - 0.35) / 0.6))
                    d.line((cx_d - 350, cy_d + 110, cx_d - 350 + 700*rp, cy_d + 110), fill=(242, 234, 214, 150), width=3)

                # Red-pen ellipses & arrows + callout pointers
                if extra_fx == "circle" and dt >= 1.05:
                    pp = ease_in_out_quad((dt - 1.05) / 0.55)
                    pts = wobbly_ellipse_pts(W*0.52, H*0.52, 240, 145, idx + 3)
                    d.line(pts[:max(2, int(len(pts)*pp))], fill=(184, 38, 43, 248), width=6)
                    if pp > 0.78 and callout_txt:
                        draw_callout(d, callout_txt, (W*0.52 + 210, H*0.52 - 55), (W*0.52 + 280, H*0.52 - 140))
                elif extra_fx in ("arrow_down", "arrow_right") and dt >= 1.05:
                    pp = ease_in_out((dt - 1.05) / 0.6)
                    cb = ((W*0.5, 290), (W*0.5, 500), (W*0.5, 720)) if extra_fx == "arrow_down" else ((560, 560), (960, 440), (1340, 540))
                    pts = quad_bez_pts(*cb, 26)
                    nd = max(2, int(len(pts)*pp))
                    d.line(pts[:nd], fill=(184, 38, 43, 248), width=10)
                    tip, prev = pts[nd-1], pts[nd-2]
                    ang = math.atan2(tip[1]-prev[1], tip[0]-prev[0])
                    hs = 22
                    d.polygon([tip, (tip[0]-hs*math.cos(ang-0.55), tip[1]-hs*math.sin(ang-0.55)), (tip[0]-hs*math.cos(ang+0.55), tip[1]-hs*math.sin(ang+0.55))], fill=(184, 38, 43, 255))
                    if pp > 0.75 and callout_txt:
                        draw_callout(d, callout_txt, tip, (tip[0] + 60, tip[1] - 60))

                # Strikethrough myth reveals
                elif extra_fx in ("strike_name", "strike_closed") and dt >= 1.1:
                    myth = "DAN COOPER" if extra_fx == "strike_name" else "CASE CLOSED?"
                    fact = "D.B. COOPER (REPORTER TYPO)" if extra_fx == "strike_name" else "$194,200 STILL MISSING"
                    mx, my, mw, mh = draw_tape(d, myth, 640, 450, F_MONO_32, (14, 12, 10, 248), (242, 232, 208, 255))
                    if dt >= 1.9:
                        sp_ = ease_in_out_quad((dt - 1.9) / 0.4)
                        ym = my + mh * 0.5
                        d.line((mx - 8, ym - 2, mx - 8 + (mw + 16)*sp_, ym + 2*sp_), fill=(184, 38, 43, 255), width=7)
                    if dt >= 2.45:
                        draw_tape(d, fact, mx, my + mh + 16, F_MONO_28, (184, 38, 43, 250), (246, 238, 224, 255))

                # Cream-backed double-border rubber stamps
                ts_off = min(2.4, dur_s * 0.38)
                if stamp_txt and dt >= ts_off:
                    sp_ = spring_val(dt - ts_off, 14.0, 420.0, 0.5)
                    sc_s = 2.0 + (1.0 - 2.0) * sp_
                    op_s = int(248 * clamp01(sp_ / 0.38))
                    op_bg = int(212 * clamp01(sp_ / 0.38))
                    bb = d.textbbox((0, 0), stamp_txt, font=F_STAMP)
                    tw_s, th_s = bb[2] - bb[0], bb[3] - bb[1]
                    stw, sth = tw_s + 52, th_s + 30
                    sov = Image.new("RGBA", (int(stw)+32, int(sth)+32), (0, 0, 0, 0))
                    sd = ImageDraw.Draw(sov, "RGBA")
                    sd.rectangle((16, 16, 16+stw, 16+sth), fill=(241, 233, 214, op_bg), outline=(184, 38, 43, op_s), width=7)
                    sd.rectangle((8, 8, 24+stw, 24+sth), outline=(184, 38, 43, int(op_s*0.9)), width=3)
                    sd.text((16+26-bb[0], 16+15-bb[1]), stamp_txt, font=F_STAMP, fill=(168, 28, 34, op_s))
                    nw, nh = max(1, int(sov.width * sc_s)), max(1, int(sov.height * sc_s))
                    sov = sov.resize((nw, nh), Image.LANCZOS).rotate(-9 if idx % 2 == 0 else 7, resample=Image.BICUBIC, expand=True)
                    ov.alpha_composite(sov, (int(W*0.56 - sov.width/2), int(H*0.56 - sov.height/2)))

                # Centered rolling stat cards
                def draw_stat_card(prefix, target_v, suffix):
                    if dt < 1.1: return
                    ep = ease_out(clamp01((dt - 1.1) / 1.2))
                    val = int(round(target_v * ep))
                    s_txt = f"{prefix}{val:,}"
                    bb_n = d.textbbox((0, 0), s_txt, font=F_SERIF_54)
                    bb_s = d.textbbox((0, 0), suffix, font=F_MONO_22)
                    nw, nh = bb_n[2]-bb_n[0], bb_n[3]-bb_n[1]
                    sw, sh = bb_s[2]-bb_s[0], bb_s[3]-bb_s[1]
                    px_, py_ = 26, 14
                    tw_c = nw + 18 + sw + 2*px_
                    th_c = max(nh, sh) + 2*py_
                    x0 = (W - tw_c) / 2
                    y0 = H - th_c - 108
                    d.rectangle((x0+4, y0+5, x0+tw_c+4, y0+th_c+5), fill=(0, 0, 0, 155))
                    d.rectangle((x0, y0, x0+tw_c, y0+th_c), fill=(14, 12, 10, 245))
                    d.text((x0+px_-bb_n[0], y0+py_-bb_n[1]+(th_c-2*py_-nh)/2), s_txt, font=F_SERIF_54, fill=(244, 236, 218, 255))
                    d.text((x0+px_+nw+18-bb_s[0], y0+py_-bb_s[1]+(th_c-2*py_-sh)/2+2), suffix, font=F_MONO_22, fill=(184, 38, 43, 255))

                if extra_fx == "stat_200k": draw_stat_card("$", 200000, "RANSOM IN $20 BILLS")
                elif extra_fx == "stat_10k": draw_stat_card("", 10000, "MICROFILMED NOTES")
                elif extra_fx == "stat_36": draw_stat_card("", 36, "PASSENGERS RELEASED")
                elif extra_fx == "stat_5800": draw_stat_card("$", 5800, "RECOVERED AT TENA BAR")
                elif extra_fx == "stat_194k": draw_stat_card("$", 194200, "STILL MISSING TODAY")

            # Top-left Chapter Badge
            draw_tape(d, get_chapter(idx), 54, 38, F_MONO_18, (18, 15, 12, 244), (242, 232, 208, 255))
            # Lower-third archival explanation
            al_e = min(clamp01((dt - 0.35) / 0.4), clamp01((t1 - s) / 0.35))
            draw_explain_bar(d, explain_txt, al_e)
            ov_tex.write(ov.tobytes())

        # Composite cached overlay texture
        ov_tex.use(0)
        prog["u_alpha"].value = 1.0
        prog["u_mvp"].write(np.array([[2,0,0],[0,-2,0],[0,0,1]], dtype=np.float32).T.tobytes())
        vao.render()

        # 5. GPU Post-Process (vignette, film grain, flicker, burn flash, end fade)
        final_fbo.use()
        scene_tex.use(0)
        pprog["u_scene"].value = 0
        pprog["u_time"].value = float(s)
        pprog["u_burn"].value = float(burn)
        pprog["u_fade"].value = float(fade)
        pvao.render()

    if args.test_frames:
        os.makedirs(QA_DIR, exist_ok=True)
        # Render one frame per key visual type: cold open date, bomb note, map1, stamp, map2, titanium, finale
        checks = [
            (2.2, "01_cold_open_date"),
            (SCENES[13]["t0"] + 2.5, "02_briefcase_circle"),
            (SCENES[17]["t0"] + 3.0, "03_map1_route"),
            (SCENES[24]["t0"] + 3.2, "04_released_stamp_stat"),
            (SCENES[34]["t0"] + 3.2, "05_vanished_stamp"),
            (SCENES[40]["t0"] + 3.0, "06_map2_tena_bar"),
            (SCENES[46]["t0"] + 3.0, "07_titanium_callout"),
            (SCENES[49]["t0"] + 3.5, "08_finale_strike"),
        ]
        for ts, name in checks:
            render_frame(int(round(ts * FPS)))
            raw = final_fbo.read(components=3)
            img = Image.frombytes("RGB", (W, H), raw)
            out_p = os.path.join(QA_DIR, f"{name}.jpg")
            img.save(out_p, quality=92)
            print("Saved QA frame:", out_p, flush=True)
        return

    os.makedirs(os.path.dirname(OUT_MP4), exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", VO_MIX,
        "-vf", "format=yuv420p",
        "-c:v", "h264_amf", "-quality", "quality", "-rc", "vbr_peak", "-b:v", "6M", "-maxrate", "8M", "-bufsize", "12M",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest",
        OUT_MP4,
    ]
    print(f"Starting GPU render: {TOTAL_FRAMES} frames ({DUR:.2f}s) -> {OUT_MP4}", flush=True)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    t0 = time.time()
    for f in range(TOTAL_FRAMES):
        render_frame(f)
        proc.stdin.write(final_fbo.read(components=3))
        if f > 0 and f % 600 == 0:
            el = time.time() - t0
            fps_act = f / el
            rem = (TOTAL_FRAMES - f) / max(0.01, fps_act)
            print(f"  frame {f}/{TOTAL_FRAMES} ({100*f/TOTAL_FRAMES:.1f}%) | {fps_act:.1f} fps | ETA {rem/60:.1f} min", flush=True)
    proc.stdin.close()
    rc = proc.wait()
    print(f"DONE in {(time.time()-t0)/60:.1f} min (rc={rc}) -> {OUT_MP4}", flush=True)

if __name__ == "__main__":
    main()
