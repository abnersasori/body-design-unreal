# Construye el grafo: datos/nodos.jsonl, aristas.jsonl, vecindad.jsonl, cierres.jsonl y fuentes.jsonl
# Entra: Fuente/piezas.json (nombres), datos/medidas.jsonl y toques.jsonl (mide.py), doc/*.jsonl (lo leído).
# Ejecutar con Python 3.11 (scipy). Falla si el resultado tiene un ciclo.
import json, re, sys, collections
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parent))
from grafo import ciclo, D, G, guarda, lee

P = json.load(open(G.parent / 'Fuente/piezas.json', encoding='utf8'))
MED = lee('medidas'); TOQ = lee('toques')
AVISOS = []

# ---------- 1. Nombres ----------
# Correcciones: el nombre de la pieza no coincide con su sitio medido, o el nombre es ambiguo. No se toca Fuente/.
RENOMBRA = {
    170: 'Right flexor pollicis brevis', 171: 'Left flexor pollicis brevis', 395: 'Left middle pharyngeal constrictor', 405: 'Right middle pharyngeal constrictor',
    1420: 'Left fibular vein', 905: 'Right anterior segmental artery of kidney', 908: 'Right anterior segmental artery of kidney',
    1046: 'Left set of dorsal digital arteries of hand', 1061: 'Right set of dorsal digital arteries of hand',
    873: 'Celiac trunk', 901: 'Celiac trunk',
    2230: 'Right common carotid artery', 2236: 'Left common carotid artery', 2231: 'Right external carotid artery', 2237: 'Left external carotid artery',
    2232: 'Right internal jugular vein', 2238: 'Left internal jugular vein', 2233: 'Right vagus nerve', 2239: 'Left vagus nerve',
    2234: 'Right hypoglossal nerve', 2240: 'Left hypoglossal nerve', 2235: 'Right facial vein', 2241: 'Left facial vein',
    2242: 'Upper lobe of right lung', 2243: 'Middle lobe of right lung', 2244: 'Lower lobe of right lung', 2245: 'Upper lobe of left lung', 2246: 'Lower lobe of left lung'}
LADO_MAL = [170, 171, 395, 405, 1420]
ALIAS = {  # sinónimos de la misma parte
    'celiac artery': 'celiac trunk', 'liver': 'liver', 'larynx': 'larynx', 'oesophagus': 'esophagus',
    'internal carotid': 'internal carotid artery', 'urinary bladder': 'urinary bladder', 'bladder': 'urinary bladder', 'thoracic diaphragm': 'diaphragm',
    'diaphragm muscle': 'diaphragm', 'intervertebral disk': 'intervertebral disk of twelfth thoracic vertebra',
    'right main bronchus': 'right main bronchus proper', 'heart': 'heart', 'brain': 'brain', 'aortic hiatus of diaphragm': 'aortic hiatus',
    'esophageal hiatus of diaphragm': 'esophageal hiatus', 'caval opening of diaphragm': 'caval opening', 'first cervical vertebra': 'atlas', 'second cervical vertebra': 'axis',
    'caecum': 'cecum', 'oesophagus and stomach': 'esophagus', 'coccygeal bone': 'coccyx', 'inferior thyroid artery trunk': 'inferior thyroid artery'}
for z in ('left', 'right'):
    ALIAS |= {f'anterior descending branch of {z} coronary artery': f'anterior interventricular branch of {z} coronary artery', f'{z} peroneal vein': f'{z} fibular vein',
              f'{z} peroneal artery': f'{z} fibular artery', f'{z} profunda femoris artery': f'{z} deep femoral artery', f'{z} posterior interventricular artery': f'posterior interventricular branch of {z} coronary artery'}
ALIAS['anterior interventricular artery'] = 'anterior interventricular branch of left coronary artery'


def clave(n):
    k = re.sub(r'\s+', ' ', n.strip().lower()); k = re.sub(r'^the ', '', k)
    k = re.sub(r'^trunk of (?!inferior terminal)', '', k)   # "tronco de X" y X son la misma parte
    return ALIAS.get(k, k)


nodos = {}      # clave -> nodo
def nodo(n, tipo=None, **x):
    k = clave(n)
    if k not in nodos:
        m = re.search(r'\b(left|right)\b', k)
        nodos[k] = dict(id=re.sub(r'[^a-z0-9]+', '-', k).strip('-'), en=n, es=None, alias=[], tipo=tipo, lado={'left': 'izquierdo', 'right': 'derecho'}.get(m and m[1]),
                        sistema=None, piezas=[], fragmentos=[], medidas_publicadas=[], sin_dato=[])
    v = nodos[k]
    if n.lower() != v['en'].lower() and n not in v['alias']: v['alias'].append(n)
    if tipo and not v['tipo']: v['tipo'] = tipo
    v.update(x); return k


# Piezas sin lado en el nombre que en realidad son una pareja izquierda/derecha: se separan por su posición medida
por = collections.defaultdict(list)
for p in P: por[clave(RENOMBRA.get(p[1], p[3]))].append(p[1])
cen = np.array([m['centro_mm'] for m in MED])
pareja = {}
for k, v in por.items():
    if re.search(r'\b(left|right)\b', k) or len(v) < 2: continue
    a = sorted((i for i in v if cen[i][0] > 0), key=lambda i: tuple(cen[i][[1, 0]])); b = sorted((i for i in v if cen[i][0] <= 0), key=lambda i: tuple(cen[i][[1, 0]] * [1, -1]))
    if a and b and min(abs(cen[i][0]) for i in v) > 60 or len(a) == len(b) and all(abs(cen[i][0] + cen[j][0]) < 9 and abs(cen[i][1] - cen[j][1]) < 9 for i, j in zip(a, b)):
        for i in a: pareja[i] = 'left'
        for i in b: pareja[i] = 'right'


