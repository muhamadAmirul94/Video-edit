#!/usr/bin/env bash
# Jooaracat website promo — prepare footage, build, render, export, verify.
#   tools/render.sh prepare <original ScreenRecording .mov>   # never modifies the original
#   tools/render.sh export                                     # build + render + EXPORT/*
# Optional: put a licensed track at assets/audio/music.mp3 and run export again; the build
# script mixes it in automatically and EXPORT/..._Final.mp4 then carries the music.
set -euo pipefail
cd "$(dirname "$0")/.."
HF=${HF:-"npx --yes hyperframes@0.9.104"}
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 HYPERFRAMES_NO_UPDATE_CHECK=1
case "${1:-}" in
  prepare)
    src=${2:?original .mov}; mkdir -p assets/footage assets/img
    # 30 fps CFR, AssistiveTouch button softened (exact box), light sharpening
    ffmpeg -v error -y -i "$src" -an -vf "fps=30,delogo=x=15:y=246:w=160:h=162,unsharp=5:5:0.35:5:5:0,format=yuv420p" \
      -c:v libx264 -preset slow -crf 16 -g 30 -movflags +faststart assets/footage/site.mp4
    # hero: unfiltered (button is faint there; delogo would damage the headline)
    ffmpeg -v error -y -t 1.6 -i "$src" -an -vf "fps=30,unsharp=5:5:0.35:5:5:0,format=yuv420p" \
      -c:v libx264 -preset slow -crf 16 -g 30 -movflags +faststart assets/footage/hero-raw.mp4
    # product grid still with the button replaced by the real page pixels from another frame
    tmp=$(mktemp -d); python3 tools/clean_stills.py "$src" "$tmp"
    ffmpeg -v error -y -i "$tmp/grid.png" -vf "unsharp=5:5:0.35:5:5:0" assets/img/grid-clean.png
    ffmpeg -v error -y -ss 13.6 -i "$src" -frames:v 1 -vf "crop=330:290:20:0" assets/img/logo-header.png
    ;;
  export)
    python3 tools/build.py; mkdir -p renders EXPORT
    $HF render -q delivery --fps 30 --video-frame-format png -o renders/master.mp4
    # SFX-only mix sits at -23 LUFS / -8 dBTP: +5 dB lands at about -18 LUFS / -3 dBTP
    ffmpeg -v error -y -i renders/master.mp4 -c:v copy -af "volume=5dB" -c:a aac -b:a 192k -movflags +faststart EXPORT/Jooaracat_Website_Promo_Final.mp4
    if [ -f assets/audio/music.mp3 ]; then
      mv assets/audio/music.mp3 assets/audio/music.mp3.off; python3 tools/build.py
      $HF render -q delivery --fps 30 --video-frame-format png -o renders/master_nomusic.mp4
      mv assets/audio/music.mp3.off assets/audio/music.mp3; python3 tools/build.py
      ffmpeg -v error -y -i renders/master_nomusic.mp4 -c:v copy -af "volume=5dB" -c:a aac -b:a 192k -movflags +faststart EXPORT/Jooaracat_Website_Promo_No_Music.mp4
    else
      cp EXPORT/Jooaracat_Website_Promo_Final.mp4 EXPORT/Jooaracat_Website_Promo_No_Music.mp4
    fi
    ffmpeg -v error -y -ss 27.9 -i renders/master.mp4 -frames:v 1 -q:v 2 EXPORT/Jooaracat_Thumbnail.jpg
    for f in EXPORT/*.mp4; do echo "== $f"; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration -of compact "$f"
      ffmpeg -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):"; ffmpeg -v error -i "$f" -f null - && echo ok; done
    ;;
  *) sed -n '2,6p' "$0"; exit 1 ;;
esac
