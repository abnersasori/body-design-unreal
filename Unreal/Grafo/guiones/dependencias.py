# Qué necesita cada parte para funcionar, y dónde va lo que falta. Python 3.11 (scipy).
# Sale de las flechas documentadas del grafo más doc/reglas.json; escribe datos/dependencias.jsonl y datos/sitios.jsonl
import collections, json
import numpy as np
from scipy.spatial import cKDTree
from grafo import lee, guarda, D, G
N = {v['id']: v for v in lee('nodos')}; A = lee('aristas'); C = lee('cierres'); COND = ('arteria', 'vena', 'conducto', 'nervio')
REG = json.load(open(G / 'doc/reglas.json', encoding='utf8'))['reglas']; sale = collections.defaultdict(list); entra = collections.defaultdict(list)
for e in A: sale[e['de']].append(e); entra[e['a']].append(e)
fluye = lambda e: e['tipo'] in ('continua_en', 'drena_a')
def tras(k, g, ex):
    vis, cola = set(), [k]
    while cola:
        for e in g[cola.pop()]:
            if fluye(e) and e[ex] not in vis: vis.add(e[ex]); cola.append(e[ex])
    return vis
def regla(papel, v):
    n = v['en'].lower().replace('left ', '').replace('right ', '')
    for r in REG:
        if r['papel'] == papel and r.get('nodo', n) == n and r.get('para', v['tipo']) == v['tipo'] and r.get('sistema', v['sistema']) == v['sistema']: return r
L = []
LADO = {'izquierdo': 'left-', 'derecho': 'right-'}
def pon(x, y, papel, e):
    if N[y]['lado'] not in LADO: z = LADO.get(N[x]['lado'], '') + y; y = z if z in N else y      # si existe la del mismo lado, es esa
    r = regla(papel, N[x])
    if papel == 'nervio' and not r: return      # solo hay fuente de que el nervio sea imprescindible para el músculo
    if N[y]['tipo'] in ('zona', 'abertura', 'sistema') or N[x]['tipo'] in ('zona', 'abertura', 'sistema') or not (N[x]['aplica'] and N[y]['aplica']): return
    L.append(dict(nodo=x, necesita=y, papel=papel, firmeza=r['firmeza'], porque=r['porque'], fuentes=e['fuentes'], fuentes_regla=r['fuentes'], origen='documento' if e['fuentes'] else 'nombre'))
for k, v in N.items():
    if v['tipo'] in COND:       # un conducto depende de lo que tiene delante en su recorrido
        for e in entra[k]:
            if fluye(e) or (e['tipo'] == 'inerva_a' and v['tipo'] == 'nervio'): pon(k, e['de'], 'entrada', e)
        continue
    for papel, g, t, ex, cl in (('riego', entra, 'irriga_a', 'de', None), ('nervio', entra, 'inerva_a', 'de', None), ('desagüe', sale, 'drena_a', 'a', None), ('salida', sale, 'continua_en', 'a', 'conducto'), ('entrada', entra, 'continua_en', 'de', None), ('apoyo', sale, 'se_inserta_en', 'a', None)):
        es = [e for e in g[k] if e['tipo'] == t and (not cl or N[e[ex]]['tipo'] == cl)]
        if papel == 'salida': es += [c for c in C if c['de'] == k and N[c['a']]['tipo'] == 'conducto']
        ids = {e[ex] for e in es}
        # si la fuente nombra el tronco y también su rama, manda la más cercana a la parte
        if papel == 'riego': ids = {i for i in ids if not (tras(i, sale, 'a') & ids)}
        if papel == 'desagüe': ids = {i for i in ids if not (tras(i, entra, 'de') & ids)}
        for e in es:
            if e[ex] in ids: pon(k, e[ex], papel, e)
L = list({(d['nodo'], d['necesita'], d['papel']): d for d in L}.values()); 
if any(d['nodo'] == d['necesita'] for d in L): L = [d for d in L if d['nodo'] != d['necesita']]
guarda('dependencias', L)

# ---------- Dónde va cada parte que falta: último punto con malla antes, primero con malla después y por dónde pasa ----------
MU = np.load(D / 'muestras.npy', mmap_mode='r'); INI = np.load(D / 'muestras_ini.npy'); hij = collections.defaultdict(list)
for e in A:
    if e['tipo'] == 'contiene': hij[e['de']].append(e['a'])
def pz(k): s = {p['pieza'] for p in N[k]['piezas']}; [s.update(pz(h)) for h in hij[k]]; return s
mem = {}
def pts(k):
    if k not in mem: mem[k] = np.concatenate([MU[INI[i]:INI[i + 1]] for i in sorted(pz(k))]).astype('f8') * 1000
    return mem[k]
vale = lambda k: N[k]['con_malla'] and N[k]['tipo'] not in ('sistema', 'zona') and N[k].get('malla', {}).get('n_piezas', 99) < 40
def cerca(k, g, ex, tipos):
    """primeras partes con malla siguiendo el recorrido, y las que faltan por el camino"""
    vis, cola, r, med = {k}, collections.deque([(k, [])]), [], []
    while cola:
        x, cam = cola.popleft()
        for e in g[x]:
            y = e[ex]
            if e['tipo'] not in tipos or y in vis: continue
            vis.add(y)
            if vale(y): r.append((y, cam))
            elif len(cam) < 5 and N[y]['tipo'] not in ('sistema', 'zona'): cola.append((y, cam + [y]))
    n = min((len(c) for _, c in r), default=0); return [(y, c) for y, c in r if len(c) == n]
S = []
for k in dict.fromkeys(d['necesita'] for d in L):
    v = N[k]
    if v['con_malla']: continue
    a = cerca(k, entra, 'de', ('continua_en', 'drena_a', 'inerva_a') if v['tipo'] == 'nervio' else ('continua_en', 'drena_a')); b = cerca(k, sale, 'a', ('continua_en', 'drena_a', 'irriga_a', 'inerva_a'))
    s = dict(nodo=k, viene_de=[x for x, _ in a], faltan_antes=a[0][1] if a else [], va_a=[x for x, _ in b], faltan_despues=b[0][1] if b else [],
             documentado_antes=[e['de'] for e in entra[k] if fluye(e) or e['tipo'] == 'inerva_a'], documentado_despues=[e['a'] for e in sale[k] if e['tipo'] in ('continua_en', 'drena_a', 'irriga_a', 'inerva_a')],
             pasa_por=[dict(nodo=e['a'], como=(e['detalle'] or [None])[0], centro_mm=N[e['a']]['malla']['centro_mm'] if N[e['a']]['con_malla'] else None) for e in sale[k] if e['tipo'] == 'pasa_por'])
    m = None
    for x, _ in a[:4]:
        t = cKDTree(pts(x))
        for y, _ in b[:12]:
            if x == y: continue
            d, w = t.query(pts(y)); i = int(d.argmin())
            if m is None or d[i] < m[0]: m = (float(d[i]), x, y, pts(x)[w[i]], pts(y)[i])
    if m: s.update(entre=[m[1], m[2]], hueco_mm=round(m[0], 1), desde_mm=m[3].round(1).tolist(), hasta_mm=m[4].round(1).tolist())
    S.append(s)
guarda('sitios', S); print(len(L), 'dependencias', dict(collections.Counter(d['papel'] for d in L)), '| de documento', sum(d['origen'] == 'documento' for d in L), '| sitios', len(S), 'entre dos puntos', sum('entre' in s for s in S))
