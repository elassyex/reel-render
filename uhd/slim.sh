#!/bin/bash
# slim.sh <id>: yt.mp4 on the draft release -> slim.mp4, same 2160x3840 picture in HEVC at <= 16 Mbps (~60 MB instead of ~190), so little goes over the user's line
set -euo pipefail
id="$1"; [ -f out/yt.mp4 ] || { mkdir -p out; gh release download "uhd-$id" -p yt.mp4 -D out --clobber; }
time ffmpeg -v error -y -i out/yt.mp4 -c:v libx265 -preset medium -crf 18 -x265-params "log-level=error:vbv-maxrate=16000:vbv-bufsize=32000" -tag:v hvc1 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart out/slim.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,bit_rate:format=duration,size -of csv out/slim.mp4
gh release upload "uhd-$id" out/slim.mp4 --clobber
