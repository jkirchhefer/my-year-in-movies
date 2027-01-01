#!/usr/bin/env bash
# Turn a scrolling screen recording into contact sheets that can be read as images.
# usage: sheets.sh recording.mp4 outdir [frames_per_second=2]
set -euo pipefail
in=$1; out=$2; fps=${3:-2}; mkdir -p "$out"
ffmpeg -v error -y -i "$in" -vf "fps=$fps,scale=360:-2,tile=6x2" "$out/sheet%02d.png"
ls "$out"
