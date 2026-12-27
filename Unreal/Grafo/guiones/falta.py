# Recorre el grafo y saca lo que falta: datos/falta.jsonl (todo) y FALTA.md (para leer). Python 3.13.
import collections
from grafo import lee, guarda, G
N = {v['id']: v for v in lee('nodos')}; A = lee('aristas'); F = {f['id']: f for f in lee('fuentes')}; Q = lee('calidad'); L = []
FLUJO = ('continua_en', 'drena_a'); COND = ('arteria', 'vena', 'conducto', 'nervio'); sale = collections.defaultdict(list); entra = collections.defaultdict(list)
for e in A: sale[e['de']].append(e); entra[e['a']].append(e)
def rodeo(a, b):
    """¿se llega de a a b pasando por otra parte que sí tiene malla? Entonces el hueco directo no es un corte."""
    cola, vis = [(e['a'], 1) for e in sale[a] if e['tipo'] in FLUJO and e['a'] != b], set()
    while cola:
        k, n = cola.pop(0)
        if k == b: return True
        if k in vis or n > 5: continue
        vis.add(k)
        if N[k]['con_malla']: cola += [(e['a'], n + 1) for e in sale[k] if e['tipo'] in FLUJO]
    return False
def pon(clase, v, **x): L.append(dict(clase=clase, nodo=v['id'], es=v['es'], tipo=v['tipo'], sistema=v['sistema'], **x))
# importancia: cuántas partes dependen de ella siguiendo el flujo, el riego o la inervación
def peso(k):
    vis, cola = {k}, [k]
    while cola and len(vis) < 400:
        for e in sale[cola.pop()]:   # solo se sigue por ramas de su misma clase
            if e['tipo'] in ('continua_en', 'irriga_a', 'inerva_a', 'contiene') and e['a'] not in vis:
                vis.add(e['a']); cola += [e['a']] * (N[e['a']]['tipo'] == N[k]['tipo'] and N[k]['tipo'] != 'vena')
    return len(vis) - 1
# una pareja izquierda/derecha se mira por lados, no junta
JUNTA = {k for k in N if not N[k]['piezas'] and any(e['tipo'] == 'contiene' and e['origen'] == ['posición'] for e in sale[k])}
PARTE = COND + ('órgano', 'músculo', 'segmento', 'cavidad', 'hueso', 'cartílago', 'ligamento', 'articulación')
for v in N.values():
    if not v['aplica']: continue
    fs = sorted({F[f['fuente']]['url'] for f in v['fragmentos']} | {F[f]['url'] for e in entra[v['id']] + sale[v['id']] for f in e['fuentes']})[:3]
    if not v['con_malla'] and v['tipo'] in PARTE and v['fragmentos'] + entra[v['id']]:
        if v['id'].startswith(('body', 'human')): continue
        q = v.get('acotada'); pon('sin_malla', v, peso=peso(v['id']), propia=bool(v['fragmentos']), acotada=q, medidas=len(v['medidas_publicadas']), fuentes=fs)
    if not v['con_malla'] and not v.get('acotada') and v['tipo'] not in ('sistema', 'zona'): pon('sin_posicion', v)
    if v['con_malla'] and v['tipo'] in COND and v['piezas'] and not [e for e in entra[v['id']] if e['de'] in JUNTA and [x for x in entra[e['de']] if x['tipo'] in FLUJO]] and not [e for e in entra[v['id']] if e['tipo'] in FLUJO] and v['sistema'] != 'corazón':
        if v['tipo'] == 'vena' and [e for e in sale[v['id']] if e['tipo'] in FLUJO]: continue
        pon('sin_origen', v)
    if v['con_malla'] and v['malla'].get('calibre_exterior_mm'):
        # se compara con todas las medidas publicadas sanas de esa parte; solo avisa si no cuadra con ninguna, y enseña la más cercana
        c = v['malla']['calibre_exterior_mm']; h = []
        for m in v['medidas_publicadas']:
            x = m.get('valor'); u = {'mm': 1, 'cm': 10}.get(m.get('unidad'))
            if isinstance(x, (int, float)) and x > 0 and u and 'diámetro' in m['que'].lower() and 'umano' in str(m.get('especie')) and 'aneurisma' not in str(m): h.append((max(c / x / u, x * u / c), x * u, m))
        if h:
            r, x, m = min(h, key=lambda h: h[0])
            if r > 1.6: pon('calibre_no_cuadra', v, malla_mm=c, publicado_mm=round(x, 2), que=m['que'], como=m.get('como'), fuentes=[F[m['fuente']]['url']])
