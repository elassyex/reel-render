"""Writes the HyperFrames project for the Space Gets Deeper Short 'BepiColombo reaches Mercury' (s47, from s46).
Adapted from s36: index.html + compositions/sN.html per script line + captions. Real 1919 plates/press + tagged modern images, slow push-ins."""
import json, os, subprocess, math

os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
LEAD = 0.05
LOOP = 0.45  # last seconds: overlays cross-fade back to the frame-0 badge + 'Einstein' caption
SCENES = [l.split(" | ", 1) for l in open("script.txt", encoding="utf-8").read().strip().splitlines()]
WT = [[t + LEAD for t in line] for line in json.load(open("words.json"))]
B = [b + LEAD for b in json.load(open("bounds.json"))]
B[0] = 0.0


def dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


TOTAL = round(dur("assets/vo.wav") + LEAD + 0.5, 2)  # last word ends ~0.5 s before the final frame
B[-1] = TOTAL
P = json.load(open("points.json"))

# (image, cut) cut: int = word index in the line, float = seconds from the scene start
CFG = json.load(open("cfg.json"))
VIDS = set()
SHOTS = {k: [tuple(x) for x in v] for k, v in CFG["shots"].items()}
MOVES = {(sid, k, j): (("{scale:1.0}", "{scale:1.1}") if j % 2 == 0 else ("{scale:1.12}", "{scale:1.0}")) + ([540, 900],) for sid, sh in SHOTS.items() for j, (k, _) in enumerate(sh)}
MOVES[("L1", SHOTS["L1"][0][0], 0)] = ("{scale:1.0}", "{scale:1.06}", [540, 960])
MOVES[("L4", SHOTS["L4"][0][0], 0)] = ("{scale:1.18}", "{scale:1.28}", [540, 900])
LAST = list(SHOTS)[-1]; MOVES[(LAST, "f0", len(SHOTS[LAST]) - 1)] = ("{scale:1.0}", "{scale:1.0}", [540, 960])
EASE = {}; OVER = {}; RINGS = {}; FF = {}
BOARDS = {k: [tuple(x) for x in v] for k, v in CFG["boards"].items()}
HONEST = {}; TOPFF = ""
TAGS = {(s_, j): k for s_, sh in SHOTS.items() for j, (k, _) in enumerate(sh) if not (s_ == "L1" and j == 0) and k != "f0"}
UNDER = {}
CARDS = {}


def BS(txt, cls):
    return f' style="font-size:{int(84*13/len(txt))}px"' if cls == 'b-yel' and len(txt) > 13 else ''


def fmt(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def wt(i, k):
    return max(WT[i][min(k, len(WT[i]) - 1)] - B[i] - 0.06, 0)


def tt(i, x):
    return wt(i, x) if isinstance(x, int) else x


def move(sel, a, b, d, t0, ease="none"):
    return f'tl.fromTo("{sel}", {a}, {{...{b}, duration: {fmt(d)}, ease: "{ease}"}}, {fmt(t0)});'


def circle_path(cx, cy, rx=105, ry=78):
    """one hand-drawn loop around the figurine: starts upper left, overshoots the start."""
    pts = []
    for k in range(29):
        a = math.radians(-150 + k * 14)
        r = 1 + 0.06 * math.sin(k * 1.7) + 0.05 * k / 28
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a) - 4 * k / 28))
    return "M " + " L ".join(f"{x:.0f} {y:.0f}" for x, y in pts)




