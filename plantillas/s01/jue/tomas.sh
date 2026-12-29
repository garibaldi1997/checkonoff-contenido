#!/bin/bash
# tomas.sh <tx> <salida> <python con bpy>   (C2: dedo a punto ... C6: boton hundido; una a la vez: la memoria no da para dos)
A=$(dirname "$(readlink -f "$0")"); r(){ for i in 1 2; do nice -n 10 "$P" -W ignore "$A/escena.py" "$T" "$S" "$@" 2>&1 | grep "LISTO\|Error\|rror:" && break; done; }
T=$1; S=$2; P=$3
hay() { [ -s "$S/$1.png" ]; }
hay A || r A 36 100; hay I || r I 36 100; hay D || r D 36 100; hay B || r B 36 100; hay As || r As 24 100; hay F || r F 32 100
hay Hr || r H 28 85; { hay C2 && hay C3 && hay C4 && hay C5 && hay C6; } || r C 24 80 2,3,4,5,6; hay G || r G 24 180