def tipo_de(s, e):
    e = e.lower(); r = lambda x: re.search(x, e)
    if s in ('musculo',): return 'órgano' if r('raphe') else 'músculo'
    if s == 'hueso':
        if r('eyeball|choroid|cornea|iris|lens|sclera|vitreous|lacrimal gland'): return 'órgano'
        return 'articulación' if r('disk') else 'cartílago' if r('cartilage') else 'hueso'
    if s in ('arteria', 'vena') or r(r'\bartery\b|palmar arch|plantar arch$'):
        return 'segmento' if r('hepatovenous') else 'vena' if s == 'vena' else 'arteria'
    if s == 'nervio': return 'nervio' if r(r'nerve|ganglion|chiasm') else 'cavidad' if r('ventricle|aqueduct|central canal') else 'segmento'
    if s == 'union': return 'cartílago' if r('cartilage|trochlea') else 'ligamento'
    if s == 'fascia': return 'músculo' if r('tensor') else 'ligamento'
    if r('coronary sinus'): return 'vena'
    if r('bronch|trachea|duct|canaliculus|lacrimal lake|lacrimal sac|ureter$|urethra|biliary tree'): return 'conducto'
    if r('cavity of|foramen|anterior chamber'): return 'cavidad'
    if r('optic tract'): return 'nervio'
    if r('lobe|jejunum|ileum|taenia|parenchyma|wall of|cusp|leaflet'): return 'segmento'
    return 'arteria' if r('pulmonary trunk') else 'piel' if r('^skin') else 'órgano'


def sistema_de(s, e, sis):
    e = e.lower(); r = lambda x: re.search(x, e)
    if s == 'arteria' or r('pulmonary trunk|palmar arch|plantar arch$|carotid artery'): return 'arterial'
    if r('hepatovenous|caudate lobe of liver'): return 'digestivo'
    if s == 'vena' or r('jugular|facial vein|coronary sinus'): return 'venoso'
    if r('cusp of|leaflet of|atrium|wall of ventricle|cavity of (left|right) ventricle|papillary muscle'): return 'corazón'
    if s == 'nervio' or r('vagus|hypoglossal|lamina terminalis|interventricular foramen|optic tract|telencephalon'):
        return 'nervioso periférico' if r('nerve|ganglion|retina') else 'nervioso central'
    if s == 'musculo' or s == 'fascia': return 'muscular'
    if r('lung|bronch|trachea|epiglott|conus elasticus|laryn|cricoid|thyroid cart|arytenoid|corniculate|cuneiform cart|vocal|hyo|nasal cart|alar cart'): return 'respiratorio'
    if r('kidney|ureter|urinary|urethra'): return 'urinario'
    if r('testis|epididymis|deferent|seminal|prostate|penis'): return 'reproductor'
    if r('adrenal|pituitary|pineal'): return 'endocrino'
    if r('thymus|spleen'): return 'linfático'
    if r('eye|lacrimal|choroid|cornea|iris|lens|sclera|vitreous|corona ciliaris|tarsal plate|tendinous ring|external ear|check ligament|trochlea|levator palp'): return 'sentidos'
    if s == 'hueso': return 'esquelético'
    if s == 'union' or r('raphe|linea alba'): return 'muscular'
    return 'tegumentario' if r('skin') else 'digestivo'


for p in P:
    i = p[1]; n = RENOMBRA.get(i, p[3]); t = tipo_de(p[0], n); si = sistema_de(p[0], n, p[4])
    if i in pareja:
        base = nodo(n, t, sistema=si); nl = f'{pareja[i].capitalize()} {n[0].lower() + n[1:]}'; k = nodo(nl, t, sistema=si)
        nodos[base]['_par'] = True; nodos[k]['_de'] = base
        nodos[k]['es'] = p[2] + (' (lado izquierdo)' if pareja[i] == 'left' else ' (lado derecho)'); nodos[base]['es'] = nodos[base]['es'] or p[2]
    else:
        k = nodo(n, t, sistema=si)
        if i not in RENOMBRA or p[0] == 'reconstruido': nodos[k]['es'] = nodos[k]['es'] or re.sub(r' \((tramo|inicio)[^)]*\)', '', p[2])
        elif i in LADO_MAL: nodos[k]['es'] = re.sub('izquierd|derech', lambda m: 'derech' if m[0] == 'izquierd' else 'izquierd', p[2])
    nodos[k]['piezas'].append(i)
for z, q in (('left', 'izquierda'), ('right', 'derecha')):
    k = clave(f'{z} common carotid artery'); nodos[k]['es'] = f'Arteria carótida común {q}'

# ---------- 2. Aristas ----------
ar = {}
def arista(a, b, tipo, origen, fuentes=(), **x):
    if a == b: return
    c = (a, b, tipo); e = ar.setdefault(c, dict(de=a, a=b, tipo=tipo, origen=[], fuentes=[], detalle=[]))
    if origen not in e['origen']: e['origen'].append(origen)
    e['fuentes'] += [f for f in fuentes if f not in e['fuentes']]
    if x.get('detalle') and x['detalle'] not in e['detalle']: e['detalle'].append(x['detalle'])


CONDUCTOS = ('arteria', 'vena', 'conducto', 'nervio')
for k in list(nodos):
    if nodos[k].get('_de'): arista(nodos[k].pop('_de'), k, 'contiene', 'posición')
    nodos[k].pop('_par', None)
