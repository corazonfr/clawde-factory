# Cut whole lines out of the take (no retake, credits) at the quietest 10 ms near each edge.
# times are seconds in a first 1.24x pass of the full take; usage: python cut_lines.py capped.wav cut.wav
import sys, wave, numpy as np
SPEED = 1.2403   # the timing pass below was read off a 1.24x file
CUTS = [(9.9, 11.53), (24.5, 25.46), (56.15, 57.38)]
w = wave.open(sys.argv[1]); sr = w.getframerate()
a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
def quiet(t):
    best = None
    for k in np.arange(t * SPEED - 0.12, t * SPEED + 0.12, 0.005):
        i = int(k * sr); r = np.sqrt(np.mean(a[i:i + sr // 100] ** 2))
        if best is None or r < best[0]: best = (r, i)
    print(f"{t}: rms {best[0]:.0f} at {best[1] / sr / SPEED:.2f}"); return best[1]
out, p = [], 0
for x, y in CUTS:
    i, j = quiet(x), quiet(y); s = a[p:i].copy(); n = sr // 100
    s[-n:] *= np.linspace(1, 0, n); out.append(s); a[j:j + n] *= np.linspace(0, 1, n); p = j
out.append(a[p:]); o = np.concatenate(out).astype(np.int16)
f = wave.open(sys.argv[2], "wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(o.tobytes()); f.close()
