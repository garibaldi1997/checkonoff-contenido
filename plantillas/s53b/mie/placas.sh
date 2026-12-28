# placas de Blender -> $1 (carpeta; ruta absoluta). Tarda unos 30 min con 4 nucleos. Salta lo que ya existe.
P=${PY:-python}; o=$1; mkdir -p $o; cd "$(dirname "$0")"
h(){ [ -s $o/$1.png ] || { a=$o/$1.png; shift; $P escena.py $a "$@"; }; }
h A A 110; h D D 110; h M M 70; h P P 80; h C C 110; h C_180 C 110 180 .26 .535 .665 .765
for g in 000 014 034 058 086 112 136 158 180; do h D_$g D 80 $((10#$g)) .26 .53 .55 .75; done
