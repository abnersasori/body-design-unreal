# Avisa de lo que no puede funcionar porque le falta algo, y enseña qué se cae al desconectar una parte. Python 3.13.
#   python avisa.py                                       escribe AVISOS.md y datos/avisos.jsonl
#   python avisa.py "riñón izquierdo"                     qué necesita esa parte y qué le falta
#   python avisa.py --quita "arteria renal izquierda"     qué deja de funcionar aguas abajo (en un cuerpo completo)
#   python avisa.py --pon "arteria femoral profunda izquierda"   qué se arregla en el modelo si se construye
#   python avisa.py --prueba                              casos con respuesta conocida
import collections, sys
from functools import lru_cache
from grafo import ciclo, lee, guarda, G
N = {v['id']: v for v in lee('nodos')}; A = lee('aristas'); F = {f['id']: f for f in lee('fuentes')}; DEP = lee('dependencias'); SIT = {s['nodo']: s for s in lee('sitios')}
COND = ('arteria', 'vena', 'conducto', 'nervio'); NI, PARTE, SI = 0, 1, 2; PAL = {0: 'no funciona', 1: 'funciona a medias', 2: 'funciona'}
nec = collections.defaultdict(lambda: collections.defaultdict(list)); sigue = collections.defaultdict(list); hijos = collections.defaultdict(list)
for d in DEP: nec[d['nodo']][d['papel']].append(d)
nec = {k: dict(v) for k, v in nec.items()}; pide = lambda k: nec.get(k, {})      # fijo: consultar no añade nada
for e in A:
    if e['tipo'] == 'continua_en': sigue[e['de']].append(e['a'])
    if e['tipo'] == 'contiene': hijos[e['de']].append(e['a'])
# un trozo de músculo u órgano sin riego o nervio propios leídos usa los del entero que lo contiene
hereda = collections.defaultdict(list); PADRE = ('músculo', 'órgano', 'segmento')
for e in A:
    if e['tipo'] == 'contiene' and N[e['de']]['tipo'] in PADRE and N[e['a']]['tipo'] in PADRE and N[e['a']]['aplica']: hereda[e['a']].append(e['de'])
@lru_cache(None)
def arriba(k):
    r = {p: (l, None) for p, l in pide(k).items()}
    for q in hereda[k]:
        for p, (l, _) in arriba(q).items():
            if p in ('riego', 'nervio') and p not in r: r[p] = (l, q)
    return r
es = lambda k: N[k]['es']; con = lambda k: N[k]['tipo'] in COND + ('cavidad',)
# una parte sin pieza propia no corta el paso si las de antes y después se tocan (3 mm)
toca = lambda k: (N[k].get('acotada') or {}).get('hueco_mm', 99) <= 3
def estado_modelo(k): return N[k]['con_malla'] or toca(k) or N[k]['tipo'] in ('zona', 'abertura', 'sistema')


@lru_cache(None)
def propios(k):
    """lo que pide una parte: lo suyo, lo del entero que la contiene y, en un músculo entero, lo que piden sus cabezas"""
    r = dict(arriba(k)); h = [x for x in hijos[k] if N[x]['tipo'] == 'músculo' and N[x]['aplica']] if N[k]['tipo'] == 'músculo' else []
    for p in ('riego', 'nervio'):
        l = [d for x in h for d in pide(x).get(p, [])]
        if p not in r and l: r[p] = (list({d['necesita']: d for d in l}.values()), next(x for x in h if pide(x).get(p)))
    return r