def scene_html(i, sid):
    n = sid.lower(); d = round(B[i + 1] - B[i], 2)
    shots = SHOTS[sid]
    cuts = [round(tt(i, c), 2) for _, c in shots] + [d]
    cuts[0] = 0
    js, layers, extra = [], [], ""
    for j, (key, _) in enumerate(shots):
        t0, t1 = cuts[j], cuts[j + 1]; sd = round(t1 - t0, 2)
        sel = f"#{n}-{j}-img"
        inner = f'<img src="assets/img/{key}.jpg" alt="" />'
        svg = []
        for name, w in UNDER.get((sid, j), []):
            (x0, y0), (x1, _) = P[key][name + "0"], P[key][name + "1"]
            uid = f"{n}-{j}-u-{name}"
            svg.append(f'<path id="{uid}" d="M {x0 - 6} {y0 + 2} Q {(x0 + x1) / 2:.0f} {y0 + 7} {x1 + 8} {y0 - 1}" fill="none" stroke="#ffd60a" stroke-width="7" stroke-linecap="round" stroke-dasharray="600" stroke-dashoffset="{600 if w is not None else 0}"/>')
            if w is not None:
                js.append(f'tl.to("#{uid}", {{strokeDashoffset:0, duration:0.3, ease:"power1.inOut"}}, {fmt(max(wt(i, w) - t0, 0) + t0)});')
        if (sid, j) in OVER:
            ok, o0, o1, ow, od = OVER[(sid, j)]
            inner += f'<img id="{n}-{j}-ov" src="assets/img/{ok}.jpg" alt="" style="opacity:{o0}" />'
            js.append(f'tl.to("#{n}-{j}-ov", {{opacity:{o1}, duration:{fmt(od)}, ease:"sine.inOut"}}, {fmt(t0 + tt(i, ow))});')
        if (sid, j) in RINGS:
            (cx, cy), rs, rd = RINGS[(sid, j)]
            cid = f"{n}-{j}-circ"
            svg.append(f'<path id="{cid}" d="{circle_path(cx + 10, cy, 150, 175)}" fill="none" stroke="#ffd60a" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1400" stroke-dashoffset="{1400 if rd else 0}"/>')
            if rd:
                js.append(f'tl.fromTo("#{cid}", {{strokeDashoffset:900}}, {{strokeDashoffset:0, duration:{fmt(rd)}, ease:"power1.out"}}, {fmt(t0 + rs)});')
        if (sid, j) in FF:
            fs = FF[(sid, j)]; f0 = 0 if fs == 0 else round(max(wt(i, fs), t0), 2)
            inner += f'<img id="{n}-{j}-ff" class="ff" src="assets/img/ff.png" alt="" style="opacity:{1 if f0 == 0 else 0}" />'
            if f0 > 0:
                js.append(f'tl.to("#{n}-{j}-ff", {{opacity:1, duration:0.5, ease:"sine.out"}}, {fmt(f0)});')
            if not (i == len(SCENES) - 1 and j == len(shots) - 1):  # loop frame: specks parked at frame-0 position
                js.append(f'tl.fromTo("#{n}-{j}-ff", {{y:0, x:0}}, {{y:-90, x:-25, duration:{fmt(sd)}, ease:"none"}}, {fmt(t0)});')
        if svg:
            inner += f'<svg class="layer" viewBox="0 0 {W} {H}">{"".join(svg)}</svg>'
        o = MOVES[(sid, key, j)][2]
        if key in VIDS:
            layers.append(f'<video id="{n}-{j}-img" class="clip layer vid" src="assets/vid/{key}.mp4" muted playsinline data-start="{fmt(t0)}" data-duration="{fmt(sd)}" data-track-index="{1 + j % 2}" style="transform-origin:540px 960px"></video>')
        else:
            layers.append(f'<div id="{n}-{j}" class="clip layer shot" data-start="{fmt(t0)}" data-duration="{fmt(sd)}" data-track-index="{1 + j % 2}"><div id="{n}-{j}-img" class="layer" style="transform-origin:{o[0]}px {o[1]}px">{inner}</div></div>')
        if "cr" in P.get(key, {}):
            extra += f'\n    <img class="clip cr" src="assets/img/{key}_cr.png" alt="" data-start="{fmt(t0)}" data-duration="{fmt(sd)}" data-track-index="3" style="left:{P[key]["cr"][0]}px;top:{P[key]["cr"][1]}px" />'
        if (sid, j) in TAGS:
            extra += f'\n    <img class="clip tag" src="assets/img/tag_{TAGS[(sid, j)]}.png" alt="" data-start="{fmt(t0)}" data-duration="{fmt(sd)}" data-track-index="5"{TOPFF if TAGS[(sid, j)] == "eva" else ""} />'
        a_, b_, _ = MOVES[(sid, key, j)]
        js.append(move(sel, a_, b_, sd, t0, EASE.get((sid, key, j), "none")))
        if (sid, j) in CARDS:  # transcript card sits above the moving plate, not inside it
            png, sw, hw = CARDS[(sid, j)]
            c0, ch = round(max(tt(i, sw), t0), 2), CARD_H[png]
            extra += (f'\n    <div id="{n}-card" class="clip card" data-start="{fmt(c0)}" data-duration="{fmt(t1 - c0)}" data-track-index="3" style="top:{CARD_TOP[png]}px">'
                      f'<img id="{n}-card-p" src="assets/img/{png}.png" alt="" style="height:{ch}px" />'
                      f'<img id="{n}-card-h" src="assets/img/{png}_hl.png" alt="" style="height:{ch}px;mix-blend-mode:multiply;clip-path:inset(0 100% 0 0)" /></div>')
            if c0 > 0:
                js.append(f'tl.fromTo("#{n}-card", {{opacity:0, y:40}}, {{opacity:1, y:0, duration:0.15, ease:"power3.out"}}, {fmt(c0)});')
            js.append(f'tl.to("#{n}-card", {{y:-36, rotation:1, duration:{fmt(t1 - c0 - 0.15)}, ease:"none"}}, {fmt(c0 + 0.15)});')
            js.append(f'tl.to("#{n}-card-h", {{clipPath:"inset(0 0% 0 0)", duration:0.7, ease:"power1.inOut"}}, {fmt(wt(i, hw))});')
    if sid == "L1":
        extra += f'\n    <img id="s1-badge" class="clip badge" src="assets/img/badge.png" alt="" data-start="0" data-duration="{fmt(d)}" data-track-index="4" />'
    if sid == SCENES[-1][0]:
        extra += f'\n    <img id="last-badge" class="clip badge" src="assets/img/badge.png" alt="" data-start="{fmt(d - LOOP)}" data-duration="{fmt(LOOP)}" data-track-index="5" />'
        js.append(f'tl.fromTo("#last-badge", {{opacity:0}}, {{opacity:1, duration:{fmt(LOOP - 0.25)}, ease:"none"}}, {fmt(d - LOOP)});')
    if sid in HONEST:
        extra += f'\n    <img id="{n}-hon" class="clip hon" src="assets/img/{HONEST[sid]}.png" alt="" data-start="0" data-duration="{fmt(d)}" data-track-index="4" />'
    for q, (txt, cls, a, b) in enumerate(BOARDS.get(sid, [])):
        t0 = tt(i, a); t1 = d if b is None else tt(i, b)
        if i == len(SCENES) - 1: t1 = min(t1, d - LOOP - 0.3)  # s43: no board on the loop frame
        extra += f'\n    <div id="{n}-board{q}" class="clip board {cls}" data-start="{fmt(t0)}" data-duration="{fmt(t1 - t0)}" data-track-index="{6 + q}"><span id="{n}-board{q}-t"{BS(txt, cls)}>{txt}</span></div>'
        if t0 > 0:
            js.append(f'tl.fromTo("#{n}-board{q}-t", {{scale:1.15, opacity:0}}, {{scale:1, opacity:1, duration:0.12, ease:"power3.out"}}, {fmt(t0)});')
    return f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; background: #000; }}
    .layer {{ position: absolute; inset: 0; }}
    .vid {{ width: 1080px; height: 1920px; object-fit: cover; }}
    .shot img {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
    .shot img.ff {{ height: 2100px; object-fit: fill; mix-blend-mode: screen; }}
    .card {{ position: absolute; left: 40px; top: 300px; width: 1000px; transform: rotate(-1.5deg); }}
    .card img {{ position: absolute; left: 0; top: 0; width: 1000px; }}
    .card #{n}-card-p {{ box-shadow: 0 14px 40px rgba(0,0,0,.6); }}
    .badge {{ position: absolute; left: 110px; top: 190px; width: 720px; }}
    .board {{ position: absolute; left: 0; right: 0; display: flex; justify-content: center; }}
    .board span {{ display: inline-block; font-family: "Montserrat"; font-weight: 900; line-height: 1.05; white-space: nowrap; direction: ltr; text-align: center;
      box-shadow: 0 10px 30px rgba(0,0,0,.5);
      clip-path: polygon(0 6%, 3% 0, 7% 7%, 12% 1%, 18% 5%, 26% 0, 34% 6%, 43% 1%, 52% 5%, 61% 0, 70% 6%, 79% 1%, 88% 5%, 95% 0, 100% 7%, 99% 50%, 100% 94%, 96% 100%, 89% 94%, 81% 100%, 72% 95%, 63% 100%, 54% 94%, 45% 100%, 36% 95%, 27% 100%, 18% 94%, 10% 100%, 4% 95%, 0 100%, 1% 50%); }}
    .b-red {{ top: 190px; }} .b-red span {{ background: #e3261c; color: #fff; font-size: 54px; padding: 18px 34px 22px; transform: rotate(-2deg); }}
    .b-yel {{ top: 1210px; justify-content: flex-start; padding-left: 130px; }} .b-yel span {{ background: #ffd60a; color: #111; font-size: 84px; padding: 18px 38px 22px; transform: rotate(-2.5deg); }}
    .b-wht {{ top: 230px; justify-content: flex-end; padding-right: 60px; }} .b-wht span {{ background: #f4f1ea; color: #111; font-size: 46px; padding: 14px 28px 18px; transform: rotate(2deg); text-align: right; }}
    .hon {{ position: absolute; left: 0; right: 0; margin: 0 auto; top: 170px; max-width: 860px; box-shadow: 0 10px 30px rgba(0,0,0,.55); }}
    .cr {{ position: absolute; }}
    .tag {{ position: absolute; left: 0; right: 0; margin: 0 auto; top: 110px; box-shadow: 0 8px 24px rgba(0,0,0,.5); }}
    .beam {{ position: absolute; left: 440px; top: 0; width: 200px; height: 1920px; background: linear-gradient(90deg, rgba(255,214,10,0) 0%, rgba(255,214,10,.22) 30%, rgba(255,214,10,.22) 70%, rgba(255,214,10,0) 100%);
      border-left: 4px dashed rgba(255,214,10,.8); border-right: 4px dashed rgba(255,214,10,.8); }}
    .beam-l {{ position: absolute; top: 520px; left: 50%; transform: translateX(-50%); white-space: nowrap; font-family: "Courier New"; font-weight: 700; font-size: 34px; color: #111; background: #ffd60a; padding: 6px 14px; }}
    .vig {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.5) 100%); }}
  </style>
  <div id="root" data-composition-id="{n}" data-width="{W}" data-height="{H}">
    {chr(10).join("    " + l for l in layers).strip()}
    <div id="{n}-vig" class="vig"></div>{extra}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + j for j in js).strip()}
    window.__timelines["{n}"] = tl;
  </script>
</template>
'''


SMALL = {"the", "a", "of", "to", "in", "it", "it's", "is", "and", "you", "by", "as", "so", "but", "its", "that"}
CAPS = [" ".join(w if w.lower().strip(".,") in SMALL else "*" + w for w in t.split()) for _, t in SCENES]
SHOW = {}
SHOW_AT = {}
DARK = set()


def caption_groups():
    out = []
    for i, (sid, text) in enumerate(SCENES):
        ws, wts = CAPS[i].split(), WT[i]
        assert [w.lstrip("*") for w in ws] == text.split(), sid
        k = 0
        while k < len(ws):
            n = 1
            w = ws[k + n - 1]
            t = wts[k] - 0.05
            t = 0 if t < 0.15 else t
            end = wts[k + n] - 0.05 if k + n < len(ws) else B[i + 1] - LOOP
            bare = w.lstrip("*"); show = SHOW_AT.get((i, k), SHOW.get(bare.rstrip(".,:"), bare))
            if show != bare and bare[-1] in ".,:" and show[-1] not in ".,:":
                show += bare[-1]
            g = [ws[k].lstrip("*"), show] if n == 2 else [show]
            out.append((i in DARK, round(t, 2), round(max(end - t, 0.08), 2), g, show if w.startswith("*") else None))
            k += n
    out.append((False, round(B[-1] - LOOP, 2), LOOP, CFG["w0"], CFG["w0"][0]))  # same card as frame 0, so the loop seam matches
    return out


def captions_html():
    cards, js = [], []
    for k, (dark, t, d, g, hot) in enumerate(caption_groups()):
        words = " ".join(f'<span class="{"hot" if w == hot else ""}">{w}</span>' for w in g)
        cards.append(f'    <div id="cap-{k}" class="clip cap{" dark" if dark else ""}" data-start="{fmt(t)}" data-duration="{fmt(d)}" data-track-index="1"><div id="cap-{k}-in" class="cap-in">{words}</div></div>')
        if t > 0.05:
            js.append(f'tl.fromTo("#cap-{k}-in", {{scale:0.7, opacity:0, y:24}}, {{scale:1, opacity:1, y:0, duration:0.14, ease:"back.out(2)"}}, {fmt(t)});')
    return f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .cap {{ position: absolute; left: 50px; right: 50px; top: 1390px; height: 250px; display: flex; align-items: center; justify-content: center; }}
    .cap-in {{ direction: ltr; text-align: center; font-family: "Montserrat"; font-weight: 900; font-size: 78px; line-height: 1.15; color: #fff;
      -webkit-text-stroke: 10px #000; paint-order: stroke fill; text-shadow: 0 6px 24px rgba(0,0,0,.7); }}
    .cap-in .hot {{ color: #ffd60a; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(cards)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + j for j in js).strip()}
    window.__timelines["captions"] = tl;
  </script>
</template>
'''


def sfx_events():
    ev = [("drone", 0.0, 1), ("impact", 0.0, 0.8)]
    for i, (sid, _) in enumerate(SCENES):
        for _, _, a, _ in BOARDS.get(sid, []):
            if i or a: ev.append(("impact", B[i] + tt(i, a), 0.7))
        for j, (_, c) in enumerate(SHOTS[sid][1:]):
            ev.append(("shutter", B[i] + tt(i, c), 0.5))
    return ev


def index_html():
    hosts = []
    for i, (sid, _) in enumerate(SCENES):
        n = sid.lower()
        hosts.append(f'      <div id="{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="{fmt(B[i])}" data-duration="{fmt(B[i + 1] - B[i])}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:1"></div>')
    gk = [{"x": x, "y": y, "duration": 0.08} for x, y in [(-37, 12), (21, -44), (-8, 31), (40, 5), (-25, -19), (13, 40), (-42, -6), (6, -30)]]
    reps = int(TOTAL / 0.64) + 1
    return f'''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; background: #000; }}
      #grain {{ position: absolute; left: -60px; top: -60px; width: 1200px; height: 2040px; z-index: 15; opacity: .08; mix-blend-mode: overlay;
        background: url("assets/grain.png") repeat; pointer-events: none; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{fmt(TOTAL)}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
      <div id="grain" class="clip" data-start="0" data-duration="{fmt(TOTAL)}" data-track-index="6"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{fmt(TOTAL)}" data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:20"></div>
      <audio id="vo" class="clip" src="assets/vo.wav" data-start="{LEAD}" data-duration="{fmt(dur("assets/vo.wav"))}" data-track-index="10" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.to("#grain", {{keyframes: {json.dumps(gk)}, repeat: {reps}, ease: "none"}}, 0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''


os.makedirs("compositions", exist_ok=True)
for f in os.listdir("compositions"):
    os.remove(os.path.join("compositions", f))
for i, (sid, text) in enumerate(SCENES):
    open(f"compositions/{sid.lower()}.html", "w", encoding="utf-8").write(scene_html(i, sid))
open("compositions/captions.html", "w", encoding="utf-8").write(captions_html())
open("index.html", "w", encoding="utf-8").write(index_html())
if __name__ == "__main__":
    print("total", TOTAL, "scenes", [fmt(b) for b in B])
    for s in SHOTS:
        i = int(s[1:]) - 1
        print(s, [(k, fmt(B[i] + (0 if j == 0 else tt(i, c)))) for j, (k, c) in enumerate(SHOTS[s])])
    for c in caption_groups():
        print(c)