# lo que el propio nombre dice: "parte de", "cabeza de", "rama de", "afluente de"
for k in list(nodos):
    v = nodos[k]; s = v['sistema']
    m = re.match(r'^(.+? (?:part|head)) of (.+)$', k)
    if m and v['tipo'] in ('músculo', 'arteria', 'vena', 'segmento', 'órgano') and not re.search('jejunum|ileum|perineum', k):
        arista(nodo(m[2][0].upper() + m[2][1:], v['tipo'], sistema=s), k, 'contiene', 'nombre'); continue
    m = re.match(r'^(.*?\bbranch(?:es)?|branch) of (.+?)(?: to .+)?$', k)
    if m and s in ('arterial', 'venoso') and v['tipo'] in ('arteria', 'vena'):
        arista(nodo(m[2][0].upper() + m[2][1:], v['tipo'], sistema=s), k, 'continua_en', 'nombre'); continue
    m = re.match(r'^(.*?tributary) of (.+)$', k)
    if m: arista(k, nodo(m[2][0].upper() + m[2][1:], v['tipo'], sistema=s), 'continua_en', 'nombre')

# contenedores que las piezas no traen
def grupo(n, es, sis, patron, tipo='órgano'):
    k = nodo(n, tipo, sistema=sis); nodos[k]['es'] = nodos[k]['es'] or es
    for q in list(nodos):
        if q != k and re.search(patron, q) and nodos[q]['piezas']: arista(k, q, 'contiene', 'nombre')
    return k
for z, q in (('left', 'izquierdo'), ('right', 'derecho')): grupo(f'{z.capitalize()} lung', f'Pulmón {q}', 'respiratorio', rf'lobe of {z} lung$')
for z, q in (('left', 'izquierdo'), ('right', 'derecho')): grupo(f'{z.capitalize()} eyeball', f'Globo ocular {q}', 'sentidos', rf'(anterior chamber of {z} eyeball|{z} (choroid|cornea|iris|lens|sclera|vitreous body|corona ciliaris|retina))$')
grupo('Liver', 'Hígado', 'digestivo', r'^hepatovenous segment|^caudate lobe of liver$')
grupo('Larynx', 'Laringe', 'respiratorio', r'cricoid cart|thyroid cartilage|arytenoid cart|corniculate cart|cuneiform cart|^epiglottis|vocal ligament|conus elasticus|cricothyroid lig')
mio = grupo('Myocardium', 'Músculo del corazón', 'corazón', r'^wall of|papillary muscle', 'segmento')
cora = grupo('Heart', 'Corazón', 'corazón', r'^cavity of (left|right) (atrium|ventricle)|(cusp|leaflet) of'); arista(cora, mio, 'contiene', 'nombre')
grupo('Brain', 'Encéfalo', 'nervioso central', r'^(?!.*(left|right) (midbrain|pons|medulla|cerebellum|hypothal|mammil|tuber|interped|optic|peduncle|orbital|choroid)).*(gyrus|lobe$|lobule|insula|white matter|corpus callosum|^midbrain|^pons|medulla obl|cerebellum|thalamus$|hippocampus|amygdala|putamen|pallidus|caudate nucleus|internal capsule|colliculus|pituitary|pineal|fornix|ventricle$|aqueduct|commissure|habenula|geniculate body|mammillary|tuber cin)')
for q in [c for c in ar if c[0] == clave('Brain') and (nodos[c[1]]['sistema'] != 'nervioso central')]: del ar[q]
for n, es, si, pat in (('Small intestine', 'Intestino delgado', 'digestivo', r'^duodenum$|part of (jejunum|ileum)$'), ('Large intestine', 'Intestino grueso', 'digestivo', r'^(ascending|transverse|descending) colon$|^rectum$|^appendix$'),
                       ('Vertebral column', 'Columna vertebral', 'esquelético', r'vertebra$|^atlas$|^axis$|^sacrum$|intervertebral disk'), ('Skull', 'Cráneo', 'esquelético', r'(frontal|occipital|parietal|temporal|sphenoid|zygomatic|nasal|lacrimal|palatine) bone$|ethmoid|vomer|maxilla$|mandible|nasal concha'),
                       ('Thoracic cage', 'Caja torácica', 'esquelético', r' rib$|costal cartilage$|sternum|manubrium|xiphoid')): grupo(n, es, si, pat)
SISTEMAS = {'esquelético': 'Esqueleto', 'muscular': 'Músculos', 'arterial': 'Arterias', 'venoso': 'Venas', 'corazón': 'Corazón y cavidades', 'nervioso central': 'Encéfalo y médula',
            'nervioso periférico': 'Nervios', 'respiratorio': 'Vía aérea y pulmones', 'digestivo': 'Aparato digestivo', 'urinario': 'Vía urinaria', 'reproductor': 'Aparato reproductor',
            'endocrino': 'Glándulas', 'linfático': 'Sistema linfático', 'sentidos': 'Órganos de los sentidos', 'tegumentario': 'Piel', 'zonas': 'Zonas, espacios y aberturas'}

# ---------- 3. Documentación ----------
fuentes, docs = [], []
for f in sorted((G / 'doc').glob('*.jsonl')):
    for l in open(f, encoding='utf8'):
        if not l.strip(): continue
        d = json.loads(l); d['_tema'] = f.stem
        if 'en' in d: docs.append(d)
        else: fuentes.append(dict(id=f'{f.stem}:{d["fuente"]}', titulo=d.get('titulo'), autor_anio=d.get('autor_anio'), url=d.get('url'), licencia=d.get('licencia'), leido=d.get('leido')))
idf = {f['id'] for f in fuentes}
TIPOS = {'viscera': 'órgano', 'víscera': 'órgano', 'musculo': 'músculo', 'organo': 'órgano', 'bronquio': 'conducto', 'nervio': 'nervio', 'abertura': 'abertura', 'hueso': 'hueso', 'union': 'ligamento'}
SIS_DOC = {'arteria': 'arterial', 'vena': 'venoso', 'nervio': 'nervioso periférico', 'músculo': 'muscular', 'hueso': 'esquelético'}
FEM = r'^(arteria|vena|rama|glándula|pelvis|papila|unión|pirámide|corteza|médula|cadena|división|cabeza|porción|parte|válvula|aorta|carótida|raíz|carina|cisterna|trompa|vesícula|cápsula|arcada|cara|fascia|cintilla|corona|cuerda|muñeca|red)\b'