class Red:
    """Como en Grasshopper: cada parte tiene lo que le LLEGA, lo que SALE de ella y si FUNCIONA. Se recalcula entero."""
    def __init__(s, hay): s.hay = hay; s.llega = lru_cache(None)(s._llega); s.sale = lru_cache(None)(s._sale); s.fun = lru_cache(None)(s._fun); s.da = lru_cache(None)(s._da)
    @staticmethod
    def junta(l): return SI if not l or min(l) == SI else NI if max(l) == NI else PARTE      # varias vías para lo mismo: con una menos, a medias
    def _llega(s, k):
        if not s.hay(k): return NI
        l = [s.da(d['necesita']) if not con(d['necesita']) and N[k]['tipo'] in ('conducto', 'nervio') else SI if N[d['necesita']]['tipo'] not in COND + ('cavidad', 'órgano', 'segmento') or N[k]['tipo'] == 'vena' and not con(d['necesita']) else s.llega(d['necesita']) for d in pide(k).get('entrada', [])]
        return s.junta(l)
    def _sale(s, k):     # hacia fuera: hasta el corazón, o hasta el primer órgano
        if not s.hay(k): return NI
        return SI if not con(k) or N[k]['tipo'] == 'cavidad' else s.junta([s.sale(x) for x in sigue[k] if N[x]['aplica'] and (con(x) or N[x]['tipo'] in ('órgano', 'segmento'))])
    def papeles(s, k):
        r = {}
        for p, (l, _) in propios(k).items():
            f = {'riego': s.llega, 'nervio': s.llega, 'entrada': lambda x: s.llega(x) if con(x) else s.da(x), 'desagüe': s.sale, 'salida': s.sale, 'apoyo': lambda x: SI if s.hay(x) else NI}[p]
            r[p] = {d['necesita']: f(d['necesita']) for d in l}
        return r
    def _da(s, k):      # lo que una parte entrega a la siguiente: si una de sus salidas falla, las otras siguen igual
        if not s.hay(k): return NI
        r = {p: s.junta(list(x.values())) for p, x in s.papeles(k).items()}
        return min([v for p, v in r.items() if v == NI or p not in ('desagüe', 'salida')] or [SI])
    def _fun(s, k):
        if con(k): return s.llega(k)
        if not s.hay(k): return NI
        # manda el papel que peor esté: sin riego no hay función aunque el nervio llegue
        return min([s.junta(list(x.values())) for x in s.papeles(k).values()] or [SI])


def comprueba_orden():
    """La red de dependencias tampoco tiene círculos (llega / sale / funciona son tres puertos distintos)."""
    p = []
    for d in DEP:
        x, y = d['nodo'], d['necesita']; q = d['papel']
        p.append((('L' if con(x) else 'F') + x, ('S' if q in ('desagüe', 'salida') else 'P' if q == 'apoyo' else 'F' if not con(y) and (N[x]['tipo'] in ('conducto', 'nervio') or not con(x) and q == 'entrada') else 'L') + y))
        if not con(y) and q == 'entrada': p.append(('L' + y, 'P' + y))
    for k in N:
        p += [('F' + k, 'L' + d['necesita']) for q, (l, h) in propios(k).items() if h for d in l]
        if con(k): p.append(('F' + k, 'L' + k)); p += [('S' + k, 'S' + x) for x in sigue[k] if N[x]['aplica']]
        else: p += [('L' + k, 'L' + d['necesita']) for d in pide(k).get('entrada', [])]
    mal = [d for d in DEP if d['origen'] == 'documento' and not all(F[f]['url'] for f in d['fuentes']) or d['origen'] == 'documento' and not d['fuentes']]
    if mal: sys.exit(f'{len(mal)} dependencias sin fuente')
    c = ciclo(p)
    if c: sys.exit('CICLO en las dependencias: ' + ' -> '.join(c))


def cambios(a, b):
    r = []
    for k, v in N.items():
        if v['tipo'] in ('sistema', 'zona', 'abertura') or not v['aplica'] or not propios(k): continue
        x, y = a.fun(k), b.fun(k)
        if x != y: r.append((k, x, y))
    return r
def con_hijos(ks):
    s, c = set(), list(ks)
    while c:
        k = c.pop()
        if k not in s: s.add(k); c += hijos[k]
    return s
def quita(ks): f = con_hijos(ks); base = Red(lambda k: True); return base, Red(lambda k: k not in f), f
def antes(k):
    """lo que también falta, aguas arriba, para que a k le llegue algo"""
    r, c = [], [k]
    while c:
        for d in pide(c.pop()).get('entrada', []):
            y = d['necesita']
            if y not in r and y != k and N[y]['tipo'] in COND and not estado_modelo(y): r.append(y); c.append(y)
    return r
