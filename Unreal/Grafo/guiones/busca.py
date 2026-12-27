# Buscador por significado sobre el grafo. Python 3.13, sin internet y sin ventanas.
#   python busca.py "¿dónde va la arteria renal izquierda?"
#   python busca.py "¿qué falta entre el hilio del riñón y la vejiga?"
#   python busca.py --lista "tubo que lleva la orina"      solo las partes que más se parecen
import heapq, json, re, sys, unicodedata, collections
import numpy as np
from grafo import lee, D
from modelo import Modelo
llano = lambda t: ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if not unicodedata.combining(c))
VACIAS = set('lleva mueve parte grande tubo de del la el los las un una y e o a al en que por para donde va esta sale viene desde hasta entre cual es son como se con su sus lado queda pasa llega hay falta recorrido camino cuerpo humano the of'.split())
def pal(t): return {re.sub('(es|s|a|o)$', '', w) if len(w) > 4 else w for w in re.findall(r'[a-z0-9]+', llano(t))} - VACIAS
DICE = {'continua_en': 'sigue en', 'irriga_a': 'irriga', 'drena_a': 'drena en', 'inerva_a': 'inerva', 'pasa_por': 'pasa por', 'se_inserta_en': 'se inserta en', 'contiene': 'contiene'}
REV = {'continua_en': 'viene de', 'irriga_a': 'recibe sangre de', 'drena_a': 'recoge de', 'inerva_a': 'lo inerva', 'pasa_por': 'por aquí pasa', 'se_inserta_en': 'aquí se inserta', 'contiene': 'es parte de'}


CLASE = {'arteri': 'arteria', 'ven': 'vena', 'nervi': 'nervio', 'hues': 'hueso', 'muscul': 'músculo', 'conduct': 'conducto', 'tub': 'conducto', 'bronqui': 'conducto', 'glandul': 'órgano', 'organ': 'órgano'}
# "arteria que riega X", "nervio que mueve X", "vena que recoge de X": se contesta siguiendo las flechas
QUIEN = r'\b(arteria|vena|nervio|músculo|musculo)s?\b(?: \w+){0,3}? (?:que |)(riega|irriga|alimenta|inerva|mueve|controla|recoge|drena)n? (.+)$'


