#!/bin/bash
# pide_fotos.sh serie [guion.py|-] [foto...]: regenera (si hay guion) y fotografía en el motor en espera
G="@BODY_DESIGN_ROOT@/Unreal/Guiones"; cd "@BODY_DESIGN_ROOT@/Unreal/Guiones"; s=$1; g=${2:--}; shift 2; n=f$(date +%s)
{ [ "$g" != - ] && echo "exec(compile(open(D+'$g',encoding='utf8').read(),'$g','exec'))"; echo "SERIE='$s'; SOLO_='$*'.split(); exec(compile(open(D+'fotos_tejido.py',encoding='utf8').read(),'fotos','exec'))"; } > $n.py
a=$(date +%s); bash manda.sh $n.py 500 | tail -12; mv $n.py /tmp/
for i in $(seq 200); do f=../Fotos/realismo/$s/hecho.txt; [ -f $f ] && [ $(stat -c %Y $f) -gt $a ] && { cat $f; exit; }; sleep 1; done; echo "sin terminar"
