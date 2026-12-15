#!/bin/bash
# Assemble an "In This Town" short: rendered frames + audio/mix.wav + one-word captions -> <story>/<slug>.mp4, then QA.
# usage: [FRAMES=dir] [FPS=24] bash assemble.sh <story_dir> <slug> <total_frames>   (FRAMES defaults to <story>/render/frames)
set -u
S="$1"; SLUG="$2"; TOTAL="$3"
cd "$S"
FR="${FRAMES:-render/frames}"
FPS="${FPS:-30}"
DUR=$(python -c "print($TOTAL/$FPS)")
blank=$(find "$FR" -name 'f_*.jpg' -size -20k | wc -l)
have=$(ls "$FR" | grep -c '^f_')
[ "$have" = "$TOTAL" ] || { echo "STOPPED: $have of $TOTAL frames"; exit 1; }
[ "$blank" -le 4 ] || { echo "STOPPED: $blank blank frames"; exit 1; }
MSYS2_ARG_CONV_EXCL="*" ffmpeg -hide_banner -loglevel error -y -framerate "$FPS" -i "$FR/f_%04d.jpg" -i audio/mix.wav \
  -map 0:v:0 -map 1:a:0 -vf "scale=1080:1920:flags=lanczos,subtitles=captions.ass:fontsdir='C\:/Windows/Fonts'" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p \
  -af "aresample=192000,alimiter=limit=0.75:attack=1:release=60:level=disabled,aresample=48000" -c:a aac -b:a 256k -t "$DUR" -movflags +faststart "$SLUG.mp4"
vf=$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "$SLUG.mp4" | tr -dc 0-9)
echo "frames $vf / $TOTAL, $(du -h "$SLUG.mp4" | cut -f1)"
ffmpeg -hide_banner -nostats -i "$SLUG.mp4" -vf "blackdetect=d=0.1:pix_th=0.08,freezedetect=n=0.002:d=0.7" -af ebur128=peak=true -f null - 2>&1 \
  | grep -E "black_start|freeze_start|freeze_duration|^\s+I:|^\s+Peak:"
echo "QA done"
