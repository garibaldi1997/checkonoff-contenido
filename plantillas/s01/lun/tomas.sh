#!/bin/bash
# bash tomas.sh <trabajo> <python con bpy> <carril 1|2>   dibuja todas las tomas en <trabajo>/tomas (dos carriles a la vez)
AQ=$(cd "$(dirname "$0")" && pwd); W=$1; PY=$2; S=$W/tomas; mkdir -p $S; [ -f $W/tx/etiqueta.png ] || $PY $AQ/texturas.py $W/tx
d(){ o=$S/$1$4.png; [ -f $o ] || nice -n 10 $PY -W ignore $AQ/escena.py $W/tx $S $1 n=$2 esc=$3 suf=$4 hilos=2 "${@:5}" 2>&1 | grep -iE "error|line [0-9]"; echo "$1$4 $(date +%T)"; }
q(){ read a b c <<< $($PY -c "import json;x=json.load(open('$AQ/cajas.json'))['$2'];print(x[0],x[1],','.join(map(str,x[2])))"); nice -n 10 $PY -W ignore $AQ/escena.py $W/tx $S $1 seq=$2 n=${3} esc=$4 desde=$a hasta=$b caja=$c hilos=2 "${@:5}" 2>&1 | grep -iE "error|line [0-9]"; echo "$2 $(date +%T)"; }
if [ $3 = 1 ]; then
 d A 40 125 J hay=01234; d A 32 105 L letras=1; d M 40 106; d P 40 106; d A 24 80 Ls letras=1 luz=sombra; d A 32 110 0; d A 24 80 0s luz=sombra; d A 24 80 Js hay=01234 luz=sombra
 q A toma 16 110 hay=01234; fi
if [ $3 = 1b ] || [ $3 = 1 ]; then
 q M rueda 14 106; q Q p3 14 106 hay=012; q Q p4 14 106 hay=0123
fi
if [ $3 = 2 ]; then
 d T 40 106; d Q 40 106 "" hay=012; d C 40 112 "" hay=4; d A 32 110 Z hay=0123 sin4=1
 q P p0 14 106; q P p1 14 106 hay=0; d T 32 106 2 hay=2; q T p2 12 85; q A etiqueta 16 110 hay=0123 sin4=1 eti=1
fi
echo fin $3
