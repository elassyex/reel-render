"""clips.json + shots.json {name: seconds used} -> assets/clips/<name>.mp4 at 2160x3840, cropped 9:16, graded.
Crop from a real 4K file (crop >= 1200 px high): CAS + Lanczos. Smaller: Real-ESRGAN general-x4v3 (OpenVINO, CPU), blended with plain Lanczos so skin and grass keep some grain.
No face-restore model: it would invent faces."""
import json, os, subprocess, sys, time
C = json.load(open("clips.json")); U = json.load(open("shots.json")); os.makedirs("tmp", exist_ok=True)
MIXAI = .6
# grade: local contrast, slightly deeper blacks / cleaner whites, a touch of vibrance
GRADE = "format=gbrp10le,unsharp=13:13:0.3:3:3:0,curves=all='0/0 0.06/0.048 0.25/0.262 0.5/0.54 0.9/0.93 1/1',vibrance=intensity=0.03"  # 10-bit, so skies and blurred stands do not band
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "11", "-pix_fmt", "yuv420p", "-g", "25", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
_net = None


def upscaler(h, w):
    global _net
    import numpy as np, torch, torch.nn as nn, openvino as ov
    class SRVGG(nn.Module):  # SRVGGNetCompact, 64 feat, 32 conv, prelu, x4 (layout of realesr-general-x4v3)
        def __init__(s):
            super().__init__(); b = [nn.Conv2d(3, 64, 3, 1, 1), nn.PReLU(64)]
            for _ in range(32): b += [nn.Conv2d(64, 64, 3, 1, 1), nn.PReLU(64)]
            s.body = nn.ModuleList(b + [nn.Conv2d(64, 48, 3, 1, 1)]); s.up = nn.PixelShuffle(4)
        def forward(s, x):
            o = x
            for l in s.body: o = l(o)
            return s.up(o) + nn.functional.interpolate(x, scale_factor=4, mode="nearest")
    if _net is None:
        B = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/"
        sd = []
        for f in ("realesr-general-x4v3.pth", "realesr-general-wdn-x4v3.pth"):
            subprocess.run(["curl", "-sSfL", "-o", "tmp/" + f, B + f], check=True); sd.append(torch.load("tmp/" + f, map_location="cpu", weights_only=True)["params"])
        _net = SRVGG().eval(); _net.load_state_dict({k: .5 * sd[0][k] + .5 * sd[1][k] for k in sd[0]})  # denoise strength 0.5
    m = ov.convert_model(_net, example_input=torch.zeros(1, 3, h, w)); m.reshape([1, 3, h, w])
    return ov.Core().compile_model(m, "CPU", {"PERFORMANCE_HINT": "THROUGHPUT"}), ov, np


def run(n, c, d):
    z = c.get("z", 1); ch = int(c["h"] / z) // 2 * 2; cw = int(ch * 9 / 16) // 2 * 2
    x = int(min(max(c.get("cx", .5) * c["w"] - cw / 2, 0), c["w"] - cw)); y = int(min(max(c.get("cy", .5) * c["h"] - ch / 2, 0), c["h"] - ch))
    src, dst = f"assets/clips/{n}.mp4", f"tmp/{n}.mp4"; crop = f"crop={cw}:{ch}:{x}:{y}"; t0 = time.time()
    if c.get("slow"): crop += f",setpts={c['slow']}*PTS,fps={c['fps']}"      # slow > 1: end before a fade in the source
    how = "ai" if ch < 1200 or c.get("src") == "up4k" else "uhd"
    if how == "uhd":
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c.get("in", 0)), "-i", src, "-t", str(d), "-vf", f"{crop},format=yuv444p10le,cas=0.45,scale=2160:3840:flags=lanczos,unsharp=5:5:0.35:3:3:0,{GRADE},format=yuv420p,noise=alls=2:allf=t", "-an", *ENC, dst], check=True)
    else:
        if ch > 1080: ih = c.get("ai_h", 960); iw = ih * 9 // 16 // 4 * 4; pre = f"{crop},scale={iw}:{ih}:flags=area"      # uploader-upscaled 4K: back to its true size first (ai_h: 960, less for very soft files)
        else: pre, iw, ih = crop, cw, ch
        net, ov, np = upscaler(ih, iw)
        if c["fps"] > 30: c = {**c, "fps": c["fps"] / 2}; pre += f",fps={c['fps']}"      # half the frames: slow runners need ~6 s per frame
        rd = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(c.get("in", 0)), "-i", src, "-t", str(d), "-vf", f"{pre},hqdn3d=1:1:3:3", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
        wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{iw*4}x{ih*4}", "-r", str(c["fps"]), "-i", "-", "-vf", f"scale=2160:3840:flags=lanczos:out_color_matrix=bt709,{GRADE},format=yuv420p,noise=alls=4:allf=t", *ENC, dst], stdin=subprocess.PIPE)
        from PIL import Image
        q = ov.AsyncInferQueue(net); done = {}; nxt = [0]
        def cb(req, i):
            ai = np.clip(req.get_output_tensor(0).data[0].transpose(1, 2, 0), 0, 1) * 255; raw = keep.pop(i)
            lz = np.asarray(Image.fromarray(raw).resize((iw * 4, ih * 4), Image.LANCZOS), np.float32)
            done[i] = (MIXAI * ai + (1 - MIXAI) * lz + .5).astype(np.uint8)
        keep = {}; q.set_callback(cb); i = 0
        def flush():
            while nxt[0] in done: wr.stdin.write(done.pop(nxt[0]).tobytes()); nxt[0] += 1
        while True:
            b = rd.stdout.read(iw * ih * 3)
            if len(b) < iw * ih * 3: break
            f = np.frombuffer(b, np.uint8).reshape(ih, iw, 3); keep[i] = f
            q.start_async({0: f.transpose(2, 0, 1)[None].astype(np.float32) / 255}, i); i += 1; flush()
        q.wait_all(); flush(); wr.stdin.close(); assert wr.wait() == 0 and nxt[0] == i > 0, (n, i, nxt)
    os.replace(dst, src); print(f"{n} {c['h']}p{c['fps']:g} crop {cw}x{ch} {how} {time.time()-t0:.0f}s", flush=True)


if any(int(c["h"] / c.get("z", 1)) < 1200 or c.get("src") == "up4k" for c in C.values() if not c.get("like")):
    subprocess.run(f"{sys.executable} -m pip install -q --break-system-packages torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu && {sys.executable} -m pip install -q --break-system-packages openvino==2026.5.1", shell=True, check=True)
like = {k: c["like"] for k, c in C.items() if c.get("like")}
for k, c in C.items():
    if k in like: continue
    run(k, c, max([U[k]] + [U[a] for a, b in like.items() if b == k]) + .15)
for k, b in like.items(): os.path.lexists(f"assets/clips/{k}.mp4") and os.remove(f"assets/clips/{k}.mp4"); os.link(f"assets/clips/{b}.mp4", f"assets/clips/{k}.mp4")
