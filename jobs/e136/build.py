"""Bulk (e49-e58, from e48): cfg.json-driven. Writes the HyperFrames project for the Tevez scar reel (e48; was e47 Gedo; was e46 Sabah; was e45 Pyramids; template e44, Elassy «قصص كورة»): real Commons photos, ECG cuts, file cards, honesty tags, loop to frame 0."""
import json, re, os, math, subprocess

W, H = 1080, 1920
LEAD = 0.034  # VO starts on frame 1, so frame 0 is a full hook frame
CFG = json.load(open("cfg.json", encoding="utf-8"))
HOOK = CFG["hook"]
SERIES = "قصص كورة"
G, INK = "#2BFF88", "#0A0F0C"
ECG = "M0 100 L330 100 L362 90 L392 100 L438 100 L462 18 L492 186 L518 100 L560 100 L598 84 L646 100 L1080 100"
CARD = {CFG["card"]["scene"]: (CFG["card"]["title"], [tuple(r) for r in CFG["card"]["rows"]])}
SCENES = [l.split(" | ", 1) for l in open("script.txt", encoding="utf-8").read().strip().splitlines()]
B = [b + LEAD for b in json.load(open("bounds.json"))]
B[0] = 0.0
TOTAL = round(B[-1] + 0.35, 2)
B[-1] = TOTAL
WT = [[t + LEAD for t in l] for l in json.load(open("words.json"))]
c = lambda i, w: round(WT[i][w] - 0.05 - B[i], 2)  # scene-relative cut time of word w


def auto_plan():
    """Cuts split each line evenly by words; tag k sits on shot k; S1 holds the hook, the last scene brings it back on its last shot (loop)."""
    plan = {}
    for i, (sid, text) in enumerate(SCENES):
        sc = CFG["scenes"][sid]; nw = len(text.split()); ns = len(sc["shots"])
        cuts = tuple(round(k * nw / ns) for k in range(ns))
        p = dict(tr="none" if i == 0 else ("whip", "zoom")[i % 2], cuts=cuts,
                 moves=tuple(("push", "slow", "push", "pull")[(k + i) % 4] for k in range(ns)))
        tags = []
        for k, tg in enumerate(sc.get("tags", [])):
            if tg:
                t0 = 0 if (k == 0 and i == 0) else (0.3 if k == 0 else c(i, cuts[k]) + 0.15)
                t1 = c(i, cuts[k + 1]) if k + 1 < ns else None
                tags.append((tg, t0, t1))
        p["tags"] = tags
        if sc.get("stamp"):
            txt, w = sc["stamp"]; p.update(stamp=txt, stamp_t=WT[i][min(w, nw - 1)] - 0.05, stamp_top=1250 if i == 0 else 1450)
        if i == 3:  # Dec 8 curiosity ladder: re-hook line «والأغرب بقى…» gets a punch-in (mix.py hits at B[3])
            p["pop_at"] = 0.06
        if i == 0:
            p["hook"] = True
        if i == len(SCENES) - 1:
            p["hook"] = c(i, cuts[-1]) if ns > 1 else 0.3
        if sid == CFG["card"]["scene"]:
            p["card_at"] = min(1, ns - 1)
            p.pop("stamp", None)
        plan[sid] = p
    return plan


PLAN = auto_plan()
HOT = set(CFG.get("hot", []))


def dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


