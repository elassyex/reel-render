# reel-render

Cloud render queue for short videos. Private.

- `jobs/<id>/` : a HyperFrames project (index.html, compositions/, assets/, photos/, …) plus `out/mix.wav` (final audio).
- `sh render.sh <id>` : renders it and writes `done/<id>-up.mp4` (1080x1920, under 10 MB).
- A job is pending when `jobs/<id>/` exists and `done/<id>-up.mp4` (or `done/<id>.fail`) does not.

Worker loop: `git pull`, render every pending job, commit `done/`, `git push`, wait 2 minutes, repeat.
If a render fails, write the last 30 lines of its output to `done/<id>.fail`, commit, and move on.
Needs: node 22+, ffmpeg, a Chrome for HyperFrames (it downloads one; or set HYPERFRAMES_BROWSER_PATH).
