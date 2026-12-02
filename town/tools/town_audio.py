# Music bed + SFX + mix for an "In This Town" short. Story-specific cues come from <story>/audio_cues.py:
#   DUR (seconds), SHRINK [times], GROW [times], GASP [times], CHEER [times], CLUNK [times], BELL [times], WHOOSH [times],
#   MURMUR [(t0, t1)].
# Music: our own bouncy pizzicato/glock loop at 124 bpm in C major, ducked 4 dB under the voice, ~9 LU under it.
# Master: -14 LUFS integrated, limiter ceiling -1.6 dBFS. 48 kHz stereo, exact length.
# usage: python town_audio.py <story_dir>
import os, sys, json, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../.claude/skills/cartoon-3d-short/templates/audio"))
from dsp import SR, ns, rng, lp, hp, pan, place, fades, dbg, integrated, momentary_max, true_peak, read_wav, write_wav, make_ir, convolve_st, colored
import instruments as I
import sfx_gen as G

story = os.path.abspath(sys.argv[1])
spec = importlib.util.spec_from_file_location("cues", os.path.join(story, "audio_cues.py"))
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
DUR = C.DUR; N = ns(DUR); F = I.m2f
W = json.load(open(os.path.join(story, "voice", "words.json")))
Q = 60 / 124
_s = [7000]
def R():
    _s[0] += 1; return rng(_s[0])

# ---------------- music ----------------
mus = np.zeros((2, N)); send = np.zeros((2, N))
def add(x, t, p=0.0, g=1.0):
    if t >= DUR: return
    x = pan(x, p) if np.ndim(x) == 1 else x
    place(mus, x, t, g); place(send, x, t, g * 0.12)
CH = {"C": (36, [60, 64, 67]), "G": (31, [59, 62, 67]), "Am": (33, [60, 64, 69]), "F": (29, [60, 65, 69])}
PROG = ["C", "G", "Am", "F"]
MEL = [(0, 72), (1, 76), (1.5, 79), (2, 77), (3, 76), (4, 74), (5, 72), (5.5, 74), (6, 76), (7, 72),
       (8, 72), (9, 76), (9.5, 79), (10, 81), (11, 79), (12, 77), (13, 76), (13.5, 74), (14, 72)]
