"""e37 mix (template e36): SFX only, no music, no crowd. Voice EQ'd (HPF 80 Hz, +2.5 dB @ 3 kHz) and on top.
Synthesised bed: low room tone, a soft heart-monitor beep on every scene cut (the Elassy ECG trace), soft low hits on the 1999 board and
every scoreboard change (0-1, 0-2, 1-2, 2-2, 3-1), and a final beep on the loop shot.
Every SFX layer sits >= 20 dB under the voice's active RMS, ducked a further 6 dB while the voice talks.
Writes assets/sfx/sfx.wav (preview stem) and out/mix.wav (48 kHz mono, -14 LUFS, limited to -2.4 dB so the AAC files stay under -1.5 dBTP), prints the levels."""
import numpy as np, subprocess, os, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import build

SR = 48000
REL = {"room": -36, "beep": -26, "hits": -24}  # loudest 400 ms of each layer, dB vs voice active RMS, before ducking
DUCK = -6


def load(path, af=None):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path] + (["-af", af] if af else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).astype(np.float64)


def active_rms(x):
    f = x[: len(x) // 960 * 960].reshape(-1, 960)
    r = np.sqrt((f ** 2).mean(1))
    a = r[r > r.max() * 0.06]
    return np.sqrt((a ** 2).mean()) if len(a) else 1e-9


def lp(x, hz):  # FFT low-pass with a gentle 3rd-order roll-off
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (f / hz) ** 6), len(x))


N = int(build.TOTAL * SR)
B, WT = build.B, build.WT
rng = np.random.default_rng(37)
t_ax = np.arange(N) / SR


def put(dst, x, t):
    i = int(t * SR); dst[i:i + len(x)] += x[: N - i]


vo = load("assets/vo.wav", "highpass=f=80:poles=2,equalizer=f=3000:t=q:w=1.0:g=2.5")
voice = np.zeros(N); put(voice, vo, build.LEAD)
v_rms = active_rms(voice)

room = lp(np.cumsum(rng.normal(0, 1, N)) * 0.02 + rng.normal(0, 0.3, N), 180)
room -= np.convolve(room, np.ones(4800) / 4800, mode="same")
room *= 1 + 0.15 * np.sin(2 * np.pi * t_ax / 7)


def thump(f0, f1, dur, amp=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-tt / (dur * 0.35))
    env = (1 - np.exp(-tt / 0.004)) * np.exp(-tt / (dur * 0.3))
    return amp * env * np.sin(2 * np.pi * np.cumsum(f) / SR)


def beep_one(dur=0.14, f=1000):
    tt = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, tt / 0.004) * np.minimum(1, (dur - tt) / 0.03)
    return env * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt))


beep = np.zeros(N)
for b in B[1:-1]:  # the ECG trace peaks ~0.2 s into each scene
    put(beep, beep_one(), b + 0.2)
put(beep, beep_one(), B[0] + 0.05)  # beep logo on frame 1
put(beep, beep_one(), B[-1] - 1.2)  # near the loop


def clank(dur=1.6):
    """Metal cell door: a few inharmonic partials with fast decay + a short noise burst, low-passed a little."""
    n = int(dur * SR); tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt / d) for f, a, d in ((211, 1, .5), (347, .7, .35), (563, .5, .25), (931, .35, .15), (1460, .2, .08)))
    x += rng.normal(0, 1, n) * np.exp(-tt / 0.02) * 0.8
    x += thump(70, 40, dur, 0.8)
    return lp(x, 3000)


hits = np.zeros(N)
for ti in (WT[0][-1] - 0.05, B[3] + 0.05, B[6] + 0.05):
    n = int(1.4 * SR)
    put(hits, thump(56, 34, 1.4) + lp(rng.normal(0, 1, n), 110) * np.exp(-np.arange(n) / SR / 0.2) * 0.9, ti)

layers = {"room": room, "beep": beep, "hits": hits}


def st_max(x):  # loudest 400 ms window RMS
    w = int(0.4 * SR); f = x[: len(x) // w * w].reshape(-1, w)
    return np.sqrt((f ** 2).mean(1)).max()


for k, x in layers.items():
    x *= v_rms * 10 ** (REL[k] / 20) / st_max(x)

env = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same")
talking = np.clip(env / (env.max() * 0.08), 0, 1)
talking = np.convolve(talking, np.ones(4800) / 4800, mode="same")
sfx = sum(layers.values()) * 10 ** (DUCK * talking / 20)
fade = np.ones(N); k = int(0.3 * SR); fade[-k:] = np.linspace(1, 0, k); sfx *= fade
mix = voice + sfx

os.makedirs("out", exist_ok=True); os.makedirs("assets/sfx", exist_ok=True)
for path, x, af in (("out/mix.wav", mix, "loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.4dB,aresample=192000,alimiter=limit=0.76:attack=1:release=60:level=disabled,aresample=48000"), ("assets/sfx/sfx.wav", sfx, None)):
    x.astype(np.float32).tofile("out/tmp.f32")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "out/tmp.f32"] + (["-af", af] if af else []) +
                   ["-ar", "48000", path], check=True)
os.remove("out/tmp.f32")
db = lambda a, b: 20 * np.log10((a + 1e-12) / (b + 1e-12))
print("layer loudest-400ms vs voice active RMS (before duck):", {k: round(db(st_max(x), v_rms), 1) for k, x in layers.items()})
w = int(0.4 * SR); fr = sfx[: N // w * w].reshape(-1, w)
print("loudest 400 ms SFX window vs voice active RMS: %.1f dB" % db(np.sqrt((fr ** 2).mean(1)).max(), v_rms))
print("sfx peak vs voice peak: %.1f dB" % db(np.abs(sfx).max(), np.abs(voice).max()))
