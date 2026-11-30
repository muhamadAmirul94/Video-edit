#!/usr/bin/env bash
# Celik Kids Official Promo V1 — prepare media, build, check, render, export, verify.
#
# Usage (from anywhere):
#   tools/render.sh prepare <promo.mp4> <voiceover.mp3> <theme-song.m4a>   # once per machine
#   tools/render.sh build      # regenerate compositions + SRT from tools/build.py
#   tools/render.sh check      # hyperframes lint/runtime/layout check
#   tools/render.sh preview    # fast draft MP4 in renders/
#   tools/render.sh final      # CelikKids_Official_Promo_V1.mp4 + thumbnail + verify
#
# Needs: node >= 22, ffmpeg, python3, and the hyperframes CLI (npx hyperframes) or the
# HyperFrames skill launcher (set HF="node /path/to/hyperframes/scripts/plugin-cli.mjs").
set -euo pipefail
cd "$(dirname "$0")/.."
HF=${HF:-"npx --yes hyperframes@0.9.104"}
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_NO_UPDATE_CHECK=1
OUT=renders
FINAL=$OUT/CelikKids_Official_Promo_V1.mp4
THUMB_AT=${THUMB_AT:-12.4}

case "${1:-}" in
  prepare)
    src=${2:?promo.mp4}; vo=${3:?voiceover.mp3}; song=${4:?theme-song.m4a}
    mkdir -p assets/footage assets/audio assets/img
    # iPad recording 1640x2360 @60 -> 1080 wide @30, keyframe every second so seeks stay exact
    ffmpeg -v error -y -i "$src" -an -vf "scale=1080:-2:flags=lanczos,fps=30,format=yuv420p" \
      -c:v libx264 -preset medium -crf 18 -g 30 -movflags +faststart assets/footage/gameplay.mp4
    ffmpeg -v error -y -i "$src" -vn -c:a aac -b:a 192k assets/audio/gameplay-audio.m4a
    cp "$vo" assets/audio/voiceover.mp3
    cp "$song" assets/audio/theme-song.m4a
    # official logo + Cikgu Celik, taken from the app's own screen at 220.5 s
    ffmpeg -v error -y -ss 220.5 -i "$src" -frames:v 1 /tmp/celik_owl_frame.png
    ffmpeg -v error -y -i /tmp/celik_owl_frame.png -vf "crop=440:400:580:345" assets/img/cikgu-celik.png
    ffmpeg -v error -y -i /tmp/celik_owl_frame.png -vf "crop=562:150:481:174" assets/img/logo-app.png
    ;;
  build)  python3 tools/build.py ;;
  check)  python3 tools/build.py && $HF check ;;
  preview)
    python3 tools/build.py
    mkdir -p $OUT
    $HF render -q draft --video-frame-format png -o $OUT/preview_draft.mp4
    ;;
  final)
    python3 tools/build.py
    mkdir -p $OUT
    $HF render -q delivery --fps 30 --video-frame-format png -o "$FINAL"
    # thumbnail: a designed frame from the film itself
    ffmpeg -v error -y -ss "$THUMB_AT" -i "$FINAL" -frames:v 1 $OUT/CelikKids_Promo_Thumbnail.png
    cp CelikKids_Promo_Subtitles.srt $OUT/
    "$0" verify
    ;;
  verify)
    f=$FINAL
    echo "== streams"; ffprobe -v error -show_entries stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,sample_rate,channels -of compact "$f"
    echo "== duration"; ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"
    echo "== loudness"; ffmpeg -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
    echo "== decode test"; ffmpeg -v error -i "$f" -f null - && echo "decodes cleanly"
    ;;
  *) sed -n '2,13p' "$0"; exit 1 ;;
esac