def pone(ks): f = set(ks); base = Red(estado_modelo); return base, Red(lambda k: k in f or estado_modelo(k)), f


def donde(k):
    s = SIT.get(k); 
    if not s: return 'sin recorrido leído'
    t = lambda l, n=3: ', '.join(es(x) for x in l[:n]) + (f' y {len(l) - n} más' if len(l) > n else '')
    if 'entre' in s:
        a, b = s['entre']; m = f'entre {es(a)} {s["desde_mm"]} y {es(b)} {s["hasta_mm"]} mm (' + (f'hueco de {s["hueco_mm"]} mm)' if s['hueco_mm'] > 3 else 'ahí ya se tocan, pero no hay pieza que haga ese recorrido)')
        if s['faltan_antes'] or s['faltan_despues']: m += '; en ese tramo también falta ' + t(s['faltan_antes'] + s['faltan_despues'])
    elif s['viene_de'] or s['va_a']: m = (f'sale de {t(s["viene_de"])}' if s['viene_de'] else f'viene de {t(s["documentado_antes"])}, que tampoco está' if s['documentado_antes'] else 'origen sin leer') + (f' y va a {t(s["va_a"])}' if s['va_a'] else f' y va a {t(s["documentado_despues"])}' if s['documentado_despues'] else '; destino sin leer')
    else: m = f'de {t(s["documentado_antes"]) or "origen sin leer"} a {t(s["documentado_despues"]) or "destino sin leer"} (ninguno tiene malla)'
    if s['pasa_por']: m += '; pasa por ' + ', '.join(es(p['nodo']) + (f' {p["centro_mm"]}' if p['centro_mm'] else '') for p in s['pasa_por'][:5])
    return m


def avisos():
    m = Red(estado_modelo); r = []
    piden = collections.defaultdict(list)
    for d in DEP:
        if not N[d['necesita']]['con_malla'] and d['origen'] == 'documento': piden[d['necesita']].append(d)
    ideal = Red(lambda k: True)
    for k, l in piden.items():
        caidos = {x for x, a, b in cambios(ideal, Red(lambda q, k=k: q != k)) if x != k}
        s = SIT.get(k, {}); g = 'pieza_por_separar' if toca(k) else 'falta'
        r.append(dict(clase=g, falta=k, es=es(k), tipo=N[k]['tipo'], piden=[dict(nodo=d['nodo'], papel=d['papel'], firmeza=d['firmeza'], porque=d['porque'], fuentes=[F[f]['url'] for f in dict.fromkeys(d['fuentes'] + d['fuentes_regla'])]) for d in l],
                      se_caen=len(caidos), con_malla_que_se_caen=sorted(x for x in caidos if N[x]['con_malla']), donde=donde(k), sitio=s))
    r.sort(key=lambda x: (x['clase'] != 'falta', -len(x['con_malla_que_se_caen']), -x['se_caen'], x['es'])); return m, r


def ficha(k):
    m = Red(estado_modelo); o = [f'{es(k).upper()}: con lo que hay en el modelo, {PAL[m.fun(k)]}']
    if not propios(k): return o[0].split(':')[0] + ': no hay ninguna dependencia leída todavía.'
    for p, x in m.papeles(k).items():
        for y, v in x.items():
            l, h = propios(k)[p]; d = next(d for d in l if d['necesita'] == y); q = 'está' if N[y]['con_malla'] else 'sin pieza propia, pero sus vecinas se tocan' if toca(y) else 'FALTA'
            if v < SI and q == 'está': q = 'está, pero su recorrido está cortado más allá' if v == NI else 'está, pero le llega solo una parte'
            o.append(f'  {p}{f" (el de {es(h)})" if h else ""}: {es(y)} · {q}' + (f'. Dónde va: {donde(y)}' if q == 'FALTA' else '')); u = [F[f]['url'] for f in dict.fromkeys(d['fuentes'] + d['fuentes_regla'])][:2]
            o.append(f'      porque {d["porque"]} [{", ".join(u) or "nombre de la pieza"}]')
    return '\n'.join(o)


