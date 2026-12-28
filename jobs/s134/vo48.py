"""whole-script take -> assets/vo.wav (trimmed, atempo), words.json, bounds.json via whisper word segments + difflib alignment."""
import json, subprocess, re, difflib, sys
TAKE, TEMPO = sys.argv[1], float(sys.argv[2])
M = __import__("os").path.expanduser("~/.cache/hyperframes/whisper/models/ggml-medium.en.bin")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", TAKE, "-af", f"silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={TEMPO},apad=pad_dur=0.25", "-ac", "1", "-ar", "48000", "assets/vo.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "assets/vo.wav", "-ar", "16000", "vo/vo16.wav"], check=True)
subprocess.run(["whisper-cli", "-m", M, "-f", "vo/vo16.wav", "-ojf", "-of", "vo/vo16", "-np", "-t", "8", "-ml", "1", "-sow"], capture_output=True, check=True)
segs = [s for s in json.load(open("vo/vo16.json"))["transcription"] if s["text"].strip()]
hyp = [(re.sub(r"[^a-z0-9]", "", s["text"].lower()), s["offsets"]["from"] / 1000) for s in segs]
lines = [l.split(" | ", 1)[1].split() for l in open("script.txt").read().strip().splitlines()]
ref = [re.sub(r"[^a-z0-9]", "", w.lower()) for l in lines for w in l]
t = [None] * len(ref)
for a, b, n in difflib.SequenceMatcher(None, ref, [h for h, _ in hyp], autojunk=False).get_matching_blocks():
    for k in range(n): t[a + k] = hyp[b + k][1]
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "assets/vo.wav"]))
known = [i for i, x in enumerate(t) if x is not None]; print("matched", len(known), "/", len(ref))
for i in range(len(t)):  # interpolate gaps
    if t[i] is None:
        p = max([k for k in known if k < i], default=None); q = min([k for k in known if k > i], default=None)
        tp, tq = (t[p] if p is not None else 0.0), (t[q] if q is not None else dur - 0.3)
        pi, qi = (p if p is not None else -1), (q if q is not None else len(t))
        t[i] = round(tp + (tq - tp) * (i - pi) / (qi - pi), 3)
words, k = [], 0
for l in lines: words.append([round(x, 3) for x in t[k:k + len(l)]]); k += len(l)
ends = [l[0] - 0.15 for l in words[1:]] + [dur - 0.25 - 0.35]   # ponytail: whisper -ml 1 drifts late at line ends; squeeze into the line
for l, e in zip(words, ends):
    if l[-1] > e: s0 = l[0]; k_ = (e - s0) / (l[-1] - s0); l[:] = [round(s0 + (x - s0) * k_, 3) for x in l]
bounds = [0.0] + [max(w[0] - 0.08, 0) for w in words[1:]] + [round(dur, 3)]
json.dump(words, open("words.json", "w")); json.dump(bounds, open("bounds.json", "w")); print("dur", dur, bounds)
