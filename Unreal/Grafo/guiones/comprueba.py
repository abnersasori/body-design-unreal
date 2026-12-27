# Comprueba el grafo. Sale con código 1 si hay un ciclo, una arista rota, una pieza perdida o un dato sin fuente.
#   python comprueba.py            revisa los datos
#   python comprueba.py --prueba   mete un ciclo a propósito (en memoria) para ver que lo caza
import json, sys, collections
from grafo import ciclo, lee, G
N = {}; mal = []
for v in lee('nodos'):
    if v['id'] in N: mal.append(f'nodo repetido: {v["id"]}')
    N[v['id']] = v
A = lee('aristas'); F = {f['id']: f for f in lee('fuentes')}; TIPOS = {'contiene', 'continua_en', 'pasa_por', 'irriga_a', 'drena_a', 'inerva_a', 'se_inserta_en'}
if '--prueba' in sys.argv:
    e = next(e for e in A if e['tipo'] == 'continua_en'); A.append(dict(e, de=e['a'], a=e['de'])); print('prueba: arista al revés', e['a'], '->', e['de'])
c = ciclo([(e['de'], e['a']) for e in A])
if c: mal.append('CICLO: ' + ' -> '.join(c))
for e in A:
    if e['de'] not in N or e['a'] not in N: mal.append(f'arista rota: {e["de"]} -> {e["a"]}')
    if e['tipo'] not in TIPOS: mal.append(f'tipo desconocido: {e["tipo"]}')
    if 'documento' in e['origen'] and not e['fuentes']: mal.append(f'arista de documento sin fuente: {e["de"]} -> {e["a"]}')
    mal += [f'fuente que no existe: {f}' for f in e['fuentes'] if f not in F]
for v in N.values():
    for x in v['fragmentos'] + v['medidas_publicadas']:
        if x['fuente'] not in F: mal.append(f'{v["id"]}: fuente que no existe {x["fuente"]}')
    for m in v['medidas_publicadas']:
        if not m.get('especie'): mal.append(f'{v["id"]}: medida sin especie ({m.get("que")})')
for f in F.values():
    if not str(f['url']).startswith('http'): mal.append(f'fuente sin enlace: {f["id"]}')
P = json.load(open(G.parent / 'Fuente/piezas.json', encoding='utf8')); u = collections.Counter(p['pieza'] for v in N.values() for p in v['piezas'])
if set(u) != {p[1] for p in P} or max(u.values()) > 1: mal.append('las piezas del grafo no son las de piezas.json')
hij = {e['a'] for e in A}; mal += [f'nodo suelto: {k}' for k in N if k not in hij and k != 'human-body']
print(f'{len(N)} nodos, {len(A)} aristas, {len(F)} fuentes, {sum(u.values())} piezas')
if mal: print('\n'.join(mal[:40])); print(f'MAL: {len(mal)}'); sys.exit(1)
print('BIEN: sin ciclos, sin aristas rotas, todas las piezas dentro y cada dato con su fuente')