bar = 4 * Q
t = 0.15
k = 0
while t < DUR - 0.5:
    lo, tri = CH[PROG[k % 4]]
    for b in range(4):
        tb = t + b * Q
        add(I.pluck(F(lo + 12), 0.42, R(), 0.3, 0.45), tb, -0.2)
        add(I.pluck(F(tri[b % 3] + 12), 0.28, R(), 0.22, 0.7), tb + Q / 2, 0.25)
        if b % 2: add(I.brush(0.2, R()), tb, 0.3)
    if (k // 4) % 2 == 1:  # every other 4 bars: the glock melody
        for (bt, m) in MEL:
            if bt < 16 and (k % 4) * 4 <= bt < (k % 4) * 4 + 4:
                add(I.glock(F(m + 12), 0.26, R(), 0.6), t + (bt - (k % 4) * 4) * Q, 0.35)
    t += bar; k += 1
music = mus + 0.4 * convolve_st(send.mean(0), make_ir(0.9, 5, pre=0.01))
music = hp(music, 40, 2)

# ---------------- voice ----------------
voice, sr = read_wav(os.path.join(story, "voice", "voice.wav"))
if voice.ndim == 1: voice = voice[None, :]
assert sr == SR, sr
if voice.shape[0] == 1: voice = np.concatenate([voice, voice])
v = np.zeros((2, N)); v[:, : min(N, voice.shape[1])] = voice[:, :N]
VREF = momentary_max(v); VI = integrated(v)

# ---------------- SFX ----------------
S = np.zeros((2, N)); EV = []
def ev(name, t, x, rel_db, p=0.0):
    if t >= DUR or t < 0: return
    x = pan(x, p) if np.ndim(x) == 1 else x
    m = momentary_max(x)
    if np.isfinite(m): x = x * dbg(VREF + rel_db - m)
    place(S, x, t); EV.append((t, name, rel_db))

def sweep(f0, f1, dur, seed, wob=0.0):
    tt = np.arange(ns(dur)) / SR
    f = f0 * (f1 / f0) ** (tt / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    if wob: x *= 1 + wob * np.sin(2 * np.pi * 18 * tt)
    return x * np.minimum(1, tt / 0.01) * np.exp(-tt / (dur * 0.6))

def crowd(dur, n, seed):
    r = rng(seed); out = np.zeros((2, ns(dur)))
    for kk in range(n):
        base, sc = (r.uniform(100, 150), 1.0) if kk % 2 else (r.uniform(180, 240), 1.15)
        out += pan(lp(G.babble(dur, r, base, sc, r.uniform(3.6, 4.6), 0.7, fmax=3400), 3000, 1) * r.uniform(0.4, 1), r.uniform(-0.8, 0.8))
    return out

for t0 in C.SHRINK:
    ev("shrink bwoop", t0 - 0.03, sweep(900, 220, 0.32, 1, 0.25), -10)
for t0 in C.GROW:
    ev("grow bwoop", t0, sweep(260, 880, 0.4, 2, 0.2), -13)
for t0 in C.GASP:
    ev("crowd gasp", t0 - 0.05, np.sum([np.pad(G.whoa(R()), (ns(0.05 * kk), 0)) for kk in range(1)], axis=0), -12)
    ev("crowd gasp 2", t0, crowd(0.8, 10, 31), -14)
for t0 in C.CHEER:
    ev("applause", t0, G.applause(2.6, R(), people=30), -14)
for t0 in C.CLUNK:
    ev("spotlight clunk", t0 - 0.05, G.push_thump(R()), -9)
for t0 in C.BELL:
    for kk, m in enumerate((79, 76)):
        ev("school bell", t0 + kk * 0.35, I.glock(F(m), 0.6, R(), 1.4), -14)
for t0 in C.WHOOSH:
    ev("time-skip whoosh", t0 - 0.2, G.whoosh(0.45, R(), peak=0.3), -15)
for a, b in C.MURMUR:
    x = crowd(b - a, 12, 41)
    ev("audience murmur", a, fades(x, 0.3, 0.4), -22)

# ---------------- mix ----------------
def env_db(spans, depth, pre=0.06, post=0.1):
    tt = np.arange(0, DUR, 0.01); g = np.zeros_like(tt)
    for a, b in spans: g[(tt > a - pre) & (tt < b + post)] = depth
    g = np.convolve(g, np.ones(20) / 20, mode="same")
    return np.interp(np.arange(N) / SR, tt, g)
duck = dbg(env_db([(x["start"], x["end"]) for x in W], -4.0))
mu = music * dbg(VI - 9.0 - integrated(music)) * duck[None, :]
mix0 = v + mu + S
y = mix0 * dbg(-14.0 - integrated(mix0))
ceil = dbg(-1.6)
pk = np.max(np.abs(y), axis=0)
pk = np.maximum.reduce([np.roll(pk, -kk) for kk in range(0, ns(0.003), 8)])
g = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
a = np.exp(-1 / (0.08 * SR)); gs = g.copy()
for i in range(1, len(gs)): gs[i] = min(g[i], a * gs[i - 1] + (1 - a) * g[i])
y = y * gs[None, :]
for it in range(3):
    y = y * dbg(-14.0 - integrated(y)); y = np.clip(y, -ceil, ceil)
end = ns(DUR - 0.2); y[:, end:] *= np.linspace(1, 0, N - end)[None, :]
os.makedirs(os.path.join(story, "audio"), exist_ok=True)
write_wav(os.path.join(story, "audio", "mix.wav"), y)
with open(os.path.join(story, "audio", "cues.md"), "w") as fh:
    fh.write(f"# Sound cues\n\nMix: {integrated(y):.1f} LUFS, TP {true_peak(y):.1f} dBTP, {N / SR:.2f} s\n\n| t | event | dB vs voice peak |\n|---|---|---|\n")
    for t0, nme, d in sorted(EV): fh.write(f"| {t0:.2f} | {nme} | {d} |\n")
print(f"mix: {integrated(y):.2f} LUFS, TP {true_peak(y):.2f}, {N / SR:.2f} s, {len(EV)} events")
