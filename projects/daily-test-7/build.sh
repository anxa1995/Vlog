#!/bin/bash
# Dựng vlog: bash projects/daily-test-7/build.sh  (source ở work/daily7/src)
set -e
P="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$P/../.." && pwd)"; W="$ROOT/work/daily7"
mkdir -p "$W/seg" "$W/aud"; rm -f "$W"/seg/* "$W"/aud/*
# ảnh final: sáng hơn + bớt vàng cam cho khớp tông clip kết quả
PHOTO_FX="eq=gamma=1.12:brightness=0.02:saturation=0.97"
Z="null"  # không zoom / không tăng tốc — chỉ jump cut
EXT=" $(python3 -c "
import os
r=[l.split()[0] for l in open('$P/edl.txt') if l.strip() and not l.startswith('#')]
x={l.split()[0] for l in open('$P/xfade.txt') if l.strip() and not l.startswith('#')} if os.path.exists('$P/xfade.txt') else set()
print(' '.join(r[i] for i in range(len(r)-1) if r[i+1] in x))") "
grep -v '^#' "$P/edl.txt" | while read n src ss d rest; do
  [[ $EXT == *" $n "* ]] && d=$(python3 -c "print($d+0.5)")  # dài thêm cho chuyển cảnh mờ dần
  z=${Z//DUR/$d}
  if [[ $src == *.JPG || $src == *.jpg ]]; then
    if [[ $(python3 -c "from PIL import Image;im=Image.open('$W/src/$src');w,h=im.size;o=im.getexif().get(274,1);print(1 if (w>h)!=(o in (5,6,7,8)) else 0)") == 1 ]]; then  # ảnh ngang: hiện cả bộ móng, nền mờ
      pvf="split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,boxblur=30:2,eq=brightness=-0.06[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2,$PHOTO_FX,$z,fps=30"
    else
      pvf="scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,$PHOTO_FX,$z,fps=30"
    fi
    ffmpeg -nostdin -v error -y -loop 1 -framerate 30 -t $d -i "$W/src/$src" -filter_complex "$pvf" -c:v libx264 -preset medium -crf 10 -pix_fmt yuv420p "$W/seg/$n.mp4"
    ffmpeg -nostdin -v error -y -f lavfi -t $d -i anullsrc=r=48000:cl=stereo -c:a pcm_s16le "$W/aud/$n.wav"; continue
  fi
  w=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height:stream_side_data=rotation -of csv=p=0 "$W/src/$src" | tr '\n' ,)
  rot=$(awk -v s="$src" '$1==s{print $2}' "$P/rotate.txt" 2>/dev/null)
  if [[ -n $rot ]]; then  # clip ngang quay từ trên xuống: xoay cho đầy khung dọc
    vf="fps=30,transpose=$rot,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,$z"
  elif [[ $(ffprobe -v error -select_streams v:0 -show_entries stream=width,height:stream_side_data=rotation -of csv=p=0 "$W/src/$src" | python3 -c "import sys;v=[x for x in sys.stdin.read().replace(chr(10),',').split(',') if x];w,h=int(v[0]),int(v[1]);r=abs(int(v[2])) if len(v)>2 else 0;print(1 if (w>h)!=(r in (90,270)) else 0)") == 1 ]]; then  # clip ngang  # clip ngang: nền mờ + khung giữa
    vf="split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,boxblur=30:2,eq=brightness=-0.06[bg];[b]scale=1080:-2:flags=lanczos[fg];[bg][fg]overlay=0:(H-h)/2,$z,fps=30"
  else
    vf="fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,$z"
  fi
  fx=$(awk -F'\t' -v n="$n" '$1==n{print $2}' "$P/fx.txt" 2>/dev/null)
  [[ -n $fx ]] && vf="$vf,$fx"  # làm sạch / chỉnh riêng cut này
  ffmpeg -nostdin -v error -y -ss $ss -t $d -i "$W/src/$src" -an -filter_complex "$vf" -c:v libx264 -preset medium -crf 10 -pix_fmt yuv420p -r 30 "$W/seg/$n.mp4"
  if grep -qx "$n" "$P/mute.txt" 2>/dev/null; then  # chủ kênh muốn tắt tiếng cut này
    ffmpeg -nostdin -v error -y -f lavfi -t $d -i anullsrc=r=48000:cl=stereo -c:a pcm_s16le "$W/aud/$n.wav"; continue
  fi
  ffmpeg -nostdin -v error -y -ss $ss -t $d -i "$W/src/$src" -vn -map 0:a:0 -af "aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.08,afade=t=out:st=$(python3 -c "print($d-0.1)"):d=0.1,apad,atrim=0:$d" -c:a pcm_s16le "$W/aud/$n.wav"
done
python3 "$P/assemble.py" "$P" "$W"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$W/base.mp4"); echo "base $DUR s"
python3 "$P/graphics.py" "$W"
rm -rf "$W/frames"; mkdir -p "$W/frames"; N=$(python3 -c "import math;print(math.ceil($DUR*30))")
for k in 0 1 2 3; do node "$ROOT/pipeline/gfx/render.js" "$W/overlay.html" "$W/frames" 30 $((k*N/4)) $(((k+1)*N/4)) & done; wait
GR="eq=brightness=0.015:saturation=1.06:contrast=1.03"
ffmpeg -nostdin -v error -y -i "$W/base.mp4" -framerate 30 -i "$W/frames/f_%05d.png" -i "$W/ambient.wav" \
  -filter_complex "[0:v]$GR[b];[b][1:v]overlay=0:0:format=auto[v];[2:a]highpass=f=80,loudnorm=I=-20:TP=-2:LRA=11[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -tune film -profile:v high -crf 14 -maxrate 30M -bufsize 60M -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$W/final.mp4"
ffmpeg -nostdin -v error -y -i "$W/final.mp4" -vf "fps=1/3,scale=180:-2,tile=8x2" -frames:v 1 "$W/final_sheet.jpg"
ffprobe -v error -show_entries format=duration,size -of compact "$W/final.mp4"