def cuenta_cambios(tit, a, b, f, mejora):
    c = [x for x in cambios(a, b) if x[0] not in f]; o = [tit]; g = collections.defaultdict(list)
    for k, x, y in c: g[(y, N[k]['tipo'])].append(k)
    for (y, t), l in sorted(g.items(), key=lambda q: (q[0][0] if not mejora else -q[0][0], q[0][1])): o.append(f'  {PAL[y]} · {t} ({len(l)}): ' + ', '.join(es(k) for k in l[:14]) + (f' y {len(l) - 14} más' if len(l) > 14 else ''))
    # lo que ya recibe la pieza nueva pero sigue parado por otra cosa
    w = []
    for k in (N if mejora else ()):
        if con(k) or not N[k]['con_malla'] or b.fun(k) != NI or not propios(k): continue
        x, y = a.papeles(k), b.papeles(k); g = [p for p in y if max(y[p].values()) > max(x[p].values())]
        if g: w.append(f'{es(k)} (ya tiene {", ".join(g)}; le falta {", ".join(es(i) for p, q in y.items() if max(q.values()) == NI for i in q)})')
    if w: o.append(f'  Ya les llega, pero les falta otra cosa ({len(w)}): ' + '; '.join(w[:12]) + (f' y {len(w) - 12} más' if len(w) > 12 else ''))
    if not c and not w: o.append('  Ninguna parte con malla empieza a funcionar: ' + ('lo que sigue después también falta.' if mejora else 'nada depende de ella, según lo leído.'))
    return '\n'.join(o)


def main(a):
    comprueba_orden()
    if '--prueba' in a: return prueba()
    if a:
        from busca import Buscador
        q = ' '.join(x for x in a if not x.startswith('--')); k = q if q in N else Buscador().parecidos(q, 1, 'izquierdo')[0][1]
        if a[0] == '--quita': x, y, f = quita([k]); print(cuenta_cambios(f'SI SE QUITA {es(k).upper()}, en un cuerpo completo:', x, y, f, False))
        elif a[0] == '--pon': 
            x, y, f = pone([k]); u = antes(k); print(f'{es(k)}: {donde(k)}\n' + cuenta_cambios(f'SI SE CONSTRUYE {es(k).upper()}, en este modelo:', x, y, f, True))
            if u: x, y, f = pone([k] + u); print(f'  Sola no basta: antes también falta ' + ', '.join(es(i) for i in u) + '.\n' + cuenta_cambios('SI SE CONSTRUYE CON TODO ESO:', x, y, f, True))
        else: print(ficha(k))
        return
    m, r = avisos(); guarda('avisos', r); T = [k for k, v in N.items() if v['con_malla'] and not con(k) and propios(k) and v['aplica']]; c = collections.Counter(m.fun(k) for k in T)
    pa = collections.Counter(p for k in T for p, q in m.papeles(k).items() if max(q.values()) == NI)
    fl = [x for x in r if x['clase'] == 'falta']; o = ['# Avisos: qué no puede funcionar y por qué', '', 'Lo escribe `guiones/avisa.py`. Cada aviso sale de una dependencia documentada; las fuentes de cada una están en `datos/avisos.jsonl`.', 'Coordenadas en milímetros: x = izquierda del cuerpo, y = arriba, z = delante.', '',
        f'De {len(T)} partes con malla que tienen alguna dependencia leída: **{c[2]} tienen todo**, {c[1]} lo tienen a medias y **{c[0]} no podrían funcionar** en el modelo tal como está.', f'Las provocan {len(fl)} partes que faltan. Otras {len(r) - len(fl)} no tienen pieza propia, pero sus vecinas se tocan y no cortan el paso.',
        'Por qué no podrían (una parte puede tener varios motivos): ' + ', '.join(f'{n} sin {p}' for p, n in pa.most_common()) + '.', '']
    for t, ti in (('nervio', 'Nervios que faltan'), ('arteria', 'Arterias que faltan'), ('vena', 'Venas que faltan'), ('conducto', 'Conductos que faltan'), (None, 'Órganos y otras partes que faltan')):
        l = [x for x in fl if (x['tipo'] == t if t else x['tipo'] not in COND)]; g = collections.OrderedDict()
        for x in l: g.setdefault(x['es'].replace('izquierda', 'derecha').replace('izquierdo', 'derecho'), []).append(x)
        if not l: continue
        o += [f'## {ti} ({len(g)})', '', '| Falta | Lado | Se resienten | Quién la pide | Dónde va |', '|---|---|---|---|---|']
        for xs in g.values():
            x = max(xs, key=lambda x: N[x['falta']]['lado'] == 'izquierdo'); z = {N[y['falta']]['lado'] for y in xs}
            p = list(dict.fromkeys(f'{es(d["nodo"])} ({d["papel"]})' for d in x['piden'])); o.append(f'| {x["es"]} | {"los dos" if len(z) == 2 else z.pop() or "-"} | {len(x["con_malla_que_se_caen"])} con malla | {", ".join(p[:3])}{f" y {len(p) - 3} más" if len(p) > 3 else ""} | {x["donde"]} |')
        o.append('')
    s = sorted({x['es'] for x in r if x['clase'] != 'falta'}); o += ['## Sin pieza propia, pero sin corte', '', ', '.join(s) + '.', '']
    sd = collections.Counter(N[k]['tipo'] for k, v in N.items() if v['con_malla'] and v['piezas'] and not propios(k) and v['tipo'] in ('músculo', 'órgano', 'segmento')); o += ['## Lo que no se puede avisar todavía', '', 'Partes con malla de las que no se ha leído ninguna dependencia, así que su silencio no quiere decir que estén bien: ' + ', '.join(f'{n} de clase {t}' for t, n in sd.items()) + '.']
    (G / 'AVISOS.md').write_text('\n'.join(o) + '\n', encoding='utf8'); print(f'{len(T)} partes con malla y dependencias: {c[2]} bien, {c[1]} a medias, {c[0]} no. Faltan {len(fl)}; sin pieza propia pero sin corte {len(r) - len(fl)}')
    print('\n'.join(f'  FALTA {x["es"]}: {len(x["con_malla_que_se_caen"])} se resienten' for x in fl[:8]))