def lados(d):
    s = json.dumps({k: v for k, v in d.items() if k[0] != '_'}, ensure_ascii=False)
    return ['left', 'right'] if '~' in d['en'] else [None]


def pon(x, z): return x.replace('~', z) if z else x


def sis_nombre(e):
    r = lambda x: re.search(x, e.lower())
    if r('renal (cortex|medulla|pyramid|papilla|pelvis)|calyx|ureter|urethra|trigone|kidney'): return 'urinario'
    if r('testis|efferent|ejaculatory|epididym|ovar|uter(us|ine)|vagina|penis|spermatic'): return 'reproductor'
    if r('lymph|thoracic duct|cisterna chyli'): return 'linfático'
    if r('bronch|carina|laryn|trachea|lung|pleura'): return 'respiratorio'
    if r('bile|biliary|hepat|pancrea|cecum|colon|anal canal|anus|stomach|pharynx|duoden|rectum|esoph'): return 'digestivo'
    if r('lacrimal|orbit|nasal'): return 'sentidos'
    if r('spinal cord|nucle|cortex'): return 'nervioso central'
    return 'zonas'


ORG = r'^((left|right) )?(thyroid gland|parotid gland|pharynx|laryngopharynx|ovary|uterus|uterine tube|vagina|falx cerebri|falx cerebelli|dura mater|pericardium|fibrous pericardium|greater omentum|lesser omentum|palatine tonsil|soft palate|eyeball|cecum|sigmoid colon|cochlea|cisterna chyli|olfactory bulb)$'
MUS = r'^((left|right) )?(masseter|temporalis|buccinator|lateral pterygoid|medial pterygoid|bulbospongiosus|ischiocavernosus|corrugator supercilii|cremaster|internal oblique|transversus abdominis|occipitofrontalis|orbicularis oculi|orbicularis oris|procerus|pyramidalis|stapedius|tensor tympani|styloglossus|subcostalis|zygomaticus|articularis genus|rectus abdominis|quadratus lumborum|palmaris brevis|extensor digitorum brevis|set of dorsal interossei of (left|right) foot)( muscle)?$'
def tipo_nombre(e):
    e = e.lower(); r = lambda x: re.search(x, e)
    if r(ORG): return 'órgano'
    if r(MUS): return 'músculo'
    if r(r'^anal canal$'): return 'conducto'
    if r(r'^spinal cord$|cauda equina'): return 'segmento'
    if r(r'ansa cervicalis|lumbosacral trunk'): return 'nervio'
    if r(r'root of zyg|sheath|^groove|^wall|lateral wall|^between|^opening|region|sphincter|compartment'): return 'zona' if not r('sphincter') else 'músculo'
    if r(r'\barter(y|ies)\b|(costocervical|thyrocervical|celiac) trunk$') and not r(r'^(wall|groove|sulcus) '): return 'arteria'
    if r(r'\bveins?\b|vena cava|sagittal sinus|(transverse|sigmoid|cavernous|petrosal|straight|sphenoparietal) sinus$'): return 'vena'
    if r(r'\bnerves?\b|plexus|sympathetic|ganglion|\b(ventral|dorsal|spinal|anterior|posterior) (root|ramus)|\b(superior|middle|inferior) trunk of|(lateral|medial|posterior) cord of|chorda tympani'): return 'nervio'
    if r('duct$|calyx$|bronch(us|i|iole)$|ureter|urethra|renal pelvis|lymphatic trunk|canaliculus|ductules|rete testis'): return 'conducto'
    if r('foramen|foramina|canal$|hiatus|orifice|opening|fissure|ring$|tunnel|meatus|porta hepatis|hilum'): return 'abertura'
    if r(r'muscle$|\b(longus|brevis|major|minor|maximus|medius|minimus|teres|quadratus|internus|externus|transversus|rectus) ?\w*$') and not r('muscles$'): return 'músculo'
    return 'zona'


# Sitios que hay a cada lado: si la línea es de un lado, el sitio también
PARES = r'^(greater sciatic foramen|lesser sciatic foramen|obturator canal|obturator foramen|carotid canal|jugular foramen|hypoglossal canal|superior orbital fissure|optic canal|inguinal canal|superficial inguinal ring|deep inguinal ring|foramen ovale|foramen rotundum|foramen spinosum|foramen lacerum|stylomastoid foramen|internal acoustic meatus|facial canal|adductor canal|adductor hiatus|pudendal canal|infraorbital foramen|saphenous opening|renal sinus|carotid sheath|femoral sheath|popliteal fossa|cubital fossa|axilla|hilum of lung|ischial spine|deltopectoral groove|parotid gland|ovary|uterine tube|quadrangular space|femoral triangle|carotid triangle|inferior nasal meatus|eyeball|masseter|temporalis|lateral pterygoid|cremaster|greater omentumx)$'
BASURA = r'^(and|or|ascending|descending|temporal|part of brain|with|articular branch)$'
def variantes(q, z):
    """nombre citado, con el lado de la línea -> nombres concretos"""
    q = re.sub(r'\s+', ' ', q.strip(' ,;.')); 
    if not q or re.match(BASURA, q, re.I): return []
    if '~' in q: return [q.replace('~', x) for x in ([z] if z else ['left', 'right'])]
    k = clave(q)
    if re.search(r'\b(left|right)\b', k): return [q]
    h = [x for x in ([z] if z else ['left', 'right']) if clave(f'{x} {k}') in nodos or re.match(PARES, k)]
    if h and (z or k not in nodos): return [f'{x} {q[0].lower() + q[1:]}' for x in h]
    return [q]


