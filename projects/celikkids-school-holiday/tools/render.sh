#!/usr/bin/env bash
# Celik Kids School Holiday Promo 2026 — prepare, build, render, export, verify.
#   tools/render.sh prepare <ScreenRecording_12-06-2026 11-03-24_1.mp4> <theme-song.m4a>
#   tools/render.sh export
# Set HF to the hyperframes CLI (default: npx hyperframes@0.9.104).
set -euo pipefail
cd "$(dirname "$0")/.."
HF=${HF:-"npx --yes hyperframes@0.9.104"}
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_NO_UPDATE_CHECK=1
M=MARKETING
case "${1:-}" in
  prepare)
    src=${2:?recording}; song=${3:?theme song}; mkdir -p assets/footage assets/audio thumbnail/assets/img
    ffmpeg -v error -y -i "$src" -an -vf "scale=1440:-2:flags=lanczos,fps=30,unsharp=5:5:0.3:5:5:0,format=yuv420p" \
      -c:v libx264 -preset medium -crf 18 -g 30 -movflags +faststart assets/footage/game.mp4
    ffmpeg -v error -y -i "$src" -an -vf "crop=1640:1900:0:120,scale=-2:480,crop=270:480,gblur=sigma=9,eq=saturation=1.3:brightness=0.03,fps=30,format=yuv420p" \
      -c:v libx264 -preset medium -crf 26 -g 30 -movflags +faststart assets/footage/game-blur.mp4
    ffmpeg -v error -y -i "$src" -vn -c:a aac -b:a 192k assets/audio/game-audio.m4a
    cp "$song" assets/audio/theme-song.m4a
    ffmpeg -v error -y -ss 237.0 -i "$src" -frames:v 1 -vf "crop=1640:1960:0:100" thumbnail/assets/img/ball.png
    ffmpeg -v error -y -ss 125.3 -i "$src" -frames:v 1 -vf "crop=1640:1960:0:100" thumbnail/assets/img/word.png
    ffmpeg -v error -y -ss 160 -i "$src" -frames:v 1 -vf "crop=1640:1900:0:120,scale=-2:480,crop=270:480,gblur=sigma=10,eq=saturation=1.35" thumbnail/assets/img/bg.png
    ;;
  export)
    python3 tools/build.py; mkdir -p renders "$M"
    $HF render -q delivery --fps 30 --video-frame-format png -o renders/master.mp4
    # mix measured -20.5 LUFS / -5.2 dBTP: +4 dB -> about -16.5 LUFS / -1.2 dBTP
    ffmpeg -v error -y -i renders/master.mp4 -c:v copy -af "volume=4dB" -c:a aac -b:a 192k -movflags +faststart "$M/CelikKids_SchoolHoliday_Promo_2026.mp4"
    (cd thumbnail && $HF snapshot --at 0.5 --no-end -o snap >/dev/null) && cp thumbnail/snap/frame-00-at-0.5s.png "$M/CelikKids_SchoolHoliday_Thumbnail.png"
    f="$M/CelikKids_SchoolHoliday_Promo_2026.mp4"
    ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration -of compact "$f"
    ffmpeg -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"; ffmpeg -v error -i "$f" -f null - && echo "decodes cleanly"
    ;;
  *) sed -n '2,5p' "$0"; exit 1 ;;
esac
