"""Own mix: voice EQ'd for clarity (HPF 80 Hz, +2.5 dB at 3 kHz), every SFX set relative to the voice active RMS
(all at least 20 dB under), SFX ducked a further 6 dB while the voice talks, bed pulled out after 'a few' so 'minutes.' lands dry before the loop.
Writes out/mix.wav (48 kHz mono) and prints voice-vs-SFX levels."""
import numpy as np, subprocess, os, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import build

SR = 48000
REL = {"drone": -29, "impact": -23.5, "wind": -25, "shutter": -27, "paper": -28}   # loudest 400 ms of each SFX, dB under voice active RMS, before ducking
DUCK = 6.0


def load(path, af=None):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path] + (["-af", af] if af else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).astype(np.float64)


def peak_win(x, w=int(0.4 * 48000)):
    return np.sqrt(np.convolve(x ** 2, np.ones(w) / w, mode="valid").max()) if len(x) > w else np.sqrt((x ** 2).mean())


def active_rms(x):
    f = x[: len(x) // 960 * 960].reshape(-1, 960)
    r = np.sqrt((f ** 2).mean(1))
    a = r[r > r.max() * 0.06]
    return np.sqrt((a ** 2).mean()) if len(a) else 1e-9


vo = load("assets/vo.wav", "highpass=f=80:poles=2,equalizer=f=3000:t=o:w=1.2:g=2.5")
N = int(build.TOTAL * SR)
voice = np.zeros(N); s = int(build.LEAD * SR); voice[s:s + len(vo)] = vo[: N - s]
v_rms = active_rms(vo)
voice[int(build.B[7] * SR):] *= 10 ** (1.5 / 20)  # payoff line lifted 1.5 dB
sfx = np.zeros(N)
for name, t, vol in build.sfx_events():
    x = load(f"assets/sfx/{name}.wav")
    x = x * v_rms * 10 ** (REL[name] / 20) / peak_win(x) * vol
    a = int(max(t, 0) * SR); b = min(N, a + len(x))
    fade = np.ones(b - a); k = min(int(0.4 * SR), len(fade)); fade[-k:] = np.linspace(1, 0, k)
    if name in ("drone", "static"):
        fade[:int(0.05 * SR)] = np.linspace(0, 1, int(0.05 * SR))
    sfx[a:b] += x[: b - a] * fade
# silence: bed pulled out after 'few' to the end (the loop restarts on the frame-0 impact)
g0, g1 = build.B[7] + build.wt(7, len(build.WT[7]) - 2) + 0.45, build.TOTAL
gate = np.ones(N); i0, r = int(g0 * SR), int(0.4 * SR)
gate[i0:] = 0; gate[i0 - r:i0] = np.linspace(1, 0, r)
sfx *= gate
# duck SFX while the voice talks
env = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode="same")
talking = np.clip(env / (env.max() * 0.08), 0, 1)
talking = np.convolve(talking, np.ones(4800) / 4800, mode="same")
sfx *= 10 ** (-DUCK * talking / 20)
mix = voice + sfx
os.makedirs("out", exist_ok=True)
mix.astype(np.float32).tofile("out/mix.f32")
# voice-led bus: gentle compression + limiter so -14 LUFS fits under -1.5 dBTP, then two-pass linear loudnorm
PRE = "acompressor=threshold=-22dB:ratio=3:attack=5:release=120:makeup=6dB,volume=4dB,alimiter=limit=0.45:attack=1:release=60:level=false"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "out/mix.f32", "-af", PRE, "out/pre.wav"], check=True)
import json as _j
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", "out/pre.wav", "-af", "loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
ms = _j.loads(log[log.rindex("{"):log.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "out/pre.wav", "-af",
                f"loudnorm=I=-14:TP=-2.0:LRA=11:linear=true:measured_I={ms['input_i']}:measured_TP={ms['input_tp']}:measured_LRA={ms['input_lra']}:measured_thresh={ms['input_thresh']}:offset={ms['target_offset']}",
                "-ar", "48000", "out/mix.wav"], check=True)
os.remove("out/pre.wav")
os.remove("out/mix.f32")
win = int(0.4 * SR)
sr_ = np.sqrt(np.convolve(sfx ** 2, np.ones(win) / win, mode="valid"))
print(f"voice active RMS {20*np.log10(v_rms):.1f} dBFS; loudest 400 ms SFX window {20*np.log10(sr_.max()/v_rms):.1f} dB vs voice;"
      f" SFX overall RMS {20*np.log10(np.sqrt((sfx**2).mean())/v_rms):.1f} dB vs voice; silence beat {g0:.2f}-{g1:.2f}s")
for a in range(0, int(build.TOTAL), 4):
    seg = slice(a * SR, (a + 4) * SR)
    rv, rs = np.sqrt((voice[seg] ** 2).mean()) + 1e-9, np.sqrt((sfx[seg] ** 2).mean()) + 1e-9
    print(f"{a:2d}s sfx vs voice {20 * np.log10(rs / rv):6.1f} dB")
