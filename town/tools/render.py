# Render frames of a story in the open Blender, in chunks (each socket call stays under the timeout).
# usage: python render.py <story_dir> <a> <b> [--rebuild] [--chunk 200] [--frames f1,f2,...] [--out DIR] [--pct 67]
# --pct 67 renders 720x1280 (about 2x faster); assemble.sh upscales to 1080x1920.
# NOTE (2026-12-17): use --chunk 1 for full renders. Several renders inside one socket call slow EEVEE from ~3 s to ~46 s
# per frame on this PC (the GPU is never released back to the UI loop); one frame per call stays at ~3 s.
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from bl import run

args = sys.argv[1:]
story = os.path.abspath(args[0]).replace("\\", "/")
rebuild = "--rebuild" in args
chunk = int(args[args.index("--chunk") + 1]) if "--chunk" in args else 200
out = args[args.index("--out") + 1] if "--out" in args else f"{story}/render/frames"
pct = int(args[args.index("--pct") + 1]) if "--pct" in args else 100
engine = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "engine", "render_frames.py")).replace("\\", "/")
src = open(engine, encoding="utf-8").read()
if "--frames" in args:
    ranges = [(int(f), int(f)) for f in args[args.index("--frames") + 1].split(",")]
else:
    a, b = int(args[1]), int(args[2])
    ranges = [(x, min(b, x + chunk - 1)) for x in range(a, b + 1, chunk)]
for i, (a, b) in enumerate(ranges):
    head = f'STORY = r"{story}/shots.py"\nFA, FB = {a}, {b}\nOUT = r"{out}"\nREBUILD = {rebuild and i == 0}\nPCT = {pct}\nimport sys\nsys.path.insert(0, r"{os.path.dirname(engine)}")\n'
    r = run(head + src, timeout=3000)
    res = r.get("result", {})
    print(a, b, (res.get("result") or str(r))[-300:].strip())
    if r.get("status") != "success":
        break