# Un paso puede venir como frase ("por detrás de X", "entre X e Y"): se enlaza con las partes que nombra y se guarda la frase
def lugar(t, z):
    k = clave(t)
    if k in nodos: return [(k, None)]
    if tipo_nombre(t) == 'abertura': return [(nodo(t, 'abertura'), None)]
    if re.search('urogenital diaphragm|extensor digitorum brevis|cricothyroid joint', k): return [(nodo(t, 'zona'), None)]   # se llaman casi igual que otra parte
    x, h = ' ' + re.sub(r'[^a-z0-9/-]+', ' ', k) + ' ', []
    for q in CONOCIDOS:
        if f' {q} ' in x:
            c = q if q in nodos else clave(f'{z} {q}') if z else None
            if c in nodos: h.append((c, t)); x = x.replace(f' {q} ', ' | ')
    return h or [(nodo(t, tipo_nombre(t)), None)]


def ref(n, uso, como=None):
    """nombre citado en la documentación -> clave del nodo (lo crea sin malla si no existe)"""
    k = clave(n)
    if uso in ('sale_de', 'acaba_en') and re.fullmatch('(left|right) (ventricle|atrium)', k): k = f'cavity of {k}'
    if uso in ('irriga', 'inerva'):
        if re.fullmatch('(left|right) atrium', k): k = f'wall of {k}'
        elif re.fullmatch('(left|right) ventricle|interventricular septum', k): k = 'wall of ventricle'
        elif k == 'heart' or k == 'heart wall': k = 'myocardium'
    if uso == 'drena' and k in ('left ventricle', 'right ventricle', 'heart wall'): k = 'wall of ventricle'
    return nodo(n, tipo_nombre(n)) if k not in nodos and k == clave(n) else k


def lado_de(n): m = re.search(r'\b(left|right)\b', n.lower()); return m and m[1]


vecindad, uniones, cierres = [], [], []
lineas = []
for d in docs:
    for z in lados(d): lineas.append((d, z, pon(d['en'], z)))
VACIO = lambda d: not any(d.get(c) for c in ('sale_de', 'pasa_por', 'da', 'acaba_en', 'irriga', 'drena', 'inerva', 'se_origina_en', 'se_inserta_en', 'inervado_por', 'fragmentos'))
lineas = [l for l in lineas if clave(l[2]) in nodos or not VACIO(l[0])]
for d, z, n in lineas:       # primero todos los nodos con línea propia, para que las citas los encuentren
    n = re.sub(r'^(left|right)\b', lambda m: m[0].capitalize(), n)
    t = TIPOS.get(d.get('tipo'), d.get('tipo')); k = clave(n); nuevo = k not in nodos
    if nuevo and t in (None, 'órgano', 'zona', 'conducto', 'segmento', 'abertura'):
        q = tipo_nombre(n); t = q if q != 'zona' else t or 'zona'
    k = nodo(n, t); v = nodos[k]
    if nuevo: v['sistema'] = SIS_DOC.get(t) or sis_nombre(n)
    if d.get('es') and (not v['es'] or v['es'] == v['en'] or re.search(r'\b(left|right|of)\b', v['es'], re.I)):
        e = re.sub(r'\s*\(?\b(izquierd|derech)[oa]\b\)?', '', d['es'].replace('~', '')).strip() if z or v['lado'] else d['es']
        if v['lado']: e += ' ' + v['lado'][:-1] + ('a' if re.match(FEM, e, re.I) else 'o')
        v['es'] = e[0].upper() + e[1:]
    v['fragmentos'] += [dict(texto=pon(f['texto'], '').strip() if '~' in f['texto'] else f['texto'], fuente=f'{d["_tema"]}:{f["fuente"]}') for f in d.get('fragmentos', [])]
    for m in d.get('medidas', []):
        l = str(m.get('lado') or '').lower()
        if v['lado'] and (('izq' in l and 'der' not in l and v['lado'] != 'izquierdo') or ('der' in l and 'izq' not in l and v['lado'] != 'derecho')): continue
        v['medidas_publicadas'].append({**{a: b for a, b in m.items() if b is not None and a != 'fuente'}, 'fuente': f'{d["_tema"]}:{m["fuente"]}'})
    v['sin_dato'] += [s for s in d.get('sin_dato', []) if s not in v['sin_dato']]

CONOCIDOS = {q for k, v in nodos.items() if len(k) > 4 and v['tipo'] not in ('sistema',) for q in (k, re.sub(r'^(left|right) ', '', k)) if q not in ('muscle', 'nerve', 'heart', 'brain')}
CONOCIDOS = sorted(CONOCIDOS, key=lambda q: -len(q))
sale = collections.defaultdict(set)
for d, z, n in lineas:
    for q in d.get('sale_de', []): sale[clave(n)] |= {ref(w, 'sale_de') for w in variantes(q, lado_de(n))} if clave(n) in nodos else set()


def flujo(a, b, fs, det=None):
    ta, tb = nodos[a]['tipo'], nodos[b]['tipo']
    if a in ('cavity of left ventricle', 'cavity of right ventricle') or b in ('cavity of left atrium', 'cavity of right atrium'): t = 'continua_en'
    elif tb == 'vena' and ta not in CONDUCTOS + ('cavidad',): t = 'drena_a'
    elif ta == 'arteria' and tb not in CONDUCTOS: t = 'irriga_a'
    elif ta == 'nervio' and tb not in CONDUCTOS: t = 'inerva_a'
    else: t = 'continua_en'
    arista(a, b, t, 'documento', fs, detalle=det)


