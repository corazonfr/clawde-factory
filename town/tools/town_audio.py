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

# optional weather cues (complain-cloud): RAIN [(t0, t1, rel_db)], THUNDER [t], PUFF [t], DRIP [t]
def rain_bed(dur, seed):
    r = rng(seed); n = ns(dur)
    x = np.stack([r.standard_normal(n), r.standard_normal(n)])
    x = hp(lp(x, 7000, 2), 900, 2)
    for kk in range(int(dur * 25)):  # fat drops on top
        t0 = r.uniform(0, max(0.01, dur - 0.05)); f0 = r.uniform(1400, 3200)
        tt = np.arange(ns(0.03)) / SR
        d = np.sin(2 * np.pi * f0 * tt * (1 + 2 * tt)) * np.exp(-tt / 0.006) * r.uniform(0.5, 2.0)
        i0 = ns(t0); x[kk % 2, i0:i0 + len(d)] += d[: n - i0]
    return x
def thunder(seed):
    r = rng(seed); dur = 2.4; n = ns(dur); tt = np.arange(n) / SR
    boom = lp(r.standard_normal(n), 160, 2) * np.exp(-tt / 0.7) * (1 + 0.6 * np.sin(2 * np.pi * 3.1 * tt))
    crack = hp(r.standard_normal(n), 1500, 2) * np.exp(-tt / 0.05)
    x = boom / (np.max(np.abs(boom)) + 1e-9) + 0.5 * crack / (np.max(np.abs(crack)) + 1e-9)
    return np.stack([x, np.roll(x, 90)])
def plink(f0, seed):
    tt = np.arange(ns(0.12)) / SR
    return np.sin(2 * np.pi * f0 * tt * (1 + 1.5 * tt)) * np.exp(-tt / 0.03)
for kk, (a, b, d) in enumerate(getattr(C, "RAIN", [])):
    ev("rain", a, fades(rain_bed(b - a, 900 + kk), 0.25, 0.35), d)
for kk, t0 in enumerate(getattr(C, "THUNDER", [])):
    ev("thunder", t0 - 0.02, thunder(950 + kk), -6)
for t0 in getattr(C, "PUFF", []):
    ev("cloud puff", t0 - 0.03, G.whoosh(0.3, R(), peak=0.15, f_lo=250, f_hi=1200), -11)
for kk, t0 in enumerate(getattr(C, "DRIP", [])):
    ev("drip", t0, plink(1500 + 180 * (kk % 3), kk), -12)
# optional fireworks (interrupt-colour): FIREWORK [(t, rel_db)] - a deep pop plus a fizzy crackle tail
def firework_pop(seed):
    r = rng(seed); dur = 1.6; n = ns(dur); tt = np.arange(n) / SR
    boom = lp(r.standard_normal(n), 220, 2) * np.exp(-tt / 0.18)
    crack = np.zeros(n)
    for kk in range(60):
        i0 = ns(0.12 + r.uniform(0, 1.2) ** 1.5); L = ns(0.008)
        if i0 + L < n: crack[i0:i0 + L] += r.standard_normal(L) * r.uniform(0.2, 1.0) * np.exp(-(i0 / SR) / 0.8)
    crack = hp(crack, 2500, 2)
    x = boom / (np.max(np.abs(boom)) + 1e-9) + 0.45 * crack / (np.max(np.abs(crack)) + 1e-9)
    return np.stack([x, np.roll(x, 60 + 30 * (seed % 5))])
for kk, (t0, d) in enumerate(getattr(C, "FIREWORK", [])):
    ev("firework", t0, firework_pop(700 + kk), d)

# optional air leaks (brag-head): HISS [(t, length, rel_db)] - a balloon letting its air out, falling in pitch
def air_hiss(dur, seed):
    r = rng(seed); n = ns(dur); tt = np.arange(n) / SR
    x = r.standard_normal(n); k = np.clip(tt / dur, 0, 1)
    x = hp(lp(x, 9000, 2), 3200, 2) * (1 - k) + hp(lp(x, 5000, 2), 1500, 2) * k
    x *= np.minimum(1, tt / 0.02) * (1 - k) ** 0.6 * (1 + 0.25 * np.sin(2 * np.pi * 23 * tt))
    return np.stack([x, np.roll(x, 40)])
for kk, (t0, dl, d) in enumerate(getattr(C, "HISS", [])):
    ev("air hiss", t0, air_hiss(dl, 800 + kk), d)

# optional doors (door-gravity): SLAM [(t, rel_db)] - a heavy wooden slam; CLICK [t] - a soft latch
def door_slam(seed, big=False):
    r = rng(seed); dur = 1.1 if big else 0.6; n = ns(dur); tt = np.arange(n) / SR
    thud = np.sin(2 * np.pi * (62 if big else 85) * tt * (1 - 0.25 * tt)) * np.exp(-tt / (0.16 if big else 0.08))
    wood = lp(hp(r.standard_normal(n), 120, 2), 1400, 2) * np.exp(-tt / (0.07 if big else 0.035))
    crack = hp(r.standard_normal(n), 1800, 2) * np.exp(-tt / 0.008)
    rattle = np.zeros(n)
    for kk in range(4):
        i0 = ns(0.07 + 0.045 * kk); L = ns(0.02)
        rattle[i0:i0 + L] += r.standard_normal(L) * np.exp(-np.arange(L) / SR / 0.005) * 0.3 ** kk
    nrm = lambda x: x / (np.max(np.abs(x)) + 1e-9)
    x = nrm(thud) + 0.8 * nrm(wood) + 0.45 * nrm(crack) + 0.15 * nrm(lp(rattle, 3000, 1))
    return np.stack([x, np.roll(x, 50)])