for e in A:
    a, b, d = N[e['de']], N[e['a']], e.get('separacion_mm', 0)
    if {a['id'], b['id']} & JUNTA: continue
    if e['tipo'] in FLUJO and d > 3 and not rodeo(e['de'], e['a']): pon('conducto_cortado', b if a['tipo'] not in COND else a, de=a['es'], a=b['es'], ids=[a['id'], b['id']], separacion_mm=d, puntos_mm=e['puntos_mm'], fuentes=[F[f]['url'] for f in e['fuentes']][:2])
    if e['tipo'] == 'se_inserta_en' and d > 10: pon('musculo_lejos_del_hueso', a, a=b['es'], extremo=' / '.join(e['detalle']), separacion_mm=d, fuentes=[F[f]['url'] for f in e['fuentes']][:2])
# una rama lejísimos de su tronco no es un corte: la pieza está mal nombrada o mal puesta
for x in L:
    if x['clase'] == 'conducto_cortado' and x['separacion_mm'] > 200: x['clase'] = 'pieza_fuera_de_sitio'
L += [dict(clase=q['tipo'], **{k: v for k, v in q.items() if k != 'tipo'}) for q in Q]
guarda('falta', L); C = collections.Counter(x['clase'] for x in L)
def par(l, k=lambda x: x['es']):
    """junta izquierda y derecha en un renglón"""
    r = collections.OrderedDict()
    for x in l: r.setdefault(k(x).replace('izquierda', 'derecha').replace('izquierdo', 'derecho'), []).append(x)
    return r
def lados(l): z = {N[x['nodo']]['lado'] for x in l}; return 'los dos' if len(z) == 2 else (z.pop() or '-')
sinl = lambda t: t.replace(' izquierda', '').replace(' izquierdo', '').replace(' derecha', '').replace(' derecho', '')
o = ['# Lo que falta', '', 'Lo escribe `guiones/falta.py` a partir del grafo. La lista completa, con ids y coordenadas, está en `datos/falta.jsonl`.', 'Coordenadas en milímetros: x = izquierda del cuerpo, y = arriba, z = delante. El modelo es de un varón: no se cuentan las partes solo femeninas.', '',
     '| Qué | Cuántos |', '|---|---|'] + [f'| {t} | {C[k]} |' for k, t in (('sin_malla', 'Partes nombradas en la documentación, sin malla'), ('sin_posicion', 'Partes sin posición de ningún tipo'), ('conducto_cortado', 'Conductos cortados (más de 3 mm entre dos partes seguidas)'), ('sin_origen', 'Conductos con malla sin saber de dónde salen'), ('pieza_fuera_de_sitio', 'Uniones con la pieza a más de 20 cm de su tronco'), ('calibre_no_cuadra', 'Calibres que no cuadran con lo publicado'), ('musculo_lejos_del_hueso', 'Inserciones a más de 1 cm del hueso'), ('lado_del_nombre_no_coincide', 'Piezas con el lado cambiado en el nombre'), ('misma_malla_repetida', 'Parejas de piezas que ocupan el mismo sitio'))]
s = [x for x in L if x['clase'] == 'sin_malla']
o += ['', '## 1. Conductos que faltan y ya están acotados', '', 'Tienen malla por delante y por detrás: se sabe entre qué dos puntos van.', '', '| Parte | Lado | Entre | Hueco | Punto de salida (mm) | Punto de llegada (mm) |', '|---|---|---|---|---|---|']
g = par(sorted((x for x in s if x['acotada'] and x['tipo'] in COND), key=lambda x: (-x['acotada']['hueco_mm'], x['es'])))
for l in g.values():
    q = l[0]['acotada']; o.append(f'| {sinl(l[0]["es"])} | {lados(l)} | {N[q["viene_de"]]["es"]} → {N[q["va_a"]]["es"]} | {q["hueco_mm"]} mm | {q["desde_mm"]} | {q["hasta_mm"]} |')