def prueba():
    """(qué se quita, qué tiene que caer del todo, qué tiene que quedar a medias, qué no puede cambiar)"""
    P = [('trachea', ['left-lung', 'right-lung', 'bronchiole'], [], ['left-soleus']), ('left-main-bronchus', ['left-lung'], [], ['right-lung']), ('left-renal-artery', ['left-kidney', 'left-ureter'], [], ['right-kidney', 'liver']), ('left-renal-vein', ['left-kidney'], [], ['right-kidney']), ('left-ureter', ['left-kidney'], [], ['right-kidney']),
         ('left-sciatic-nerve', ['left-soleus', 'left-tibialis-anterior', 'left-tibial-nerve'], [], ['right-soleus', 'left-gluteus-maximus', 'left-sartorius']), ('abdominal-aorta', ['left-kidney', 'right-kidney', 'spleen'], [], ['left-deltoid']),
         ('hepatic-artery-proper', [], ['liver'], ['left-kidney']), ('trachea', ['left-main-bronchus', 'right-main-bronchus-proper'], [], ['stomach', 'left-kidney']), ('left-internal-carotid-artery', [], ['brain'], ['left-soleus']), ('left-tibial-nerve', ['left-soleus'], ['left-biceps-femoris'], ['left-tibialis-anterior']), ('left-ulna', [], ['left-brachialis'], ['right-brachialis'])]
    ok = n = 0
    for q, no, me, ig in P:
        a, b, _ = quita([q])
        for l, x in ((no, NI), (me, PARTE), (ig, SI)):
            for k in l: n += 1; v = b.fun(k); ok += v == x; (v != x) and print(f'MAL: sin {es(q)}, {es(k)} {PAL[v]} y debería ser: {PAL[x]}')
    x = [k for k in N if Red(lambda q: True).fun(k) != SI]; n += 1; ok += not x; x and print('MAL: en un cuerpo completo no funcionan', x[:5])
    print(f'{ok} de {n} comprobaciones bien'); sys.exit(ok != n)


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf8'); main(sys.argv[1:])
