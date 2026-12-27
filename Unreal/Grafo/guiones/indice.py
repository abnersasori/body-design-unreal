# Hace el índice por significado: un vector por nombre, uno por descripción y uno por cada fragmento leído. Python 3.13.
import json, time, collections, numpy as np
from grafo import lee, D
from modelo import Modelo
t0 = time.time(); N = lee('nodos'); I = {v['id']: v for v in N}; A = lee('aristas'); rel = collections.defaultdict(list)
DICE = {'continua_en': ('sigue en', 'viene de'), 'irriga_a': ('irriga', 'recibe sangre de'), 'drena_a': ('drena en', 'recoge de'), 'inerva_a': ('inerva', 'lo inerva'), 'pasa_por': ('pasa por', None), 'se_inserta_en': ('se inserta en', None), 'contiene': (None, 'forma parte de')}
for e in A:
    x, y = DICE[e['tipo']]
    if x: rel[e['de']].append((x, I[e['a']]['es']))
    if y: rel[e['a']].append((y, I[e['de']]['es']))
T = []
for v in N:
    if v['id'] == 'human-body' or v['tipo'] == 'sistema': continue
    T.append((v['id'], 'nombre', v['es'])); 
    if v['en'] != v['es']: T.append((v['id'], 'nombre', v['en']))
    T += [(v['id'], 'coloquial', c.strip()) for c in v.get('coloquial', '').split(', ') if c]
    g = collections.defaultdict(list); [g[a].append(b) for a, b in rel[v['id']]]
    T.append((v['id'], 'descripcion', f'{v["es"]} ({v["tipo"]}). ' + '. '.join(f'{a} {", ".join(b[:5])}' for a, b in g.items())))
    T += [(v['id'], f'fragmento:{k}', f'{v["es"]}: {f["texto"]}') for k, f in enumerate(v['fragmentos'])]
u = {}; [u.setdefault(t[2], len(u)) for t in T]
# lo que no cambió se aprovecha de la vez anterior
V = np.zeros((len(u), 384), 'f4'); ya = {}
if (D / 'vectores.npy').exists() and (D / 'textos.json').exists():
    W = np.load(D / 'vectores.npy'); ya = {c: W[i] for _, _, i, c in json.load(open(D / 'textos.json', encoding='utf8'))}
nuevos = [t for t in u if t not in ya]
for t, i in u.items():
    if t in ya: V[i] = ya[t]
if nuevos: V[[u[t] for t in nuevos]] = Modelo(8)(nuevos)
np.save(D / 'vectores.npy', V.astype('f2'))
json.dump([[a, b, u[c], c] for a, b, c in T], open(D / 'textos.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(T), 'textos,', len(u), 'distintos,', len(nuevos), 'nuevos,', round(time.time() - t0, 1), 's')
