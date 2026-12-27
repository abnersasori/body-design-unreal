#!/bin/bash
# manda.sh guion.py [segundos]: lo ejecuta en el motor en espera y muestra lo que imprime
cd "$(dirname "$0")"; n=${1%.py}; rm -f cola/$n.sal; cp $1 cola/$n.t; mv cola/$n.t cola/$n.py
for i in $(seq 1 $((${2:-55}*4))); do [ -f cola/$n.sal ] && { cat cola/$n.sal; exit; }; sleep .25; done; echo "sigue trabajando"
