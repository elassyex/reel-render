"""Fuzzy DP alignment of script words to the whisper transcript -> words.json + bounds.json (same format as align.py)."""
import json, re, difflib, subprocess
norm = lambda w: re.sub(r"[^ء-ي0-9]", "", w).replace("أ", "ا").replace("إ", "ا").replace("ة", "ه").replace("ى", "ي").replace("ض", "د").replace("ظ", "ض")
lines = [l.split(" | ", 1)[1].split() for l in open("script.txt", encoding="utf-8").read().strip().splitlines()]
tw = json.load(open("assets/transcript.json"))
sw = [w for l in lines for w in l]
A, B = [norm(w) for w in sw], [norm(w["text"]) for w in tw]
sim = lambda a, b: difflib.SequenceMatcher(None, a, b).ratio() if a and b else 0
n, m, GAP = len(A), len(B), -0.35
S = [[0.0] * (m + 1) for _ in range(n + 1)]; P = [[None] * (m + 1) for _ in range(n + 1)]
for i in range(1, n + 1): S[i][0] = i * GAP; P[i][0] = "u"
for j in range(1, m + 1): S[0][j] = j * GAP; P[0][j] = "l"
for i in range(1, n + 1):
    for j in range(1, m + 1):
        c = [(S[i-1][j-1] + sim(A[i-1], B[j-1]) * 2 - 0.6, "d"), (S[i-1][j] + GAP, "u"), (S[i][j-1] + GAP, "l")]
        S[i][j], P[i][j] = max(c)
t = [None] * n; i, j = n, m
while i > 0 and j > 0:
    if P[i][j] == "d":
        if sim(A[i-1], B[j-1]) >= 0.45: t[i-1] = tw[j-1]["start"]
        i, j = i - 1, j - 1
    elif P[i][j] == "u": i -= 1
    else: j -= 1
end = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "assets/vo.wav"]))
known = [k for k, x in enumerate(t) if x is not None]
print("matched", len(known), "/", n)
for k in range(n):
    if t[k] is None:
        p = max([q for q in known if q < k], default=None); q = min([q for q in known if q > k], default=None)
        tp, tq = (t[p] if p is not None else 0.3), (t[q] if q is not None else end - 0.3)
        pi, qi = (p if p is not None else -1), (q if q is not None else n)
        t[k] = round(tp + (tq - tp) * (k - pi) / (qi - pi), 2)
out, k = [], 0
for l in lines:
    out.append(t[k:k + len(l)]); k += len(l)
bounds = [0] + [round(max(o[0] - 0.12, 0), 2) for o in out[1:]] + [round(end, 2)]
json.dump(out, open("words.json", "w")); json.dump(bounds, open("bounds.json", "w"))
print(bounds)
