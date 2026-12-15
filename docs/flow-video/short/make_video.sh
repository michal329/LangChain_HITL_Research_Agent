#!/bin/sh
# Joins the rendered segments, adds the narration and Hebrew subtitles.
set -e
cd "$(dirname "$0")"
python3 make_vtt.py
ls out/seg*.mp4 | sort -V | sed "s/^/file '/;s/$/'/;s#file '#file '$(pwd)/#" > out/list.txt
ffmpeg -y -v error -f concat -safe 0 -i out/list.txt -i narration.m4a -i subtitles.he.vtt \
  -map 0:v -map 1:a -map 2:s -c:v copy -c:a copy -c:s mov_text -metadata:s:s:0 language=heb \
  -movflags +faststart -shortest video.mp4
ls -la video.mp4
