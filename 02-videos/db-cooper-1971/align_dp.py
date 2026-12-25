#!/usr/bin/env python3
"""
Exact Dynamic Programming (DP) Forced Pause Aligner for D.B. Cooper Roman Urdu VO.
Matches every spoken sentence (split on . / ?) to actual non-silence speech bursts
in D:\\wav\\Generated Audio...wav using ONLY pure speech duration (silences excluded!).
"""
import os, re, json, wave

ROOT = os.path.abspath(".")
VID_DIR = os.path.join(ROOT, "02-videos", "db-cooper-1971")
WAV_SRC = r"D:\wav\Generated Audio December 25, 2026 - 11_42PM.wav"
SCRIPT_TXT = os.path.join(VID_DIR, "script_spoken_roman_urdu.txt")
SILENCE_TXT = os.path.join(VID_DIR, "vo", "silence.txt")

with wave.open(WAV_SRC, "rb") as w:
    DUR = w.getnframes() / float(w.getframerate())

raw = open(SILENCE_TXT, "rb").read()
stxt = raw.decode("utf-16", errors="ignore") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8", errors="ignore")
all_pauses = [(float(m.group(1)), float(m.group(2)))
              for m in re.finditer(r"silence_start:\s*([0-9.]+).*?silence_end:\s*([0-9.]+)", stxt, re.S)]

# Candidate sentence boundary pauses (keep >= 0.42s)
cand = [(a, b) for a, b in all_pauses if (b - a) >= 0.42]
# Also build pure speech duration cumulative array using ALL pauses >= 0.22s
def speech_between(t0, t1):
    tot = max(0.0, t1 - t0)
    for a, b in all_pauses:
        if b <= t0: continue
        if a >= t1: break
        ov = min(b, t1) - max(a, t0)
        if ov > 0:
            tot -= ov
    return max(0.0, tot)

# Build list of spoken sentences keeping track of original line index (ignore abbrev dots!)
raw_lines = [ln.strip() for ln in open(SCRIPT_TXT, encoding="utf-8") if ln.strip()]
sents = []  # (orig_line_idx, text, char_weight)
for li, ln in enumerate(raw_lines):
    safe = re.sub(r"\b([A-Za-z])\.\s*", r"\1_", ln)
    parts = [p.strip() for p in re.split(r"(?<=[.?])\s+", safe) if p.strip()]
    for p in parts:
        cw = len(re.sub(r"[^A-Za-z0-9]", "", p))
        sents.append((li, p, max(6, cw)))

total_speech = speech_between(0.0, DUR)
total_cw = float(sum(x[2] for x in sents))
avg_rate = total_cw / total_speech  # spoken chars per pure speech second
print(f"Total DUR={DUR:.2f}s | Pure speech={total_speech:.2f}s | Sentences={len(sents)} | Cand pauses={len(cand)} | Avg rate={avg_rate:.2f} chars/s")

B_t = [0.0] + [b for _, b in cand] + [DUR]
B_s = [0.0]
for j in range(1, len(B_t)):
    t_prev = B_t[j - 1]
    t_curr_start = cand[j - 1][0] if j <= len(cand) else DUR
    B_s.append(B_s[-1] + speech_between(t_prev, t_curr_start))

M = len(sents)
K = len(B_t) - 1
INF = 1e18
dp = [[INF] * (K + 1) for _ in range(M + 1)]
prv = [[-1] * (K + 1) for _ in range(M + 1)]
dp[0][0] = 0.0

for i in range(1, M + 1):
    exp_s = sents[i - 1][2] / avg_rate
    is_line_end = (i == M) or (sents[i][0] != sents[i - 1][0])
    for j in range(i, K + 1):
        if i == M and j != K:
            continue
        plen = (cand[j - 1][1] - cand[j - 1][0]) if j <= len(cand) else 1.0
        pause_bonus = -min(1.2, plen) * (1.2 if is_line_end else 0.45)
        best_c = INF
        best_jp = -1
        for jp in range(max(i - 1, j - 6), j):
            if dp[i - 1][jp] >= INF:
                continue
            act_s = B_s[j] - B_s[jp]
            if act_s < 0.2:
                continue
            err = act_s - exp_s
            bound_pen = 0.0
            if act_s < exp_s * 0.45:
                bound_pen = 45.0
            elif act_s > exp_s * 2.4 + 2.0:
                bound_pen = 25.0
            cost = dp[i - 1][jp] + (err * err) / max(0.5, exp_s) + pause_bonus + bound_pen
            if cost < best_c:
                best_c = cost
                best_jp = jp
        dp[i][j] = best_c
        prv[i][j] = best_jp

# Backtrack
bounds = [0] * (M + 1)
cur = K
for i in range(M, 0, -1):
    bounds[i] = cur
    cur = prv[i][cur]

# Map line index -> (start_time, end_time)
line_t0 = {}
line_t1 = {}
for i in range(M):
    li, ptxt, _ = sents[i]
    t0 = B_t[bounds[i]]
    t1 = cand[bounds[i + 1] - 1][0] if bounds[i + 1] <= len(cand) else DUR
    if li not in line_t0:
        line_t0[li] = round(t0, 3)
    line_t1[li] = round(t1, 3)

out_lines = [{"line": li, "t0": line_t0[li], "t1": line_t1[li], "text": raw_lines[li]} for li in range(len(raw_lines))]
with open(os.path.join(VID_DIR, "line_timestamps_dp.json"), "w", encoding="utf-8") as f:
    json.dump(out_lines, f, indent=2, ensure_ascii=False)

print("\n--- FIRST 22 LINES (DP FORCED PAUSE ALIGNMENT) ---")
for row in out_lines[:22]:
    print(f"L{row['line']:03d}  {row['t0']:6.2f}s -> {row['t1']:6.2f}s ({row['t1']-row['t0']:4.1f}s) | {row['text'][:62]}")

print("\n--- LAST 12 LINES (CH 9 CHECK) ---")
for row in out_lines[-12:]:
    print(f"L{row['line']:03d}  {row['t0']:6.2f}s -> {row['t1']:6.2f}s ({row['t1']-row['t0']:4.1f}s) | {row['text'][:62]}")
