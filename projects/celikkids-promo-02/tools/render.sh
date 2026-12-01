#!/usr/bin/env bash
# Celik Kids Promo 02 (fullscreen) — prepare media, build, check, render, thumbnail, verify.
#
#   tools/render.sh prepare <ScreenRecording_12-01.mp4> <voiceover.mp3> <theme-song.m4a> <v1-gameplay.mp4>
#   tools/render.sh build      # regenerate compositions + SRT + EDL from tools/build.py
#   tools/render.sh check      # hyperframes lint/runtime/layout check
#   tools/render.sh final      # renders/CelikKids_Promo_02_Fullscreen_v2.mp4 + thumbnail + verify
#   tools/render.sh thumb      # renders/CelikKids_Promo_02_Thumbnail.png only
#   tools/render.sh verify
#
# Needs node >= 22, ffmpeg, python3 and the hyperframes CLI (or set HF to the skill launcher:
# HF="node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs").
set -euo pipefail
cd "$(dirname "$0")/.."
HF=${HF:-"npx --yes hyperframes@0.9.104"}
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_NO_UPDATE_CHECK=1
OUT=renders
FINAL=$OUT/CelikKids_Promo_02_Fullscreen_v2.mp4
THUMB=$OUT/CelikKids_Promo_02_Thumbnail.png

case "${1:-}" in
  prepare)
    src=${2:?recording}; vo=${3:?voiceover}; song=${4:?theme song}; v1=${5:?v1 gameplay encode}
    mkdir -p assets/footage assets/audio thumbnail/assets/img
    # sharp layer: 1440 wide @30, keyframe every second (exact seeks); blur-fill layer: tiny blurred cover crop
    ffmpeg -v error -y -i "$src" -an -vf "scale=1440:-2:flags=lanczos,fps=30,format=yuv420p" \
      -c:v libx264 -preset medium -crf 19 -g 30 -movflags +faststart assets/footage/gameplay2.mp4
    ffmpeg -v error -y -i "$src" -an -vf "scale=-2:480,crop=270:480,gblur=sigma=9,eq=saturation=1.25:brightness=0.02,fps=30,format=yuv420p" \
      -c:v libx264 -preset medium -crf 26 -g 30 -movflags +faststart assets/footage/gameplay2-blur.mp4
    ffmpeg -v error -y -i "$src" -vn -c:a aac -b:a 192k assets/audio/gameplay2-audio.m4a
    cp "$v1" assets/footage/v1-gameplay.mp4
    cp "$vo" assets/audio/voiceover.mp3; cp "$song" assets/audio/theme-song.m4a
    # thumbnail stills (real frames)
    ffmpeg -v error -y -ss 306.2 -i "$src" -frames:v 1 -vf "crop=1640:2200:0:160" thumbnail/assets/img/xylo.png
    ffmpeg -v error -y -ss 168.4 -i "$src" -frames:v 1 -vf "crop=1640:2200:0:160" thumbnail/assets/img/traceA.png
    ffmpeg -v error -y -ss 6.0 -i "$src" -frames:v 1 -vf "scale=-2:480,crop=270:480,gblur=sigma=10,eq=saturation=1.3" thumbnail/assets/img/bg.png
    ;;
  build) python3 tools/build.py ;;
  check) python3 tools/build.py && $HF check ;;
  thumb)
    mkdir -p $OUT
    (cd thumbnail && $HF snapshot --at 0.5 --no-end -o ../$OUT/.thumb >/dev/null)
    cp $OUT/.thumb/frame-00-at-0.5s.png "$THUMB"; rm -rf $OUT/.thumb
    ;;
  final)
    python3 tools/build.py
    mkdir -p $OUT
    $HF render -q delivery --fps 30 --video-frame-format png -o "$FINAL"
    "$0" thumb
    cp CelikKids_Promo_02_Subtitles.srt $OUT/
    "$0" verify
    ;;
  verify)
    echo "== streams"; ffprobe -v error -show_entries stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,sample_rate,channels -of compact "$FINAL"
    echo "== duration"; ffprobe -v error -show_entries format=duration -of csv=p=0 "$FINAL"
    echo "== loudness"; ffmpeg -nostats -i "$FINAL" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"
    echo "== decode"; ffmpeg -v error -i "$FINAL" -f null - && echo "decodes cleanly"
    echo "== thumbnail"; ffprobe -v error -show_entries stream=width,height -of csv=p=0 "$THUMB"
    ;;
  *) sed -n '2,12p' "$0"; exit 1 ;;
esac
