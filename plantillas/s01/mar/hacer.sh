#!/bin/bash
# Reel "Queridos Reyes Magos" (mar 5/1/2027), de principio a fin.  hacer.sh <trabajo>
# Hace falta: python con bpy, numpy, scipy, opencv-python-headless, pillow, scikit-image y fonttools; ffmpeg con rubberband;
# y para los cuerpos (reyes.py): MakeHuman y CMU mocap, como explica plantillas/s53b/mie/LEEME.md (variables MH y BVH).
set -e; cd "$(dirname "$0")"; T=$(realpath -m "$1"); P="$T/placas"; mkdir -p "$P"; PY=${PY:-python3}
$PY papeles.py "$P"; e() { nice -n 10 $PY escena.py "$P" "$@"; }
for c in M K W F; do e $c a P; e $c a G 8; e $c a A 26; e $c a S 12; done; e M a T 20; e F a T 20
e C d P; e C d G 8; for c in K C; do e $c d A 26; e $c d S 12; done; e M d A 26 100 papel; e M d S 12 100 papel
# la carta y el ticket se mueven: placa sin papel y papel solo
for x in "M a" "C d"; do e $x A 16 60 papel; e $x S 8 60 papel; e $x G 8 100 'bota*'; e $x A 16 60 'bota*'; e $x S 8 60 'bota*'; done
$PY sonido.py "$T"; $PY reel.py "$T" "$P"
