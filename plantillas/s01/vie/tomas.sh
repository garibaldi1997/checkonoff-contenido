#!/bin/bash
# bash tomas.sh <trabajo> <python con bpy> <carril 1|2> [n] [esc] [carpeta]   dibuja las tomas; dos carriles a la vez
AQ=$(cd "$(dirname "$0")" && pwd); W=$1; PY=$2; N=${4:-14}; X=${5:-100}; S=$W/${6:-tomas}; [ -f $W/tx/hoja.png ] || $PY $AQ/texturas.py $W/tx
d(){ nice -n 10 $PY -W ignore $AQ/escena.py $W/tx $S $1 us=$2 n=$N esc=$X pos=1 hilos=${HILOS:-2} 2>&1 | grep -iE "error:|line [0-9]|listo"; date +%T; }
if [ $3 = 1 ]; then d pluma 0,.125,.25,.375,.5,.625,.75,.875,1; d mordida 0,.125,.25,.375,.5,.625,.75,.875,1; d hilo 0,.03,.06,.09,.13,.17,.21,.25,.34,.42,.5,.66,.83,1; d vacia 0,1; d libreta 0,.4,1; d firmas 0,1
else d renglon 0,.33,.66,1; d marco 0,.4,1; d recado 0,.5,1; d expertos 0,.5,1; d sala 0,.3,.5,.7,1; d cojin 0,.5,1; d placa 0,.4,1; fi
echo FIN $3
