#!/bin/sh
# render.mp4 (video) + out/mix.wav -> out/final.mp4 (master) and out/final-up.mp4 (two-pass ~1.8 Mbps total, < 9.5 MB), then qa_me.jpg
set -e
cd "$(dirname "$0")"
ffmpeg -v error -threads 4 -y -i out/render.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out/final.mp4
PL=out/pass-$(date +%s)
ffmpeg -v error -threads 4 -y -i out/final.mp4 -c:v libx264 -preset slow -b:v 1250k -pass 1 -passlogfile "$PL" -an -f mp4 /dev/null
ffmpeg -v error -threads 4 -y -i out/final.mp4 -c:v libx264 -preset slow -b:v 1250k -maxrate 2400k -bufsize 3000k -pass 2 -passlogfile "$PL" -c:a aac -b:a 128k -movflags +faststart out/final-up.mp4
rm -f "$PL"*
/opt/homebrew/bin/python3.11 - <<'PY'
import json, subprocess
from PIL import Image, ImageDraw
B = [b + 0.05 for b in json.load(open("bounds.json"))]; B[0] = 0
end = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "out/final.mp4"]))
ts = [0] + [(a + b) / 2 for a, b in zip(B[:-1], B[1:-1] + [end])] + [end - 0.12]
sh = Image.new("RGB", (len(ts) * 270, 480 + 30))
for k, t in enumerate(ts):
    __import__("os").path.exists("out/qa.png") and __import__("os").remove("out/qa.png"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", "out/final.mp4", "-frames:v", "1", "out/qa.png"], check=True)
    sh.paste(Image.open("out/qa.png").resize((270, 480)), (k * 270, 30)); ImageDraw.Draw(sh).text((k * 270 + 6, 8), f"{t:.2f}s", fill=(255, 255, 0))
sh.save("qa_me.jpg", quality=88)
PY
rm -f out/qa.png
