# One-word pop captions (ASS subtitles) from a words.json, for burning in with ffmpeg.
# usage: python captions.py words.json out.ass [--y 1180] [--size 118]
# Style of the format: lowercase single words, heavy white type with a thick black outline, centred a little below the
# middle, each word scaling in from 70 % over 80 ms. Punctuation is dropped (apostrophes kept).
import json, re, sys

src, out = sys.argv[1], sys.argv[2]
y = int(sys.argv[sys.argv.index("--y") + 1]) if "--y" in sys.argv else 1180
size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 190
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
Style: Word,Arial Black,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,9,4,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
lines = []
for i, w in enumerate(words):
    text = re.sub(r"[^\w']", "", w["word"]).lower()
    if not text:
        continue
    a = w["start"]
    b = words[i + 1]["start"] if i + 1 < len(words) else w["end"] + 0.4
    b = min(b, w["end"] + 0.6)
    pop = r"{\fscx70\fscy70\t(0,80,\fscx100\fscy100)}"
    lines.append(f"Dialogue: 0,{ts(a)},{ts(b)},Word,,0,0,0,,{{\\pos(540,{y})}}{pop}{text}")
open(out, "w", encoding="utf-8").write(head + "\n".join(lines) + "\n")
print(len(lines), "caption words")