for d, z, n in lineas:
    k = clave(n); T = nodos[k]['tipo']
    fs = list(dict.fromkeys(f'{d["_tema"]}:{f["fuente"]}' for f in d.get('fragmentos', [])))
    def R(c):
        for q in d.get(c) or []:
            yield from variantes(q, lado_de(n))
    if k == 'left lung' or k == 'right lung': continue
    for q in R('sale_de'): flujo(ref(q, 'sale_de'), k, fs)
    for q in R('da'):
        b = ref(q, 'da')
        if k == 'urinary bladder': arista(k, b, 'contiene', 'documento', fs)
        else: flujo(k, b, fs)
    for q in R('acaba_en'):
        b = ref(q, 'acaba_en')
        # dos arterias que se juntan por la punta: unión sin sentido propio, fuera del grafo dirigido
        if T == 'arteria' and nodos[b]['tipo'] == 'arteria' and sale[b] and k not in sale[b]: uniones.append(dict(a=k, b=b, tipo='anastomosis', fuentes=fs))
        elif T == 'arteria' and re.search('ligament', b): arista(k, b, 'continua_en', 'documento', fs)
        else: flujo(k, b, fs)
    for q in R('irriga'): arista(k, ref(q, 'irriga'), 'irriga_a', 'documento', fs)
    for q in R('inerva'): arista(k, ref(q, 'inerva'), 'inerva_a', 'documento', fs)
    if T in ('vena', 'conducto'):
        for q in R('drena'):
            ps = [w for w in re.split(r', (?:and )?| and ', q) if clave(w) in nodos or clave(w) in ('left ventricle', 'right ventricle')]
            for w in ps or [q]:
                c = ref(w[0].upper() + w[1:], 'drena')
                if nodos[c]['tipo'] not in CONDUCTOS: arista(c, k, 'drena_a', 'documento', fs)
    for c, x in (('se_origina_en', 'origen'), ('se_inserta_en', 'inserción')):
        for q in R(c): arista(k, ref(q, c), 'se_inserta_en', 'documento', fs, detalle=x)
    for q in R('inervado_por'): arista(ref(q, 'inervado_por'), k, 'inerva_a', 'documento', fs)
    for q in R('irrigado_por'): arista(ref(q, 'irrigado_por'), k, 'irriga_a', 'documento', fs)
    for o, q in enumerate(R('pasa_por')):
        for b, det in lugar(q, lado_de(n)):
            if b == k: continue
            if (T == 'órgano' and b.endswith('of ' + k)): arista(k, b, 'contiene', 'documento', fs)
            elif nodos[b]['tipo'] in CONDUCTOS + ('cavidad',): vecindad.append(dict(a=k, b=b, tipo='pasa_junto_a', detalle=det or q, fuentes=fs))
            else: arista(k, b, 'pasa_por', 'documento', fs, detalle=det)

# Sitios cuyo nombre dice de qué son ("hilio del riñón izquierdo"): cuelgan de esa parte
for k in list(nodos):
    v = nodos[k]
    if v['sistema'] is None: v['sistema'] = SIS_DOC.get(v['tipo']) or sis_nombre(k)
    if v['piezas']: continue
    m = re.match(r'^(.+?) of (.+)$', k)
    if m and v['tipo'] in ('zona', 'abertura', 'segmento', 'órgano') and clave(m[2]) in nodos and not re.match('body|skin|muscles', k): arista(clave(m[2]), k, 'contiene', 'nombre')
for k in ('aortic hiatus', 'esophageal hiatus', 'caval opening'):
    if k in nodos: arista('diaphragm', k, 'contiene', 'nombre')

# Círculos reales del cuerpo: se cortan en un punto declarado y la arista se guarda en cierres.jsonl
CORTES = [('cavity of left atrium', 'cavity of left ventricle', 'La sangre da la vuelta entera. Se corta en la válvula mitral: el recorrido empieza en el ventrículo izquierdo y acaba en la aurícula izquierda.'),
          ('liver', 'left hepatic duct', 'La bilis va al duodeno y vuelve al hígado por la vena porta. Se corta a la salida del hígado.'),
          ('liver', 'right hepatic duct', 'Igual que el conducto hepático izquierdo.'),
          ('cystic duct', 'gallbladder', 'La bilis entra y sale por el mismo conducto. Se deja solo la salida.'),
          ('prostate', 'prostatic part of urethra', 'La uretra atraviesa la próstata y a la vez recoge su líquido. Se deja el paso.')]
for a, b, por_que in CORTES:
    if a in nodos and b in nodos:
        q = [ar.pop(c) for c in list(ar) if c[:2] == (a, b)]
        cierres.append(dict(de=a, a=b, tipo='continua_en', motivo=por_que, fuentes=q[0]['fuentes'] if q else []))
if 'cavity of right atrium' in nodos: arista('cavity of right atrium', 'cavity of right ventricle', 'continua_en', 'nombre', detalle='por la válvula tricúspide')

# Un paso ("pasa por") que cierre un círculo es solo vecindad: baja a vecindad.jsonl y queda contado
while True:
    c = ciclo([(e['de'], e['a']) for e in ar.values()])
    if not c: break
    pares = list(zip(c, c[1:])); b = [(x, y, 'pasa_por') for x, y in pares if (x, y, 'pasa_por') in ar]
    if not b:
        print('CICLO SIN RESOLVER:'); [print('  ', x, '->', y, [(e['tipo'], e['origen'], e['fuentes']) for q, e in ar.items() if q[:2] == (x, y)]) for x, y in pares]; sys.exit(1)
    e = ar.pop(b[0]); vecindad.append(dict(a=e['de'], b=e['a'], tipo='pasa_por_cierra_ciclo', detalle=' '.join(e['detalle']) or None, fuentes=e['fuentes']))

# Cada nodo cuelga de algo: si nadie lo contiene, de su sistema
raiz = nodo('Human body', 'sistema', sistema='cuerpo'); nodos[raiz]['es'] = 'Cuerpo humano'
con = {b for a, b, t in ar if t == 'contiene'}
for k in list(nodos):
    if k == raiz or k in con: continue
    s = nodos[k]['sistema']; g = 'sistema ' + s
    if g not in nodos: nodo(g, 'sistema', sistema=s); nodos[g]['es'] = SISTEMAS[s]; arista(raiz, g, 'contiene', 'sistema')
    arista(g, k, 'contiene', 'sistema')

