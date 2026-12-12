#!/bin/sh
# Render one job: jobs/<id> (a hyperframes project + out/mix.wav) -> done/<id>-up.mp4 (< 10 MB upload file)
# usage: sh render.sh <id>
set -e
id="$1"; root="$(cd "$(dirname "$0")" && pwd)"; cd "$root/jobs/$id"
mkdir -p out "$root/done"
if [ -f render.py ]; then   # History: python/cv2 render over clips (keyframe clips rebuilt here if a script exists)
  python3 -m pip install -q opencv-python-headless numpy 2>/dev/null || python3 -m pip install -q --break-system-packages opencv-python-headless numpy
  for g in kfanim.py mk_clips.py; do if [ -f "$g" ]; then python3 "$g"; fi; done
  python3 render.py out/final.mp4
else
npx --yes hyperframes@0.9.86 render -o out/render.mp4 --quiet
fi
if [ -f render.py ]; then :
elif [ -f out/mix.wav ]; then
  ffmpeg -v error -y -i out/render.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest out/final.mp4
else
  cp out/render.mp4 out/final.mp4   # audio already in the render
fi
PL=out/pass; BR=$(cat bitrate 2>/dev/null || echo 1250k)   # a job may ask for more (real-footage reels: 4000k)
ffmpeg -v error -y -i out/final.mp4 -c:v libx264 -preset slow -b:v $BR -pass 1 -passlogfile "$PL" -an -f mp4 /dev/null
ffmpeg -v error -y -i out/final.mp4 -c:v libx264 -preset slow -b:v $BR -maxrate $(( ${BR%k} * 2 ))k -bufsize $(( ${BR%k} * 2 ))k -pass 2 -passlogfile "$PL" -c:a aac -b:a 128k -movflags +faststart "$root/done/$id-up.mp4"
rm -f "$PL"* out/render.mp4 out/final.mp4
# the one check: output exists, has video+audio, and is under GitHub's and the upload size limits
n=$(ffprobe -v error -show_entries stream=codec_type -of csv=p=0 "$root/done/$id-up.mp4" | sort -u | wc -l)
[ "$n" -eq 2 ] || { echo "FAIL $id: expected video+audio streams"; exit 1; }
[ "$(wc -c < "$root/done/$id-up.mp4")" -lt 50000000 ] || { echo "FAIL $id: file too big"; exit 1; }
echo "OK $id"