class Buscador:
    def __init__(s):
        s.N = {v['id']: v for v in lee('nodos')}; s.A = lee('aristas'); s.F = {f['id']: f for f in lee('fuentes')}
        s.T = json.load(open(D / 'textos.json', encoding='utf8')); s.V = np.load(D / 'vectores.npy').astype('f4'); s.m = Modelo()
        s.gr = collections.Counter(e['de'] for e in s.A if e['tipo'] == 'contiene'); s.sale = collections.defaultdict(list); s.entra = collections.defaultdict(list)
        for e in s.A: s.sale[e['de']].append(e); s.entra[e['a']].append(e)
        n = collections.Counter(w for v in s.N.values() for w in pal(v['es']) | pal(v['en'])); s.raro = lambda w: 1 / (1 + np.log(1 + n.get(w, 0)))   # una palabra rara pesa más que una común
        sp = lambda t: re.sub(r'\([^)]*\)', '', t); s.frases = {k: [pal(c) for c in v['coloquial'].split(', ')] for k, v in s.N.items() if v.get('coloquial')}
        s.p = {k: (pal(v['es']) | pal(v['en']), pal(sp(v['es'])), pal(v['en']), pal(v.get('coloquial', ''))) for k, v in s.N.items()}

    def lado(s, q): m = re.search(r'\b(izquierd|derech)', llano(q)); return m and {'izquierd': 'izquierdo', 'derech': 'derecho'}[m[1]]

    def quien(s, q):
        m = re.search(QUIEN, q.lower().strip(' ?¿.!¡'))
        if not m or m[1][:4] == 'músc' or m[1][:4] == 'musc': return None
        x = re.sub(r'^(?:la sangre )?(?:a |al |del? |el |la |los |las )+', '', m[3]); f = s._nombres(x, 1, s.lado(q) or 'izquierdo'); k = f[0][1]
        t, g, c = {'arteria': ('irriga_a', s.entra, 'de'), 'nervio': ('inerva_a', s.entra, 'de'), 'vena': ('drena_a', s.sale, 'a')}[m[1]]; todo = [k] + [e['a'] for e in s.sale[k] if e['tipo'] == 'contiene']
        r = [e[c] for j in todo for e in g[j] if e['tipo'] == t and s.N[e[c]]['tipo'] == m[1]]
        # primero la más dedicada: la que reparte a menos partes distintas
        r = sorted(dict.fromkeys(r), key=lambda j: (len([e for e in (s.sale if t != 'drena_a' else s.entra)[j] if e['tipo'] == t]) + 3 * len([e for e in s.sale[j] if e['tipo'] == 'continua_en' and t != 'drena_a'])))
        return (k, r) if r else None

    def parecidos(s, q, n=8, otro=None):
        r, x = s._nombres(q, n, otro), s.quien(q)
        if x: r = ([(9 - i / 100, k, 'grafo') for i, k in enumerate(x[1])] + [y for y in r if y[1] not in x[1]])[:n]
        return r

    def _nombres(s, q, n=8, otro=None):
        """nodos por parecido: significado (coseno) más palabras en común con el nombre"""
        cl = next((CLASE[p] for p in (re.sub('(es|s|a|o)$', '', w) for w in re.findall(r'[a-z]+', llano(q))) if p in CLASE), None)
        z = s.lado(q); c = s.V @ s.m([q])[0]; LR = 'izquierd|derech|left|right'; w = {p for p in pal(q) if not re.match(LR, p)}; r = {}; pw = sum(map(s.raro, w)) or 1
        for k, que, i, _ in s.T:
            x = float(c[i]) * (1 if que == 'nombre' else .97 if que == 'descripcion' else .95)
            if x > r.get(k, (0,))[0]: r[k] = (x, que)
        sal = []
        for k, (x, que) in r.items():
            t, es, en, co = s.p[k]; es, en = ({p for p in y if not re.match(LR, p)} for y in (es, en))
            # el modelo flojea con palabras sueltas de anatomía: mandan las palabras del nombre, luego las del habla corriente, y el significado decide el resto
            y = .6 * x + (1.0 * sum(map(s.raro, w & t)) + .85 * sum(map(s.raro, (w & co) - t))) / pw + .45 * max(len(w & es) / max(len(es), 1), len(w & en) / max(len(en), 1))
            if w and w in s.frases.get(k, ()): y += .3
            if cl: y += .2 if s.N[k]['tipo'] == cl else -.25
            l = s.N[k]['lado']; y += .12 if z and l == z else -.3 if z and l and l != z else .02 if otro and l == otro else 0
            sal.append((y + (.04 if s.N[k]['con_malla'] else 0) - (.1 if s.N[k]['tipo'] == 'zona' else 0), k, que))
        return sorted(sal, reverse=True)[:n]

    def cadena(s, k):
        """hacia atrás por donde llega lo que lleva dentro, hasta el principio"""
        c, v = [], {k}
        while True:
            e = [e for e in s.entra[k] if e['tipo'] in ('continua_en',) and e['de'] not in v]
            if not e: return c[::-1]
            e = min(e, key=lambda e: ('documento' not in e['origen'], -len(s.N[e['de']]['piezas']), e['de'])); c.append(e); k = e['de']; v.add(k)

    def camino(s, a, b):
        """el camino más corto; seguir el flujo cuesta poco, ir a contracorriente o por parentesco cuesta más"""
        C = {'continua_en': (1, 2.5), 'drena_a': (1, 2.5), 'irriga_a': (1.5, 3), 'pasa_por': (2, 2), 'inerva_a': (2, 3), 'se_inserta_en': (3, 3), 'contiene': (2.5, 2.5)}
        d, cola, de = {a: 0}, [(0, a)], {}
        while cola:
            x, k = heapq.heappop(cola)
            if k == b: break
            if x > d[k]: continue
            for g, sentido in ((s.sale, 0), (s.entra, 1)):
                for e in g[k]:
                    j = e['a'] if not sentido else e['de']
                    if s.N[j]['tipo'] == 'sistema': continue
                    if e['tipo'] == 'contiene' and s.gr[e['de']] > 12: continue   # por el cráneo o la columna enteros no se ataja
                    y = x + C[e['tipo']][sentido] + (4 if s.N[j]['tipo'] == 'zona' else 3 if e['tipo'] == 'pasa_por' and 'abertura' not in (s.N[j]['tipo'], s.N[k]['tipo']) else 0)
                    if y < d.get(j, 1e9): d[j] = y; de[j] = (k, e, sentido); heapq.heappush(cola, (y, j))
        if b not in d: return None
        r = []
        while b != a: k, e, z = de[b]; r.append((k, e, z, b)); b = k
        return r[::-1]

    def estado(s, k):
        v = s.N[k]
        if v['tipo'] == 'zona' or v['tipo'] == 'abertura' and not v['con_malla']: return 'sitio con nombre, sin malla propia'
        if v['con_malla']: g = v['malla']; return f'con malla, centro {g["centro_mm"]} mm'
        if v['posicion'] == 'acotada': q = v['acotada']; return f'FALTA. Cae entre {s.N[q["viene_de"]]["es"]} y {s.N[q["va_a"]]["es"]}: de {q["desde_mm"]} a {q["hasta_mm"]} mm (hueco de {q["hueco_mm"]} mm)'
        return 'FALTA y sin posición'

    def citas(s, k, n=3): return [f'  · {f["texto"]}\n    [{s.F[f["fuente"]]["titulo"]}] {s.F[f["fuente"]]["url"]}' for f in s.N[k]['fragmentos'][:n]]

    def ficha(s, k):
        v = s.N[k]; o = [f'{v["es"].upper()}  ({v["tipo"]}, {v["sistema"]}; {v["en"]})', f'Dónde está: {s.estado(k)}']
        if v['con_malla']:
            g = v['malla']; 
            if g.get('nivel_vertebral'): z = g['nivel_vertebral']; o.append(f'Altura en este cuerpo: de {z["arriba"] or "fuera de la columna"} a {z["abajo"] or "fuera de la columna"}, centro en {z["centro"] or "-"}')
            if g.get('extremos_mm'): o.append(f'Extremos: {g["extremos_mm"][0]} y {g["extremos_mm"][1]} mm. Piezas: {", ".join(str(p["pieza"]) for p in v["piezas"])}')
            if g.get('calibre_exterior_mm'): o.append(f'Calibre medio por fuera: {g["calibre_exterior_mm"]} mm' + (f'; largo del tubo: {g["largo_tubo_mm"]} mm' if g.get('largo_tubo_mm') else ''))
            if v.get('vecinos'): o.append('Pegado a: ' + ', '.join(f'{s.N[w["nodo"]]["es"]} ({w["mm"]} mm)' for w in v['vecinos'][:6]))
        c = s.cadena(k)
        if c: o.append('Camino hasta aquí: ' + ' -> '.join([s.N[c[0]['de']]['es']] + [s.N[e['a']]['es'] for e in c]))
        for g, d, x in ((s.entra, REV, 'de'), (s.sale, DICE, 'a')):
            h = collections.defaultdict(list)
            for e in g[k]:
                if s.N[e[x]]['tipo'] != 'sistema': h[d[e['tipo']]].append(s.N[e[x]]['es'] + (f' [separados {e["separacion_mm"]} mm]' if e['tipo'] in ('continua_en', 'drena_a') and e.get('separacion_mm', 0) > 3 else ''))
            o += [f'{a[0].upper() + a[1:]}: {", ".join(b[:10])}{" y " + str(len(b) - 10) + " más" if len(b) > 10 else ""}' for a, b in h.items()]
        for m in v['medidas_publicadas'][:6]:
            r = str(m['valor']) if 'valor' in m else ''; r += f' ± {m["mas_menos"]}' if 'mas_menos' in m else ''; r += f' ({m.get("min", "?")} a {m.get("max", "?")})' if 'min' in m or 'max' in m else ''
            o.append(f'Publicado: {m["que"]} {r.strip()} {m.get("unidad", "")} · {m.get("especie")}, {m.get("como") or "método no indicado"} · {s.F[m["fuente"]]["url"]}')
        if v['fragmentos']: o += ['Lo que dice la documentación:'] + s.citas(k)
        elif v['sin_dato']: o.append('Documentación: ' + '; '.join(v['sin_dato'][:2]))
        else: o.append('Documentación: nada leído todavía sobre esta parte.')
        return '\n'.join(o)

    def tramo(s, a, b):
        c = s.camino(a, b)
        if not c: return f'No hay camino entre {s.N[a]["es"]} y {s.N[b]["es"]}.', []
        ks = [a] + [x[3] for x in c]; falta = [k for k in ks if not s.N[k]['con_malla'] and s.N[k]['tipo'] not in ('zona', 'abertura', 'sistema')]
        o = [f'DE {s.N[a]["es"].upper()} A {s.N[b]["es"].upper()}']; o.append(f'  {s.N[a]["es"]}: {s.estado(a)}')
        for k, e, z, j in c:
            h = f'  [separados {e["separacion_mm"]} mm]' if e.get('separacion_mm', 0) > 3 and e['tipo'] in ('continua_en', 'drena_a') else ''
            o.append(f'  -> {(REV if z else DICE)[e["tipo"]]} {s.N[j]["es"]}: {s.estado(j)}{h}')
        o.append('Falta por construir: ' + (', '.join(s.N[k]['es'] for k in falta) if falta else 'ninguna parte de este camino'))
        o.append('Lo que dice la documentación:'); [o.extend(s.citas(k, 1)) for k in ks]
        return '\n'.join(o), falta

    def responde(s, q):
        z = s.lado(q)
        t = q.lower().strip(' ?¿.!¡'); m = re.search(r'\bentre (.+?) y (.+)$', t) or re.search(r'\b(?:de|del|desde) (.+?) (?:a|al|hasta|hacia) (.+)$', t)
        if m and not re.search(r'a que|de que|de donde', llano(t)):
            f = [s.parecidos(x if s.lado(x) or not z else f'{x} {z}', 1, z or 'izquierdo') for x in m.groups()]; a, b = f[0][0][1], f[1][0][1]
            r = s.tramo(a, b)[0]
            if not z and 'izquierdo' in (s.N[a]['lado'], s.N[b]['lado']): r += '\n(La pregunta no dice lado: respondo por el izquierdo. Añade "derecho" para el otro.)'
            return r
        f = s.parecidos(q, 5); r = s.ficha(f[0][1])
        return r + '\nTambién se parecen: ' + ', '.join(s.N[k]['es'] for _, k, _ in f[1:])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8'); a = sys.argv[1:]
    if not a: raise SystemExit('Escribe la pregunta entre comillas.')
    B = Buscador()
    if a[0] == '--lista': [print(f'{x:.2f}  {B.N[k]["es"]}  [{k}]  {B.estado(k)}') for x, k, _ in B.parecidos(' '.join(a[1:]), 12)]
    else:
        for q in a: print(B.responde(q) + '\n')
