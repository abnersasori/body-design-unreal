# Recorrido de prueba: los modos de siempre y después caminar (sano 200 s, derrame, recuperado). ruta.py
import json, os
D = os.path.dirname(os.path.abspath(__file__)) + '/recorrido.jsonl'
l = [json.loads(x) for x in open(D) if x.strip()][:24]   # los 24 primeros pasos son los de siempre
def cl(n, x, y): l.extend([[n + "_va", x, y, 0, 0, .25, 0], [n + "_baja", x, y, 1, 0, .12, 0], [n, x, y, 0, 0, .3, 0]])
X = (.8408, .9364); Y = (.328, .374); q = lambda n, t: l.append([n, .6, .97, 0, 0, t, 1])
cl('cuerpo', .133, .078); q('quieto_b', 4); cl('lado', .117, .867); cl('sano', X[1], Y[0]); q('sano0_b', 3); q('sano9_b', 60); q('sano99_b', 137)
cl('derr', X[0], Y[1]); q('derr0_b', .5); q('derr2_b', 4); cl('rec', X[1], Y[1]); q('rec0_b', 3); q('rec2_b', 40); cl('quieto2', X[0], Y[0]); q('fin_b', 3)
open(D, 'w').write('\n'.join(json.dumps(x) for x in l) + '\n')
