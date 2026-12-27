#!/bin/bash
cd "$(dirname "$0")"; (./construye.sh "$@"; grep -q listo uno.log && ./prueba.sh) > /tmp/sal.txt 2>&1; echo fin >> /tmp/sal.txt
