#!/bin/bash
# draft release uhd-<id>/src.tar -> yt.mp4 (2160x3840 master) + small.mp4 (1080x1920 HEVC < 10 MB for TikTok/Facebook) [+ old.mp4 = the former recipe, if src has old/]
set -euo pipefail
id="$1"; here="$(cd "$(dirname "$0")" && pwd)"; mkdir -p work; cd work
gh release download "uhd-$id" -p src.tar --clobber; tar xf src.tar; cd "$id"; mkdir -p out
gh release download "uhd-$id" -p clips.json -O clips.json --clobber 2>/dev/null || true   # uhd.sh patch: new crops or cut points without sending the clips again
[ -s clips.json ] || tar xf ../src.tar -C .. "$id/clips.json"
HF="npx --yes hyperframes@0.9.86 render"
if [ -d old ]; then
  (cd old && $HF -o ../out/r0.mp4 --quiet && ffmpeg -v error -y -i ../out/r0.mp4 -i ../out/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v "$(cat bitrate)" -maxrate 4200k -bufsize 4200k -c:a aac -shortest ../out/old.mp4)
  gh release upload "uhd-$id" out/old.mp4 --clobber
fi
if [ -s frames-only ]; then  # quick layout look: plain crops, stills at the seconds listed in frames-only, no upscale, no render
  python3 - <<'PY'
import json, subprocess, os
for k, c in json.load(open("clips.json")).items():
    z = c.get("z", 1); ch = int(c["h"] / z) // 2 * 2; cw = int(ch * 9 / 16) // 2 * 2
    x = int(min(max(c.get("cx", .5) * c["w"] - cw / 2, 0), c["w"] - cw)); y = int(min(max(c.get("cy", .5) * c["h"] - ch / 2, 0), c["h"] - ch)); f = f"assets/clips/{k}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c.get("in", 0)), "-i", f, "-vf", f"crop={cw}:{ch}:{x}:{y},scale=1080:1920", "-an", "-preset", "veryfast", "-g", "12", "t.mp4"], check=True); os.replace("t.mp4", f)
PY
  npx --yes hyperframes@0.9.86 snapshot --no-end -o snapshots --at "$(cat frames-only)"
  ffmpeg -v error -y -pattern_type glob -i "snapshots/*.png" -vf "scale=360:-2,tile=7x4" -frames:v 1 -q:v 3 out/look.jpg; ls snapshots; gh release upload "uhd-$id" out/look.jpg --clobber; echo "OK $id"; exit 0
fi
python3 -m pip install -q --break-system-packages numpy pillow 2>/dev/null || python3 -m pip install -q numpy pillow
time python3 "$here/prep.py"
df -h . | tail -1
if [ -f frames-only ]; then  # look test: one png per shot, no render
  for f in assets/clips/*.mp4; do ffmpeg -v error -y -i "$f" -frames:v 1 "out/$(basename "$f" .mp4).png"; done
  tar cf out/frames.tar -C out $(cd out && ls *.png); gh release upload "uhd-$id" out/frames.tar --clobber; echo "OK $id"; exit 0
fi
FPS=$(cat fps)
R="$HF --quiet --resolution portrait-4k --fps $FPS --crf 12 --workers 3 --protocol-timeout 900000 --browser-timeout 300"
if [ -s fix ]; then  # repair: "first_frame end_frame" per line, in order; only those frames are rendered (clips.json lists only their clips) and spliced into the finished yt.mp4
  gh release download "uhd-$id" -p yt.mp4 -O out/old.mp4 --clobber
  python3 - "$R" "$FPS" <<'PY'
import subprocess, sys
R, fps = sys.argv[1].split(), int(sys.argv[2]); inp = ["-i", "out/old.mp4"]; f = []; p = 0; n = 0
frames = lambda v: int(subprocess.check_output(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", v]).decode().strip().strip(","))
rows = [tuple(map(int, l.split())) for l in open("fix") if l.strip()]
for i, (a, b) in enumerate(rows, 1):
    assert p <= a < b, rows
    subprocess.run([*R, "-o", f"out/fix{i}.mp4", "--start", f"{a / fps:g}", "--end", f"{b / fps:g}"], check=True)
    assert frames(f"out/fix{i}.mp4") == b - a, (i, frames(f"out/fix{i}.mp4"), b - a)
    inp += ["-i", f"out/fix{i}.mp4"]
    if a > p: f.append(f"[0:v]trim=start_frame={p}:end_frame={a},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v{n}]"); n += 1
    f.append(f"[{i}:v]setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v{n}]"); n += 1; p = b
f.append(f"[0:v]trim=start_frame={p},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v{n}]"); n += 1
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(f) + ";" + "".join(f"[v{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0,fps={fps}[v]", "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "out/r.mp4"], check=True)
assert frames("out/r.mp4") == frames("out/old.mp4"), (frames("out/r.mp4"), frames("out/old.mp4"))
PY
else time $R -o out/r.mp4; fi
rm -rf assets/clips
ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames,color_space -of csv out/r.mp4
TAGS="-color_primaries bt709 -color_trc bt709 -colorspace bt709"
time ffmpeg -v error -y -i out/r.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -profile:v high -pix_fmt yuv420p -crf 17 -maxrate 60M -bufsize 120M $TAGS -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart out/yt.mp4
gh release upload "uhd-$id" out/yt.mp4 --clobber
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/yt.mp4)
BR=$(python3 -c "print(int(9.4e6*8/$D/1000-128))")
SF=$FPS; [ "$FPS" -gt 30 ] && SF="$FPS/2"
VF="scale=1080:1920:flags=lanczos,fps=$SF"
ffmpeg -v error -y -i out/r.mp4 -vf "$VF" -c:v libx265 -preset slow -b:v ${BR}k -x265-params "pass=1:log-level=error:stats=out/p" -an -f null /dev/null
ffmpeg -v error -y -i out/r.mp4 -i out/mix.wav -map 0:v -map 1:a -vf "$VF" -c:v libx265 -preset slow -b:v ${BR}k -x265-params "pass=2:log-level=error:stats=out/p:vbv-maxrate=$((BR*3)):vbv-bufsize=$((BR*4))" -tag:v hvc1 -pix_fmt yuv420p $TAGS -c:a aac -b:a 128k -ar 48000 -shortest -movflags +faststart out/small.mp4
[ "$(stat -c %s out/small.mp4)" -lt 10200000 ] || { echo "FAIL small too big"; exit 1; }
for f in yt small; do ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,bit_rate:format=duration,size -of csv out/$f.mp4; done
gh release upload "uhd-$id" out/small.mp4 --clobber
bash "$here/slim.sh" "$id"
echo "OK $id"
