# Pasa dos juegos de pesos (sano y recuperado) al código de la app. pesos.py [sano.txt recuperado.txt]
import sys, os
R = os.path.dirname(os.path.abspath(__file__)) + "/"; F = sys.argv[1:3] or ["sano_largo.txt", "n20.txt.media"]
t = '// Lo aprendido por la red (Caminar/pesos). Dos juegos de 38: pierna sana y pierna dañada. Generado con Caminar/pesos.py, no editar.\n#pragma once\nnamespace Camina\n{\nstatic const double Aprendido[2][76] = {\n'
for f in F:
    x = open(R + "pesos/" + f).read().split()[:76]; assert len(x) == 76; t += "\t{ " + ", ".join(x) + " },   // " + f + "\n"
open(R + "../Source/BodyDesign/CaminaPesos.h", "w", encoding="utf8").write(t + "};\n}\n")