def latch(seed):
    r = rng(seed); n = ns(0.16); tt = np.arange(n) / SR; x = np.zeros(n)
    for t0, g in ((0.0, 0.6), (0.06, 1.0)):
        i0 = ns(t0); u = tt[: n - i0]
        x[i0:] += g * (np.sin(2 * np.pi * 2300 * u) * np.exp(-u / 0.006) + 0.5 * r.standard_normal(n - i0) * np.exp(-u / 0.002) + 0.5 * np.sin(2 * np.pi * 620 * u) * np.exp(-u / 0.012))
    return x
for kk, (t0, d) in enumerate(getattr(C, "SLAM", [])):
    ev("door slam", t0, door_slam(820 + kk, d > -3.5), d)
for kk, t0 in enumerate(getattr(C, "CLICK", [])):
    ev("latch click", t0, latch(860 + kk), -10)

# optional pops and glass (not-me-copies): POP [(t, rel_db)] - a round cork-like pop; GLASS [(t, rel_db)] - a window breaking
def cork_pop(seed):
    r = rng(seed); n = ns(0.16); tt = np.arange(n) / SR; f0 = r.uniform(330, 460)
    f = f0 * (1 + 1.6 * np.minimum(1, tt / 0.035))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt / 0.002) * np.exp(-tt / 0.03)
    return x + 0.35 * lp(r.standard_normal(n), 2500, 1) * np.exp(-tt / 0.006)
def glass_break(seed):
    r = rng(seed); n = ns(1.1); x = np.zeros((2, n)); tt = np.arange(n) / SR
    x += hp(r.standard_normal(n), 2200, 2) * np.exp(-tt / 0.03) * 0.8
    for kk in range(46):  # shards: short inharmonic rings, most of them early
        i0 = ns(0.7 * r.uniform(0, 1) ** 2); u = tt[: n - i0]; f = r.uniform(2300, 7200); d = r.uniform(0.015, 0.07); a = r.uniform(0.08, 0.3); pn = r.uniform(0.2, 0.8)
        y = a * (np.sin(2 * np.pi * f * u) + 0.5 * np.sin(2 * np.pi * f * 1.53 * u)) * np.exp(-u / d)
        x[0, i0:] += y * pn; x[1, i0:] += y * (1 - pn)
    return x
for kk, (t0, d) in enumerate(getattr(C, "POP", [])):
    ev("pop", t0, cork_pop(880 + kk), d, 0.25 * (-1) ** kk)
for kk, (t0, d) in enumerate(getattr(C, "GLASS", [])):
    ev("glass", t0, glass_break(940 + kk), d)

# optional time stops (five-more-minutes): FREEZE [(t, rel_db)] - a glassy run down that locks with a tick; THAW [(t, rel_db)] - the run back up
def time_stop(seed, up=False):
    r = rng(seed); n = ns(0.9); tt = np.arange(n) / SR; x = np.zeros((2, n))
    notes = [96, 93, 91, 88, 86, 84, 81, 79]
    for kk, m in enumerate(notes[::-1] if up else notes):
        i0 = ns(0.035 * kk); u = tt[: n - i0]; f = F(m)
        y = (np.sin(2 * np.pi * f * u) + 0.4 * np.sin(2 * np.pi * f * 2.76 * u)) * np.exp(-u / 0.12); p = 0.2 + 0.6 * kk / 7
        x[0, i0:] += y * p; x[1, i0:] += y * (1 - p)
    ice = hp(r.standard_normal(n), 5000, 2) * np.exp(-np.abs(tt - 0.28) / 0.07) * 0.25
    x += ice
    if not up:
        i0 = ns(0.3); u = tt[: n - i0]; x[:, i0:] += 1.6 * np.sin(2 * np.pi * 180 * u) * np.exp(-u / 0.035)
    return x
for kk, (t0, d) in enumerate(getattr(C, "FREEZE", [])):
    ev("time stop", t0 - 0.12, time_stop(1000 + kk), d)
for kk, (t0, d) in enumerate(getattr(C, "THAW", [])):
    ev("time start", t0 - 0.3, time_stop(1050 + kk, True), d)

# optional single hand claps (clap-grows): CLAP [(t, rel_db)] - three fast skin slaps and a short cupped-hand body
def hand_clap(seed):
    r = rng(seed); n = ns(0.22); tt = np.arange(n) / SR; x = np.zeros(n); fc = r.uniform(1000, 1400)
    for d0, g0 in ((0.0, 0.5), (0.009, 0.7), (0.019, 1.0)):
        i0 = ns(d0); u = tt[: n - i0]; x[i0:] += g0 * r.standard_normal(n - i0) * np.exp(-u / (0.05 if d0 > 0.015 else 0.005))
    y = hp(lp(x, fc * 2.2, 2), fc * 0.55, 2); y = y / (np.max(np.abs(y)) + 1e-9) + 0.25 * hp(x, 3000, 2) / (np.max(np.abs(x)) + 1e-9) * np.exp(-tt / 0.012)
    return np.stack([y, np.roll(y, 25)])
for kk, (t0, d) in enumerate(getattr(C, "CLAP", [])):
    ev("hand clap", t0 - 0.015, hand_clap(1100 + kk), d)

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
