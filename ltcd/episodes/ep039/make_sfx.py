"""synthesizes this episode's sounds: honk.wav (air horn), honk_far.wav, bikehorn.wav, beep.wav (reversing), brake.wav (air brakes)."""
import numpy as np, wave, os
SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
def save(name, x):
    x = x / (np.abs(x).max() + 1e-9) * 0.9
    with wave.open(os.path.join(HERE, name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
def tt(d): return np.arange(int(d * SR)) / SR
def env(d, a, r):
    t = tt(d); e = np.ones_like(t); e = np.minimum(e, t / a); e = np.minimum(e, (d - t) / r); return np.clip(e, 0, 1)
def saw(f, t): return 2 * ((f * t) % 1.0) - 1
def lp(x, a):
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def horn(d, f1=233.0, f2=294.0):
    t = tt(d); vib = 1 + 0.004 * np.sin(2 * np.pi * 5 * t)
    x = saw(f1 * vib, t) + 0.8 * saw(f2 * vib, t) + 0.5 * saw(f1 * 2.003, t)
    return lp(x, 0.18) * env(d, 0.03, 0.12)
save("honk.wav", horn(0.9))
far = np.zeros(int(2.0 * SR))
rng = np.random.default_rng(39)
for k in range(9):
    h = horn(0.7, 233 * rng.uniform(0.9, 1.1), 294 * rng.uniform(0.9, 1.1)) * rng.uniform(0.5, 1.0)
    i = int(rng.uniform(0, 1.2) * SR); far[i:i + len(h)] += h[: len(far) - i]
save("honk_far.wav", lp(far, 0.08))
t = tt(0.32)
f = 620 + 180 * np.exp(-t * 10)
b = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / SR)
save("bikehorn.wav", np.tanh(2.5 * b) * env(0.32, 0.01, 0.12))
t = tt(0.22)
save("beep.wav", np.sin(2 * np.pi * 1050 * t) * env(0.22, 0.005, 0.02))
n = rng.standard_normal(int(0.9 * SR))
save("brake.wav", (n - lp(n, 0.2)) * env(0.9, 0.01, 0.5) * np.exp(-tt(0.9) * 1.5))
print("ok")
