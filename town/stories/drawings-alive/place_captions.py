# Move each caption clear of faces, signs and teeth, by shot. Run after captions.py: python place_captions.py
import re
src = open("shots.py", encoding="utf-8").read(); ns = {}
exec(re.search(r"SHOTS = \[.*?\]", src, re.S).group(0), ns); S = ns["SHOTS"]
MID = {1, 2, 4, 5, 8, 9, 12, 14, 15, 16, 17, 20}      # the middle of the frame is free
LOW = {32, 35, 45, 46, 47}                           # dragon mouths and tiny Mia
out = []
for ln in open("captions.ass", encoding="utf-8"):
    m = re.match(r"Dialogue: 0,(\d+):(\d+):([\d.]+)", ln)
    if m:
        t = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) + 0.03
        n = sum(t >= x for x in S); y = 960 if n in MID else 1620 if n in LOW else 1330
        ln = re.sub(r"pos\(540,\d+\)", f"pos(540,{y})", ln)
    out.append(ln)
open("captions.ass", "w", encoding="utf-8", newline="\n").writelines(out)
