#!/bin/bash
# bash hacer.sh <carpeta_salida>   (python con numpy, scipy, opencv, pillow en $PY; SOLO_SONIDO=1 no repite los cuadros)
set -e; cd "$(dirname "$0")"; O=$1; PY=${PY:-python3}; mkdir -p "$O"
[ -n "$SOLO_SONIDO" ] || $PY escena.py "$O"
$PY sonido.py "$O/mezcla.wav" ../../../voz
M=$(ffmpeg -hide_banner -i "$O/mezcla.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
g(){ echo "$M" | grep "\"$1\"" | sed 's/.*: "\(.*\)".*/\1/'; }
ffmpeg -v error -y -framerate 12 -i "$O/cuadros/f%05d.png" -i "$O/mezcla.wav" -af "loudnorm=I=-13.2:TP=-1:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset),aresample=44100,alimiter=limit=.84:level=0" -vf "fps=30,scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -profile:v high -pix_fmt yuv420p -crf 22 -maxrate 9M -bufsize 14M -preset slow -c:a aac -b:a 192k -ac 2 -movflags +faststart -shortest "$O/reel.mp4"
