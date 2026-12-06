#!/usr/bin/env bash
# Celik Kids Promo V2 (professional fullscreen) — build, render, export, verify.
#   tools/render.sh prepare <ScreenRecording_12-06-2026 11-03-24_1.mp4> <theme-song.m4a>
#   tools/render.sh export
set -euo pipefail
cd "$(dirname "$0")/.."
HF=${HF:-"npx --yes hyperframes@0.9.104"}
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_NO_UPDATE_CHECK=1
M=MARKETING_V2
case "${1:-}" in
  prepare)
    src=${2:?recording}; song=${3:?theme song}; mkdir -p assets/footage assets/audio thumbnail/assets/img
    ffmpeg -v error -y -i "$src" -an -vf "scale=1440:-2:flags=lanczos,fps=30,unsharp=5:5:0.3:5:5:0,format=yuv420p" \
      -c:v libx264 -preset medium -crf 18 -g 30 -movflags +faststart assets/footage/game.mp4
    ffmpeg -v error -y -i "$src" -an -vf "crop=1640:1900:0:120,scale=-2:480,crop=270:480,gblur=sigma=9,eq=saturation=1.3:brightness=0.03,fps=30,format=yuv420p" \
      -c:v libx264 -preset medium -crf 26 -g 30 -movflags +faststart assets/footage/game-blur.mp4
    ffmpeg -v error -y -i "$src" -vn -c:a aac -b:a 192k assets/audio/game-audio.m4a
    cp "$song" assets/audio/theme-song.m4a
    ffmpeg -v error -y -ss 236.9 -i "$src" -frames:v 1 -vf "crop=1640:2000:0:160,scale=1080:-2:flags=lanczos" thumbnail/assets/img/ball.png
    ;;
  export)
    python3 tools/build.py; mkdir -p renders "$M"
    $HF render -q delivery --fps 30 --video-frame-format png -o renders/master.mp4
    f="$M/CelikKids_Promo_V2_Professional_Fullscreen.mp4"
    ffmpeg -v error -y -i renders/master.mp4 -c:v copy -af "volume=3dB,alimiter=limit=0.75:level=disabled" -c:a aac -b:a 192k -movflags +faststart "$f"
    (cd thumbnail && $HF snapshot --at 0.5 --no-end -o snap >/dev/null) && cp thumbnail/snap/frame-00-at-0.5s.png "$M/CelikKids_Promo_V2_Thumbnail.png"
    ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration -of compact "$f"
    ffmpeg -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"; ffmpeg -v error -i "$f" -f null - && echo "decodes cleanly"
    ;;
  *) sed -n '2,4p' "$0"; exit 1 ;;
esac