for t, ti in (('arteria', 'Arterias'), ('vena', 'Venas'), ('nervio', 'Nervios'), ('conducto', 'Conductos'), ('órgano', 'Órganos'), ('segmento', 'Segmentos'), ('músculo', 'Músculos')):
    l = [x for x in s if x['tipo'] == t and not (x['acotada'] and t in COND)]; g = sorted(par(l).values(), key=lambda l: (-l[0]['propia'], -max(x['peso'] for x in l), l[0]['es']))
    if g: o += ['', f'## {ti} sin malla ({len(g)})', '', 'Por orden: primero las que tienen recorrido leído y más partes dependen de ellas.', '', '; '.join(f'{"**" if l[0]["propia"] else ""}{sinl(l[0]["es"])}{"**" if l[0]["propia"] else ""} ({lados(l)}{", " + str(max(x["peso"] for x in l)) + " dependen" if max(x["peso"] for x in l) else ""})' for l in g) + '.']
def tabla(clase, tit, nota, cab, fila, orden):
    l = sorted((x for x in L if x['clase'] == clase), key=orden); g = par(l, lambda x: x['es'] + str(x.get('de', '')) + str(x.get('a', ''))); 
    if l: o.extend(['', f'## {tit}', '', nota, '', '| ' + ' | '.join(cab) + ' |', '|' + '---|' * len(cab)] + ['| ' + ' | '.join(str(c) for c in fila(x)) + ' |' for x in g.values()])
tabla('pieza_fuera_de_sitio', 'Piezas que no pueden ser lo que dice su nombre', 'Están a más de 20 cm del vaso con el que deberían unirse. O la pieza está mal nombrada, o la fuente habla de otra parte que se llama igual.', ['Pieza', 'De', 'Distancia', 'Lado'], lambda l: (sinl(l[0]['a']), sinl(l[0]['de']), f'{l[0]["separacion_mm"]} mm', lados(l)), lambda x: -x['separacion_mm'])
tabla('conducto_cortado', 'Conductos cortados', 'La documentación (o el nombre) los pone seguidos y las mallas no se tocan.', ['De', 'A', 'Corte', 'Lado', 'Puntos (mm)'], lambda l: (sinl(l[0]['de']), sinl(l[0]['a']), f'{l[0]["separacion_mm"]} mm', lados(l), l[0]['puntos_mm']), lambda x: -x['separacion_mm'])
tabla('calibre_no_cuadra', 'Calibres que no cuadran', 'El de la malla es por fuera, mediana de unos 60 cortes perpendiculares al tubo; el publicado suele ser de la luz o de un punto. Salen los que se apartan más de 1,6 veces de todas las medidas publicadas que se leyeron; se enseña la más cercana.', ['Parte', 'Malla', 'Publicado', 'Cómo se midió', 'Fuente'], lambda l: (sinl(l[0]['es']), f'{l[0]["malla_mm"]} mm', f'{l[0]["publicado_mm"]} mm', l[0]['como'] or '-', l[0]['fuentes'][0]), lambda x: x['es'])
tabla('musculo_lejos_del_hueso', 'Inserciones lejos del hueso', 'La fuente dice que el músculo se agarra ahí y la malla queda a más de 1 cm. Muchas son tendones que faltan.', ['Músculo', 'Hueso', 'Extremo', 'Distancia', 'Lado'], lambda l: (sinl(l[0]['es']), sinl(l[0]['a']), l[0]['extremo'], f'{l[0]["separacion_mm"]} mm', lados(l)), lambda x: -x['separacion_mm'])
o += ['', '## Conductos con malla sin origen conocido', '', '; '.join(sorted({f'{sinl(l[0]["es"])} ({lados(l)})' for l in par([x for x in L if x['clase'] == 'sin_origen']).values()})) + '.', '', '## Nombres y piezas repetidas', '']
o += [f'- Pieza {q["pieza"]}, «{q["nombre"]}»: está en el lado contrario (x = {q["centro_mm"][0]} mm). En el grafo se usa como «{q["usado_como"]}».' for q in Q if 'pieza' in q]
o += [f'- Piezas {q["piezas"][0]} y {q["piezas"][1]}: misma malla ({" / ".join(dict.fromkeys(q["nombres"]))}).' for q in Q if 'piezas' in q]
(G / 'FALTA.md').write_text('\n'.join(o) + '\n', encoding='utf8'); print(dict(C))
