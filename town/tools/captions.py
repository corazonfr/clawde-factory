# One-word pop captions (ASS subtitles) from a words.json, for burning in with ffmpeg.
# usage: python captions.py words.json out.ass [--style small|big] [--y N] [--size N]
# small (default, matches the top "In this town/world" channels as of Dec 2026): one word at a time, case as spoken,
#   white bold sans with a thin dark outline and soft shadow, dead centre of the frame, a gentle 90->100 % pop.
# big (the first short's look): lowercase Arial Black, thick outline, a little below centre, 70->100 % pop.
# Punctuation is dropped (apostrophes kept).
import json, re, sys

src, out = sys.argv[1], sys.argv[2]
style = sys.argv[sys.argv.index("--style") + 1] if "--style" in sys.argv else "small"
D = {"small": dict(y=960, size=110, font="Arial", outline=4, shadow=2, lower=False, pop=90),
     "big": dict(y=1180, size=190, font="Arial Black", outline=9, shadow=4, lower=True, pop=70)}[style]
y = int(sys.argv[sys.argv.index("--y") + 1]) if "--y" in sys.argv else D["y"]
size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else D["size"]
words = json.load(open(src, encoding="utf-8"))

def ts(t):
    t = max(0.0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,{D['font']},{size},&H00FFFFFF,&H00FFFFFF,&H00141414,&H80000000,1,0,0,0,100,100,0,0,1,{D['outline']},{D['shadow']},5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
lines = []
for i, w in enumerate(words):
    text = re.sub(r"[^\w']", "", w["word"])
    text = text.lower() if D["lower"] else text
    if not text:
        continue
    a = w["start"]
    b = words[i + 1]["start"] if i + 1 < len(words) else w["end"] + 0.4
    b = min(b, w["end"] + 0.6)
    pop = "{\\fscx%d\\fscy%d\\t(0,70,\\fscx100\\fscy100)}" % (D["pop"], D["pop"])
    lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Word,,0,0,0,,{{\\pos(540,{y})}}{pop}{text}")
open(out, "w", encoding="utf-8").write(head + "\n".join(lines) + "\n")
print(len(lines), "caption words")