# ---------- 4. Posición ----------
MU = np.load(D / 'muestras.npy', mmap_mode='r'); INI = np.load(D / 'muestras_ini.npy')
hijos = collections.defaultdict(list); sig = collections.defaultdict(list); ant = collections.defaultdict(list)
for a, b, t in ar:
    if t == 'contiene': hijos[a].append(b)
    if t in ('continua_en', 'drena_a'): sig[a].append(b); ant[b].append(a)
def piezas(k):
    s = set(nodos[k]['piezas']); [s.update(piezas(h)) for h in hijos[k]]; return s
PZ = {k: sorted(piezas(k)) for k in nodos}
nube = {}
def puntos(k):
    if k not in nube:
        q = np.concatenate([MU[INI[i]:INI[i + 1]] for i in PZ[k]]).astype('f8') * 1000; nube[k] = (q, cKDTree(q))
    return nube[k]
# las distancias y calibres ya calculados se guardan mientras no se vuelvan a medir las mallas
SELLO = str((D / 'muestras.npy').stat().st_mtime_ns); CF = D / 'cache.json'; CACHE = json.load(open(CF, encoding='utf8')) if CF.exists() else {}
if CACHE.get('sello') != SELLO: CACHE = {'sello': SELLO}
def guardado(c, f):
    if c not in CACHE: CACHE[c] = f()
    return CACHE[c]
def separa(a, b): return guardado(f'd2 {PZ[a]} {PZ[b]}', lambda: separa_(a, b))
def separa_(a, b):
    (p, t), (q, u) = puntos(a), puntos(b)
    if len(p) > len(q): d, w, x, y = separa_(b, a); return d, w, y, x
    d, w = u.query(p, workers=4); z = int(d.argmin()); return round(float(d[z]), 1), None, p[z].round(1).tolist(), q[w[z]].round(1).tolist()

# nivel vertebral por la altura de los discos (medido en este cuerpo)
VT = [('C3', 'third cervical'), ('C4', 'fourth cervical'), ('C5', 'fifth cervical'), ('C6', 'sixth cervical'), ('C7', 'seventh cervical')] + \
     [(f'T{i + 1}', f'{o} thoracic') for i, o in enumerate('first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth'.split())] + [(f'L{i + 1}', f'{o} lumbar') for i, o in enumerate('first second third fourth fifth'.split())]
disco = [(s, cen[nodos[f'intervertebral disk of {n} vertebra']['piezas'][0]][1]) for s, n in VT]
assert all(a[1] > b[1] for a, b in zip(disco, disco[1:])), disco
techo = cen[nodos['intervertebral disk of axis']['piezas'][0]][1]
def nivel(p):
    if abs(p[0]) > 160 or p[1] > techo or p[1] < disco[-1][1]: return None
    return next(s for s, y in disco if p[1] >= y)

def seccion(i):
    """diámetro por fuera de un tubo: ancho menor de sus cortes. En cada estación el corte se pone perpendicular al tubo."""
    p = np.asarray(MU[INI[i]:INI[i + 1]], 'f8') * 1000; t = cKDTree(p); rng = np.random.default_rng(0); r = []
    for c in p[rng.choice(len(p), min(len(p), 60), False)]:
        d0 = max(MED[i]['calibre_mm'], 1.5) * 2.5; q = p[t.query_ball_point(c, d0)]
        if len(q) < 30: continue
        m = q.mean(0); e = np.linalg.svd(q - m, full_matrices=False)[2]
        if np.ptp((q - m) @ e[0]) < 1.3 * np.ptp((q - m) @ e[1]): continue      # no es un tramo de tubo: bifurcación o punta
        g = q[np.abs((q - m) @ e[0]) < 1]
        if len(g) < 8: continue
        g = (g - g.mean(0)) @ e[1:].T; a = np.linspace(0, np.pi, 18, False); w = np.ptp(g @ np.array([np.cos(a), np.sin(a)]), axis=0); r.append((w.min() * w.max()) ** .5)
    return round(float(np.median(r)), 2) if len(r) >= 8 else None

vec = collections.defaultdict(list)
for t in TOQ: vec[t['a']].append((t['mm'], -t['muestras_a_2mm'], t['b'])); vec[t['b']].append((t['mm'], -t['muestras_a_2mm'], t['a']))
de_pieza = {i: k for k, v in nodos.items() for i in v['piezas']}
for k, v in nodos.items():
    z = PZ[k]; v['con_malla'] = bool(z); v['posicion'] = 'medida' if z else None
    if not z or v['tipo'] == 'sistema': v['posicion'] = v['posicion'] and 'medida';
    if not z: continue
    M = [MED[i] for i in z]; A = np.array([m['area_cm2'] for m in M]); lo = np.min([m['min_mm'] for m in M], 0); hi = np.max([m['max_mm'] for m in M], 0)
    g = dict(centro_mm=(np.array([m['centro_mm'] for m in M]) * A[:, None] / A.sum()).sum(0).round(1).tolist(), min_mm=lo.tolist(), max_mm=hi.tolist(), tamano_mm=(hi - lo).round(1).tolist(),
             area_cm2=round(float(A.sum()), 2), volumen_cm3=round(sum(m['volumen_cm3'] for m in M), 3), n_piezas=len(z))
    if len(v['piezas']) and len(z) < 40:
        L = max(M, key=lambda m: m['volumen_cm3']); g['extremos_mm'] = L['extremos_mm']
        if v['tipo'] in CONDUCTOS and L['largo_tubo_mm'] and L['largo_tubo_mm'] > 3 * L['calibre_mm']: g['calibre_por_volumen_mm'] = L['calibre_mm']; x = guardado(f's {L["pieza"]}', lambda: seccion(L['pieza']))
        if x and 'calibre_por_volumen_mm' in g:
            g['calibre_exterior_mm'] = x
            if .75 < x / L['calibre_mm'] < 1.33: g['largo_tubo_mm'] = L['largo_tubo_mm']   # solo si es un tubo macizo y sin ramas
        n = [nivel([g['centro_mm'][0], y]) for y in (hi[1], g['centro_mm'][1], lo[1])]
        if any(n): g['nivel_vertebral'] = dict(arriba=n[0], centro=n[1], abajo=n[2])
        w = {}
        for i in z:
            for mm, c, j in vec[i]:
                q = de_pieza[j]
                if j not in z and (q not in w or (mm, c) < w[q]): w[q] = (mm, c)
        v['vecinos'] = [dict(nodo=q, mm=m, contacto=-c) for q, (m, c) in sorted(w.items(), key=lambda x: (round(x[1][0]), x[1][1]))[:10]]
    v['malla'] = g

