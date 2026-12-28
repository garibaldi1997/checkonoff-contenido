#!/bin/bash
# bash montar.sh <sal>: une cuadros y sonido en reel.mp4 (-14 LUFS)
set -e; S=$1; cd "$(dirname "$0")"; python3 sonido.py "$S"
M=$(ffmpeg -hide_banner -i "$S/mezcla.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | python3 -c "import sys,json;t=sys.stdin.read();j=json.loads(t[t.rindex('{'):]);print(f\"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}\")")
ffmpeg -v error -y -framerate 30 -i "$S/frames/f%05d.jpg" -i "$S/mezcla.wav" -af "loudnorm=I=-14:TP=-1.5:LRA=11:$M" -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 18 -preset slow -c:a aac -b:a 192k -ar 44100 -movflags +faststart -shortest "$S/reel.mp4"
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name:format=duration,size -of compact "$S/reel.mp4"; ffmpeg -hide_banner -i "$S/reel.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak|LRA):'