def fmt(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


MOVES = {
    "push": ("scale:1.04", "scale:1.12"),
    "pull": ("scale:1.14", "scale:1.04"),
    "slow": ("scale:1.0", "scale:1.22"),
    "panL": ("scale:1.14,xPercent:2", "scale:1.14,xPercent:-2"),
}


def move_js(sel, a, b, d, t):
    return f'tl.fromTo("{sel}", {{{a}}}, {{{b}, duration: {fmt(d)}, ease: "none"}}, {fmt(t)});'


def scene_html(i, sid, text):
    p = PLAN[sid]
    n = sid.lower()
    d = B[i + 1] - B[i]
    T = [0.0] + [round(WT[i][w] - 0.05 - B[i], 2) for w in p["cuts"][1:]] + [round(d, 2)]
    half = T[1]
    js = []
    shots_html = []
    for k in range(len(T) - 1):
        L = "abcde"[k]
        js.append(move_js(f"#{n}-{L}-img", *MOVES[p["moves"][k]], T[k + 1] - T[k] + (.05 if k < len(T) - 2 else 0), T[k]))
        if os.path.exists(f"assets/clips/{n}{L}.mp4"):  # Dec 12: real footage shot (clips.py): muted video, framed by cfg cx/cy/z; the wrapper is untimed, the <video> carries the timing
            _, cx, cy, z, *rate = CFG["scenes"][sid]["shots"][k]  # optional 5th value: playback rate (0.75 = slow-mo when the moment is shorter than the shot)
            op = f"{cx * 100:.0f}% {cy * 100:.0f}%"
            pr = f' data-playback-rate="{rate[0]}"' if rate else ""
            shots_html.append(f'      <div class="layer" style="transform:scale({z});transform-origin:{op}"><video id="{n}-{L}-img" class="clip shot-v" src="assets/clips/{n}{L}.mp4" muted playsinline{pr} data-start="{fmt(T[k])}" data-duration="{fmt(T[k + 1] - T[k])}" data-track-index="{k + 1}" style="object-position:{op}"></video></div>')
        else:
            shots_html.append(f'      <div id="{n}-{L}" class="clip layer shot" data-start="{fmt(T[k])}" data-duration="{fmt(T[k + 1] - T[k])}" data-track-index="{k + 1}"><img id="{n}-{L}-img" src="assets/img/{n}{L}.jpg" alt="" /></div>')
        if k:
            js.append(f'tl.fromTo("#{n}-punch", {{scale:1.08}}, {{scale:1, duration:0.3, ease:"power3.out", immediateRender:false}}, {fmt(T[k])});')
    tr = p["tr"]
    if tr == "whip":
        js.append(f'tl.fromTo("#{n}-cam", {{xPercent:28, filter:"blur(18px)"}}, {{xPercent:0, filter:"blur(0px)", duration:0.28, ease:"power3.out"}}, 0);')
    elif tr == "zoom":
        js.append(f'tl.fromTo("#{n}-cam", {{scale:1.35, filter:"blur(10px)"}}, {{scale:1, filter:"blur(0px)", duration:0.35, ease:"power3.out"}}, 0);')
    if p.get("pop_at"):
        js.append(f'tl.fromTo("#{n}-punch", {{scale:1.16}}, {{scale:1, duration:0.32, ease:"power3.out", immediateRender:false}}, {fmt(p["pop_at"])});')
    if p.get("shake"):
        s = p["shake"]
        offs = [(14, -9), (-12, 11), (10, 7), (-8, -10), (6, 6), (-4, -3), (2, 2), (0, 0)]
        js.append(f'tl.to("#{n}-shake", {{keyframes: {json.dumps([{"x": round(x*s), "y": round(y*s), "duration": 0.06} for x, y in offs])}}}, {fmt(p["shake_at"] - B[i])});')
    stamp = ""
    if p.get("stamp"):
        t0 = p["stamp_t"] - B[i] if "stamp_t" in p else (half + .25 if p.get("stamp_at") == "b" else .25)
        sd = min(d - t0 - .1, 2.6)
        nxt = [t for t in T[1:-1] if t > t0 + 0.05]
        if nxt: sd = min(sd, nxt[0] - t0 - 0.05)  # a stamp never spills onto the next image
        ltr = ' style="direction:ltr"' if not re.search("[ء-ي]", p["stamp"]) else ""
        stamp = f'''
    <div id="{n}-stamp" class="clip stamp" style="top:{p.get("stamp_top", 470)}px" data-start="{fmt(t0)}" data-duration="{fmt(sd)}" data-track-index="3">
      <span id="{n}-stamp-txt"{ltr}><i class="dot"></i>{p["stamp"]}</span>
    </div>'''
        if t0 > 0: js.append(f'tl.fromTo("#{n}-stamp-txt", {{x:70, opacity:0}}, {{x:0, opacity:1, duration:0.24, ease:"power3.out"}}, {fmt(t0)});')
        js.append(f'tl.to("#{n}-stamp-txt", {{opacity:0, duration:0.2}}, {fmt(t0 + sd - .22)});')
    hook = ""
    if p.get("hook") is not None:
        h0 = 0 if p["hook"] is True else p["hook"]  # a number: the badge comes back at that time, so the last frame matches frame 0
        hook = f'''
    <div id="{n}-hook" class="clip hook" data-start="{fmt(h0)}" data-duration="{fmt(d - h0)}" data-track-index="4">
      <span id="{n}-hook-badge" class="hook-badge">{HOOK}</span>
    </div>'''
        js.append(f'tl.fromTo("#{n}-hook-badge", {{scale:1.04, rotation:3}}, {{scale:1, rotation:3, duration:0.4, ease:"power2.out"}}, {fmt(h0)});')
        if h0 == 0:
            js.append(f'tl.to("#{n}-hook-badge", {{opacity:0, duration:0.25}}, {fmt(p.get("hook_end", d - 0.3))});')
    for k, (txt, t0, t1) in enumerate(p.get("tags", [])):  # honesty / place tags, each on its own shot
        t1 = d if t1 is None else t1
        stamp += f'''
    <div id="{n}-tag{k}" class="clip tag" data-start="{fmt(t0)}" data-duration="{fmt(t1 - t0)}" data-track-index="{9 + 7 * k}"><span id="{n}-tag{k}-t"><i class="dot"></i>{txt}</span></div>'''
        if t0 > 0: js.append(f'tl.fromTo("#{n}-tag{k}-t", {{opacity:0, y:-16}}, {{opacity:1, y:0, duration:0.3}}, {fmt(t0)});')
    ecg = ""
    if i > 0 and tr != "none":
        ecg = f'''
    <div id="{n}-ecg" class="clip" data-start="0" data-duration="0.62" data-track-index="6"><svg class="ecg" viewBox="0 0 1080 200"><path id="{n}-ecg-p" d="{ECG}" pathLength="1000" stroke-dasharray="1000" stroke-dashoffset="1000" /></svg></div>'''
        js.append(f'tl.to("#{n}-ecg-p", {{strokeDashoffset:0, duration:0.34, ease:"power1.in"}}, 0);')
        js.append(f'tl.to("#{n}-ecg-p", {{opacity:0, duration:0.22}}, 0.38);')
    count = ""
    if p.get("score"):  # HTML scoreboard (Arabic digits): City on the right, each state pops in on its word, holds to the scene end
        sts = p["score"]
        t0 = sts[0][0]
        st_html = "".join(f'<div id="{n}-st{k}" class="sb-st" style="opacity:{1 if k == 0 and t0 == 0 else 0}"><div class="sb-score"><span>{a_}</span><span class="sb-dash">-</span><span>{b_}</span></div><div class="sb-min"><i class="dot"></i>{m}</div></div>'
                          for k, (_, a_, b_, m) in enumerate(sts))
        count += f'''
    <div id="{n}-sb" class="clip sb" data-start="{fmt(t0)}" data-duration="{fmt(p.get("score_end", d) - t0)}" data-track-index="17"><div class="sb-teams"><span>{p.get("teams", ("", ""))[0]}</span><span>{p.get("teams", ("", ""))[1]}</span></div><div class="sb-stage">{st_html}</div></div>'''
        for k, (t, *_r) in enumerate(sts):
            if k or t0 > 0:
                js.append(f'tl.fromTo("#{n}-st{k}", {{opacity:0, scale:1.35}}, {{opacity:1, scale:1, duration:0.22, ease:"back.out(2)"}}, {fmt(t)});')
            if k:
                js.append(f'tl.to("#{n}-st{k - 1}", {{opacity:0, duration:0.08}}, {fmt(t)});')
        js.append(f'tl.fromTo("#{n}-sb .sb-min .dot", {{opacity:1}}, {{opacity:.25, duration:0.3, yoyo:true, repeat:{int((d - t0) / .3)}, ease:"sine.inOut"}}, {fmt(t0)});')
    if p.get("flash_at"):
        t0 = T[p["cuts"].index(p["flash_at"])]
        count += f'''
    <div id="{n}-flash" class="clip flash" data-start="{fmt(t0)}" data-duration="0.4" data-track-index="11"></div>'''
        js.append(f'tl.fromTo("#{n}-flash", {{opacity:.85}}, {{opacity:0, duration:0.35, ease:"power2.out"}}, {fmt(t0)});')
    if p.get("flash"):
        count += f'''
    <div id="{n}-flash" class="clip flash" data-start="0" data-duration="0.5" data-track-index="11"></div>'''
        js.append(f'tl.fromTo("#{n}-flash", {{opacity:1}}, {{opacity:0, duration:0.45, ease:"power2.out"}}, 0);')
    card = ""
    if sid in CARD:
        title, rows = CARD[sid]
        rws = "".join(f'<div id="{n}-row{k}" class="row"><b>{a_}</b><span>{v}</span></div>' for k, (a_, v) in enumerate(rows))
        c0 = T[p["card_at"]] + 0.3 if isinstance(p.get("card_at"), int) else 0.3
        card = f'''
    <div id="{n}-card" class="clip card" data-start="{fmt(c0)}" data-duration="{fmt(p.get("card_end", d - 0.2) - c0)}" data-track-index="7"><div id="{n}-card-h" class="card-h"><i class="dot"></i>{title}</div>{rws}</div>'''
        js.append(f'tl.fromTo("#{n}-card-h", {{opacity:0, y:-20}}, {{opacity:1, y:0, duration:0.25}}, {fmt(c0)});')
        for k in range(len(rows)):
            rt = max(c0 + 0.2, p["row_t"][k] - 0.05 - B[i]) if p.get("row_t") else c0 + 0.2 + k * .2  # each row on its spoken word (11-2 was already on the board shot)
            js.append(f'tl.fromTo("#{n}-row{k}", {{opacity:0, x:60}}, {{opacity:1, x:0, duration:0.22, ease:"power3.out"}}, {fmt(rt)});')
    return f'''<template>
  <style>
    @font-face {{ font-family: "SF Arabic"; src: url("assets/fonts/SFArabic.ttf"); font-weight: 100 1000; }}
    #root {{ position: absolute; inset: 0; overflow: hidden; background: {INK}; }}
    .layer {{ position: absolute; inset: 0; }}
    .shot-v {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
    .shot img {{ position: absolute; left: 0; top: -7px; width: 1080px; height: 1935px; object-fit: cover; }}
    .stamp {{ position: absolute; left: 0; right: 0; top: 470px; display: flex; justify-content: center; }}
    .stamp span {{ display: inline-flex; align-items: center; gap: 22px; font-family: "SF Arabic"; font-weight: 900; font-size: 70px; color: #fff; white-space: nowrap;
      background: rgba(10,15,12,.9); padding: 6px 36px 16px; border-radius: 8px; border-right: 12px solid {G}; box-shadow: 0 10px 40px rgba(0,0,0,.6), 0 0 34px rgba(43,255,136,.25); direction: rtl; }}
    .dot {{ width: 22px; height: 22px; border-radius: 50%; background: {G}; box-shadow: 0 0 16px {G}; margin-top: 10px; flex: none; }}
    .ecg {{ position: absolute; left: 0; top: 860px; width: 1080px; height: 200px; }}
    .ecg path {{ fill: none; stroke: {G}; stroke-width: 7; stroke-linejoin: round; stroke-linecap: round; filter: drop-shadow(0 0 10px {G}) drop-shadow(0 0 24px rgba(43,255,136,.6)); }}
    .card {{ position: absolute; left: 70px; right: 70px; top: 470px; direction: rtl; font-family: "SF Arabic"; background: rgba(10,15,12,.92);
      border: 2px solid rgba(43,255,136,.55); border-radius: 18px; padding: 34px 44px 30px; box-shadow: 0 20px 60px rgba(0,0,0,.7), 0 0 40px rgba(43,255,136,.18); }}
    .card-h {{ font-weight: 900; font-size: 58px; color: {G}; margin-bottom: 18px; display: flex; align-items: center; gap: 18px; }}
    .row {{ display: flex; justify-content: space-between; font-size: 46px; padding: 12px 0; border-top: 1px solid rgba(255,255,255,.12); }}
    .row b {{ color: rgba(255,255,255,.6); font-weight: 700; }} .row span {{ color: #fff; font-weight: 900; }}
    .circ {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
    .btl {{ position: absolute; width: 520px; height: 300px; filter: drop-shadow(0 18px 22px rgba(0,0,0,.65)); }}
    .tag {{ position: absolute; left: 0; right: 0; top: 330px; display: flex; justify-content: center; }}
    .tag span {{ display: inline-flex; align-items: center; gap: 16px; font-family: "SF Arabic"; font-weight: 800; font-size: 46px; color: #fff; white-space: nowrap; direction: rtl;
      background: rgba(10,15,12,.86); padding: 4px 28px 12px; border-radius: 8px; border: 2px dashed rgba(255,255,255,.55); }}
    .circ path {{ fill: none; stroke: #FF2D2D; stroke-width: 11; stroke-linecap: round; filter: drop-shadow(0 3px 6px rgba(0,0,0,.6)); }}
    .hook {{ position: absolute; right: 120px; top: 1480px; direction: rtl; }}
    .hook-badge {{ display: inline-block; font-family: "SF Arabic"; font-weight: 900; font-size: 58px; line-height: 1.15; color: #111;
      background: #FFD400; padding: 6px 30px 18px; border-radius: 12px 6px 14px 8px; transform: rotate(3deg); box-shadow: 6px 10px 0 rgba(0,0,0,.55); white-space: nowrap; direction: rtl; }}
    .count {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; }}
    .count span {{ font-family: "SF Arabic"; font-weight: 900; font-size: 520px; color: #fff; -webkit-text-stroke: 14px {INK}; paint-order: stroke fill;
      text-shadow: 0 0 60px {G}, 0 0 120px rgba(43,255,136,.6); margin-top: -120px; }}
    .flash {{ position: absolute; inset: 0; background: #fff; }}
    .race {{ position: absolute; left: 0; top: 1560px; width: 1080px; height: 260px; overflow: visible; }}
    .race path {{ fill: none; stroke: #FF3B3B; stroke-width: 8; stroke-linejoin: round; stroke-linecap: round; filter: drop-shadow(0 0 10px #FF3B3B) drop-shadow(0 0 22px rgba(255,59,59,.55)); }}
    .ecg path.flatp {{ stroke: #FF2D2D; filter: drop-shadow(0 0 10px #FF2D2D) drop-shadow(0 0 24px rgba(255,45,45,.6)); }}
    .sb {{ position: absolute; left: 90px; right: 90px; top: 500px; direction: rtl; font-family: "SF Arabic"; background: rgba(10,15,12,.9);
      border: 2px solid rgba(43,255,136,.55); border-radius: 22px; padding: 26px 44px 34px; box-shadow: 0 20px 60px rgba(0,0,0,.7), 0 0 40px rgba(43,255,136,.2); }}
    .sb-teams {{ display: flex; justify-content: space-between; font-size: 50px; font-weight: 800; color: rgba(255,255,255,.78); }}
    .sb-stage {{ position: relative; height: 400px; }}
    .sb-st {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; }}
    .sb-score {{ display: flex; align-items: center; gap: 70px; font-size: 270px; font-weight: 900; line-height: 1.05; color: #fff; text-shadow: 0 0 40px {G}, 0 0 90px rgba(43,255,136,.45); }}
    .sb-dash {{ color: {G}; font-size: 160px; }}
    .sb-min {{ display: inline-flex; align-items: center; gap: 16px; font-size: 54px; font-weight: 900; color: #111; background: #FFD400; padding: 2px 30px 12px; border-radius: 10px; }}
    .sb-min .dot {{ background: #E0201B; box-shadow: 0 0 12px #E0201B; }}
    .vig {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.55) 100%); }}
  </style>
  <div id="root" data-composition-id="{n}" data-width="{W}" data-height="{H}">
    <div id="{n}-shake" class="layer"><div id="{n}-cam" class="layer"><div id="{n}-punch" class="layer">
{chr(10).join(shots_html)}
    </div></div></div>
    <div id="{n}-vig" class="vig"></div>{ecg}{stamp}{hook}{card}{count}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + j for j in js).strip()}
    window.__timelines["{n}"] = tl;
  </script>
</template>
'''


def caption_groups():
    """Script words timed from the aligned transcript (words.json), 2 words per card. The hook line stays clean."""
    out = []
    for i, (sid, text) in enumerate(SCENES):
        words, wt = text.split(), WT[i]
        clauses, cur = [], []  # clauses at punctuation, then 2-3 word cards; a 1-word clause joins its neighbour
        for j, w in enumerate(words):
            cur.append(j)
            if re.search(r"[…!؟.،:]$", w):
                clauses.append(cur); cur = []
        if cur:
            clauses.append(cur)
        groups = []
        for c in clauses:
            if len(c) == 1 and groups and len(groups[-1]) < 4:
                groups[-1] += c; continue
            while len(c) > 4:
                k = 2 if len(c) == 5 else 3
                groups.append(c[:k]); c = c[k:]
            groups.append(c)
        if len(groups) > 1 and len(groups[0]) == 1:
            groups[1] = groups[0] + groups[1]; groups.pop(0)
        for gi, g in enumerate(groups):
            t = 0.0 if (i, gi) == (0, 0) else wt[g[0]] - 0.05  # the first card is on screen from frame 0
            end = wt[groups[gi + 1][0]] - 0.05 if gi + 1 < len(groups) else B[i + 1]  # the last card holds to the scene end (the voice runs past last word +0.35)
            out.append((round(t, 2), round(end - t, 2), [words[j] for j in g]))
    return out


def captions_html():
    cards, js = [], []
    for k, (t, d, g) in enumerate(caption_groups()):
        top = ""
        hot = next((w for w in g if w in HOT), None) or max(g, key=len)  # exactly one yellow word per card
        words = " ".join(f'<span class="{"hot" if w == hot else ""}">{w}</span>' for w in g)
        cards.append(f'    <div id="cap-{k}" class="clip cap"{top} data-start="{fmt(t)}" data-duration="{fmt(d)}" data-track-index="1"><div id="cap-{k}-in" class="cap-in">{words}</div></div>')
        if t > 0:  # no pop-in on the frame-0 card
            js.append(f'tl.fromTo("#cap-{k}-in", {{scale:0.6, opacity:0, y:30}}, {{scale:1, opacity:1, y:0, duration:0.16, ease:"back.out(2.4)"}}, {fmt(t)});')
    return f'''<template>
  <style>
    @font-face {{ font-family: "SF Arabic"; src: url("assets/fonts/SFArabic.ttf"); font-weight: 100 1000; }}
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .cap {{ position: absolute; left: 70px; right: 150px; top: 1060px; height: 260px; display: flex; align-items: center; justify-content: center; }}
    .cap-in {{ direction: rtl; text-align: center; font-family: "SF Arabic"; font-weight: 900; font-size: 78px; line-height: 1.2; color: #fff;
      -webkit-text-stroke: 11px #000; paint-order: stroke fill; text-shadow: 0 6px 24px rgba(0,0,0,.7); }}
    .cap-in .hot {{ color: #FFD400; }}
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
    """One synthesised SFX stem (room tone, ECG beeps on cuts, cell-door clank, 2 soft board hits), written by mix.py. No crowd."""
    return [("sfx", 0.0, 1.0, None)] if os.path.exists("assets/sfx/sfx.wav") else []


def index_html():
    hosts = []
    for i, (sid, _) in enumerate(SCENES):
        n = sid.lower()
        hosts.append(f'      <div id="{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="{fmt(B[i])}" data-duration="{fmt(B[i + 1] - B[i])}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:1"></div>')
    audio = [f'      <audio id="vo" class="clip" src="assets/vo.wav" data-start="{LEAD}" data-duration="{fmt(dur("assets/vo.wav"))}" data-track-index="10" data-volume="1"></audio>']
    for k, (name, t, vol, cut) in enumerate(sfx_events()):
        ext = "mp3" if os.path.exists(f"assets/sfx/{name}.mp3") else "wav"
        dd = min(dur(f"assets/sfx/{name}.{ext}"), TOTAL - max(t, 0), cut or 1e9)
        audio.append(f'      <audio id="sfx-{k}-{name}" class="clip" src="assets/sfx/{name}.{ext}" data-start="{fmt(max(t, 0))}" data-duration="{fmt(dd)}" data-track-index="{11 + k}" data-volume="{vol}"></audio>')
    return f'''<!doctype html>
<html lang="ar">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "SF Arabic"; src: url("assets/fonts/SFArabic.ttf"); font-weight: 100 1000; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; background: #000; }}
      #series {{ position: absolute; right: 44px; top: 176px; z-index: 30; font-family: "SF Arabic"; font-weight: 800; font-size: 34px; color: #fff;
        background: rgba(10,15,12,.78); border: 2px solid rgba(43,255,136,.6); padding: 4px 20px 10px; border-radius: 40px; direction: rtl; display: flex; align-items: center; gap: 12px; }}
      #series i {{ width: 14px; height: 14px; border-radius: 50%; background: {G}; box-shadow: 0 0 12px {G}; margin-top: 6px; }}
      #mark svg {{ width: 64px; height: 26px; margin-left: 10px; }} #mark path {{ fill: none; stroke: {G}; stroke-width: 9; stroke-linejoin: round; filter: drop-shadow(0 0 6px {G}); }}
      #mark {{ position: absolute; left: 44px; top: 178px; z-index: 30; font-family: "Montserrat"; font-weight: 800; font-size: 38px; letter-spacing: 1px;
        color: #fff; background: rgba(10,15,12,.78); padding: 2px 16px 4px; border-radius: 40px; display: flex; align-items: center; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-fps="60" data-start="0" data-duration="{fmt(TOTAL)}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{fmt(TOTAL)}" data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:20"></div>
      <div id="series" class="clip" data-start="0" data-duration="{fmt(TOTAL)}" data-track-index="4"><i></i>{SERIES}</div>
      <div id="mark" class="clip" data-start="0" data-duration="{fmt(TOTAL)}" data-track-index="3">ELASSY<svg viewBox="0 0 1080 200"><path d="{ECG}" /></svg></div>
{chr(10).join(audio)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''


if __name__ == "__main__":
    os.makedirs("compositions", exist_ok=True)
    for i, (sid, text) in enumerate(SCENES):
        open(f"compositions/{sid.lower()}.html", "w", encoding="utf-8").write(scene_html(i, sid, text))
    open("compositions/captions.html", "w", encoding="utf-8").write(captions_html())
    open("index.html", "w", encoding="utf-8").write(index_html())
    print("total", TOTAL, "scenes", [fmt(b) for b in B])
