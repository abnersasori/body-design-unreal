# Lleva las valvas, las cuerdas y el papilar corregido al visor de la app.
#
# Lo que se calcula aqui y NO se dibuja a mano:
#  - El eje de bisagra de cada valva: sale de la propia malla. El borde libre es el lado donde se
#    clavan las cuerdas (cuerdas_*.json dice en que valva termina cada punta); el anillo es el opuesto.
#  - El peso de cada vertice: 0 en el anillo (no se mueve) y 1 en el borde libre (se mueve entero).
#  - Las cuerdas van con su valva, con peso 0 en el musculo papilar y 1 en la punta.
# El angulo de apertura si es una decision: 75 grados para la mitral y 70 para la tricuspide.
import numpy as np, json, base64, os, sys
A = os.path.dirname(os.path.abspath(__file__))
M = A + '/../malla/valvas/'
LIG = sys.argv[1] if len(sys.argv) > 1 else M      # las valvas aligeradas
SAL = '@BODY_DESIGN_ROOT@/visor/datos/valvulas.js'
EJ = json.load(open(A + '/ejes.json')); L = np.array(EJ['L'])          # eje largo del ventriculo

def lee(p):
    V, F = [], []
    for l in open(p):
        s = l.split()
        (V if s[0] == 'v' else F).append(s[1:4])
    return np.array(V, float), np.array(F, int) - 1

def normales(v, f):
    n = np.zeros_like(v); t = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for k in range(3): np.add.at(n, f[:, k], t)
    d = np.linalg.norm(n, axis=1, keepdims=True); return n / np.where(d < 1e-12, 1, d)

VAL = {1937: ('Valva anterior de la mitral', 'mitral'), 1947: ('Valva posterior de la mitral', 'mitral'),
       1938: ('Valva anterior de la tricúspide', 'tri'), 1948: ('Valva posterior de la tricúspide', 'tri'),
       1951: ('Valva septal de la tricúspide', 'tri')}
PUNTAS = {}
for n in ('mitral', 'tricuspide'):
    for c in json.load(open(M + 'cuerdas_%s.json' % n)):
        for p in c['puntas']: PUNTAS.setdefault(p[0], []).append(p[2:5])

piezas, V, F, W, G = [], [], [], [], []
def mete(v, f, w, nom, grupo, col):
    piezas.append(dict(nom=nom, g=grupo, col=col, st=sum(len(x) for x in F) * 3, n=len(f) * 3))
    F.append(f + sum(len(x) for x in V)); V.append(v); W.append(w)

EJES = {}
for i, (nom, fam) in VAL.items():
    v, f = lee(LIG + '%d.obj' % i)
    libre = np.array(PUNTAS[i]).mean(0)                     # donde se clavan las cuerdas
    c = v.mean(0); d = libre - c; d /= np.linalg.norm(d)
    t = v @ d; lo, hi = np.percentile(t, 2), np.percentile(t, 98)
    w = np.clip((t - lo) / (hi - lo), 0, 1)                 # 0 anillo, 1 borde libre
    eje = np.cross(d, L); eje /= np.linalg.norm(eje)        # bisagra: perpendicular al eje largo
    EJES[i] = dict(fam=fam, o=v[t.argmin()].tolist(), e=eje.tolist())
    mete(v, f, w, nom, i, '#c89a74')

# las cuerdas: peso 0 en el papilar, 1 en la punta, y van con su familia de valvas
for n, fam, nom in (('mitral', 'mitral', 'Cuerdas de la mitral'), ('tricuspide', 'tri', 'Cuerdas de la tricúspide')):
    v, f = lee(M + 'cuerdas_%s.obj' % n)
    P = np.array([p for c in json.load(open(M + 'cuerdas_%s.json' % n)) for p in [c['lineas'][0][0][0]]])
    d = np.linalg.norm(v[:, None, :] - P[None], axis=2).min(1)      # distancia al nacimiento mas cercano
    w = np.clip(d / np.percentile(d, 97), 0, 1)
    mete(v, f, w, nom, 'c_' + fam, '#e8dcc0')

v, f = lee(M + 'papilar_pm.obj')
mete(v, f, np.zeros(len(v)), 'Músculo papilar posteromedial (recolocado)', 'pap', '#6e2320')

v = np.vstack(V) / 100.                                      # cm -> metros, como el resto del visor
f = np.vstack(F); w = np.concatenate(W); nor = normales(v, f)
lo, hi = v.min(0), v.max(0)
q = np.round((v - lo) / np.where(hi - lo < 1e-9, 1, hi - lo) * 65535).astype('<u2')
b = lambda a: base64.b64encode(a.tobytes()).decode()
d = dict(lo=lo.tolist(), hi=hi.tolist(), piezas=piezas, ejes={str(k): val for k, val in EJES.items()},
         pos=b(q), nor=b(np.round(nor * 127).astype('i1')), idx=b(f.astype('<u4').ravel()),
         w=b(np.round(w * 255).astype('u1')))
open(SAL, 'w', encoding='utf8').write(
 '// Valvas, cuerdas y papilar recolocado, de Unreal/Organos/malla/valvas. Los genera guiones/para_app.py.\n'
 '// "w" es cuanto se mueve cada punto al abrirse la valvula: 0 el anillo y el musculo, 1 el borde libre.\n'
 'window.VALV=' + json.dumps(d, separators=(',', ':')) + ';\n')
print('%d piezas, %d triangulos, %.1f MB' % (len(piezas), len(f), os.path.getsize(SAL) / 1e6))
for p in piezas: print('  %-45s %6d tri' % (p['nom'], p['n'] // 3))
print('caja m', lo.round(3), hi.round(3))