# continuidad: cuánto se separan de verdad las mallas de dos partes que la documentación pone seguidas
for (a, b, t), e in ar.items():
    if t in ('continua_en', 'drena_a', 'irriga_a', 'se_inserta_en') and PZ[a] and PZ[b] and max(len(PZ[a]), len(PZ[b])) < 40:
        d, _, p, q = separa(a, b); e['separacion_mm'] = d
        if d > 3: e['puntos_mm'] = [p, q]
# parte sin malla dentro de una cadena: queda acotada entre lo de antes y lo de después que sí tiene malla
def busca(k, g):
    vis, cola = {k}, collections.deque((x, 1) for x in g[k])
    while cola:
        x, n = cola.popleft()
        if x in vis: continue
        vis.add(x)
        if PZ[x] and len(PZ[x]) < 40: return x
        if n < 6: cola.extend((y, n + 1) for y in g[x])
for k, v in nodos.items():
    if v['con_malla'] or v['tipo'] in ('sistema', 'zona'): continue
    a, b = busca(k, ant), busca(k, sig)
    if a and b and a != b:
        d, _, p, q = separa(a, b); v['posicion'] = 'acotada'; v['acotada'] = dict(viene_de=a, va_a=b, hueco_mm=d, desde_mm=p, hasta_mm=q)

# piezas que ocupan el mismo sitio: misma caja y mismo volumen
dup = []
for t in TOQ:
    a, b = MED[t['a']], MED[t['b']]
    if t['mm'] < 1 and np.abs(np.array(a['min_mm']) - b['min_mm']).max() < 2 and np.abs(np.array(a['max_mm']) - b['max_mm']).max() < 2 and 0.8 < (a['volumen_cm3'] + 1e-4) / (b['volumen_cm3'] + 1e-4) < 1.25:
        dup.append(dict(piezas=[t['a'], t['b']], nombres=[P[t['a']][3], P[t['b']][3]]))

# ---------- 5. Salida ----------
COL = json.load(open(G / 'doc/coloquial.json', encoding='utf8'))
for k, v in nodos.items():
    c = COL.get(k) or COL.get(re.sub(r'\b(left|right) ', '', k))
    if c and v['tipo'] != 'sistema': v['coloquial'] = c
TR = json.load(open(G / 'doc/nombres_es.json', encoding='utf8')) if (G / 'doc/nombres_es.json').exists() else {}
for v in nodos.values():
    e = re.sub(r'\b(left|right)\b', '~', v['en'], flags=re.I); e = e[0].upper() + e[1:]
    if e in TR:
        q = 'izquierd' if v['lado'] == 'izquierdo' else 'derech'
        v['es'] = TR[e].replace('{o}', q + 'o').replace('{a}', q + 'a')
ide = {}
for k, v in nodos.items():
    while v['id'] in ide: v['id'] += '-2'
    ide[v['id']] = k; v['es'] = v['es'] or v['en']
I = {k: v['id'] for k, v in nodos.items()}
for v in nodos.values():
    v['aplica'] = not re.search(r'ovar|uter(us|ine)|vagin|female|broad ligament', v['en'], re.I)   # el modelo es de un varón
    for w in v.get('vecinos', []): w['nodo'] = I[w['nodo']]
    if 'acotada' in v: v['acotada']['viene_de'] = I[v['acotada']['viene_de']]; v['acotada']['va_a'] = I[v['acotada']['va_a']]
    v['piezas'] = [dict(pieza=i, archivo=P[i][0] + '.glb', nombre=P[i][3]) for i in v['piezas']]
for l in (vecindad, uniones):
    for e in l: e['a'], e['b'] = I[e['a']], I[e['b']]
AR = [{**e, 'de': I[e['de']], 'a': I[e['a']]} for e in ar.values()]
for e in cierres: e['de'], e['a'] = I[e['de']], I[e['a']]
c = ciclo([(e['de'], e['a']) for e in AR]); assert not c, c
usadas = [f for v in nodos.values() for f in v['fragmentos'] + v['medidas_publicadas']]; malas = {f['fuente'] for f in usadas} - idf; assert not malas, malas
assert sorted(p['pieza'] for v in nodos.values() for p in v['piezas']) == list(range(len(P))), 'alguna pieza se perdió o se repitió'
json.dump(CACHE, open(CF, 'w', encoding='utf8')); guarda('nodos', nodos.values()); guarda('aristas', AR); guarda('vecindad', vecindad + uniones); guarda('cierres', cierres); guarda('fuentes', fuentes)
guarda('calidad', [dict(tipo='lado_del_nombre_no_coincide', pieza=i, nombre=P[i][3], centro_mm=MED[i]['centro_mm'], usado_como=RENOMBRA[i]) for i in LADO_MAL] + [dict(tipo='misma_malla_repetida', **d) for d in dup])
print('nodos', len(nodos), 'con malla', sum(v['con_malla'] for v in nodos.values()), '| aristas', len(AR), dict(collections.Counter(e['tipo'] for e in AR)))
print('vecindad', dict(collections.Counter(e['tipo'] for e in vecindad + uniones)), '| cierres', len(cierres), '| fuentes', len(fuentes), '| repetidas', len(dup))
