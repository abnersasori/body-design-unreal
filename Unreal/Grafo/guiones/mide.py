# Mide cada pieza de Fuente/*.glb y guarda datos/medidas.jsonl y datos/toques.jsonl. Solo lee Fuente/.
# Ejecutar con Python 3.11 (necesita scipy). Ejes del visor en metros: x = izquierda del cuerpo, y = arriba, z = delante.
import json, struct, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

G = Path(__file__).resolve().parent.parent
F = G.parent / 'Fuente'
PASO = 0.002      # m: separación máxima de las muestras de superficie
PROCESOS = 6
CERCA = 0.010     # m: hasta dónde se buscan vecinos
P = json.load(open(F / 'piezas.json', encoding='utf8'))


def lee(s):
    b = (F / f'{s}.glb').read_bytes()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n]); o = 28 + n; a = j['accessors']; v = j['bufferViews']
    pr = j['meshes'][0]['primitives'][0]
    def g(i, t, c):
        return np.frombuffer(b, t, a[i]['count'] * c, o + v[i].get('byteOffset', 0) + a[i].get('byteOffset', 0)).reshape(-1, c)
    assert a[pr['indices']]['componentType'] == 5125
    return (g(pr['attributes']['POSITION'], '<f4', 3).astype('f8'),
            np.rint(g(pr['attributes']['TEXCOORD_0'], '<f4', 2)[:, 0]).astype(int),
            g(pr['indices'], '<u4', 1).reshape(-1, 3).astype('i8'))


def muestrea(t, area, rng):
    """Vértices más puntos sueltos dentro de los triángulos grandes, para que la distancia no dependa del tamaño del triángulo."""
    n = np.minimum(np.ceil(area / (PASO * PASO)).astype(int), 4000)
    i = np.repeat(np.arange(len(t)), np.where(area > PASO * PASO / 2, n, 0))
    r = rng.random((len(i), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]
    q = t[i, 0] + r[:, :1] * (t[i, 1] - t[i, 0]) + r[:, 1:] * (t[i, 2] - t[i, 0])
    return np.concatenate([t.reshape(-1, 3), q])


def toques(arg):
    k, n = arg; D = G / 'datos'; p = np.load(D / 'muestras.npy', mmap_mode='r'); f = np.load(D / 'muestras_ini.npy'); m = len(f) - 1
    N = [np.asarray(p[f[i]:f[i + 1]]) for i in range(m)]; lo = np.array([q.min(0) for q in N]); hi = np.array([q.max(0) for q in N]); r = []
    # cada pieza hace de "grande" en un solo proceso: así su árbol se construye una vez
    for a in range(k, m, n):
        c = np.nonzero((lo <= hi[a] + CERCA).all(1) & (hi >= lo[a] - CERCA).all(1))[0]
        c = [b for b in c if b != a and (len(N[b]), b) < (len(N[a]), a)]
        if not c or a == m - 1: continue
        ar = cKDTree(N[a], balanced_tree=False, compact_nodes=False)
        for b in c:
            q = N[b]; q = q[((q >= lo[a] - CERCA) & (q <= hi[a] + CERCA)).all(1)]
            if not len(q): continue
            d, _ = ar.query(q, distance_upper_bound=CERCA); z = int(d.argmin())
            if np.isfinite(d[z]):
                r.append(dict(a=int(min(a, b)), b=int(max(a, b)), mm=round(float(d[z]) * 1000, 2), punto_mm=(q[z] * 1000.).round(1).tolist(), muestras_a_2mm=int((d < .002).sum())))
    return r


def main():
    t0 = time.time(); rng = np.random.default_rng(0); M = {}; N = {}
    for s in dict.fromkeys(p[0] for p in P):
        V, K, T = lee(s); k = K[T[:, 0]]; assert (K[T] == k[:, None]).all(), s
        orden = np.argsort(k, kind='stable'); T = T[orden]; k = k[orden]
        for i in np.unique(k):
            t = V[T[np.searchsorted(k, i):np.searchsorted(k, i, 'right')]]
            c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(c, axis=1) / 2; A = a.sum()
            cen = (t.mean(1) * a[:, None]).sum(0) / A
            vol = abs(np.einsum('ij,ij->i', t[:, 0] - cen, np.cross(t[:, 1] - cen, t[:, 2] - cen)).sum() / 6)
            # bordes sueltos: aristas que no comparten exactamente dos triángulos tras soldar vértices
            u, inv = np.unique(np.round(t.reshape(-1, 3) / 1e-5).astype('i8'), axis=0, return_inverse=True)
            f = inv.reshape(-1, 3); e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); e = e[e[:, 0] != e[:, 1]]
            ab = int((np.unique(e, axis=0, return_counts=True)[1] == 1).sum())
            m = muestrea(t, a, rng); N[i] = np.unique(np.round(m / 0.0005).astype('i4'), axis=0) * 0.0005
            q = N[i]; w = np.linalg.svd(q[rng.choice(len(q), min(len(q), 2000), False)] - q.mean(0), full_matrices=False)[2][0]
            h = (q - q.mean(0)) @ w; L = np.ptp(h)
            ex = [q[h <= h.min() + max(.03 * L, .002)].mean(0), q[h >= h.max() - max(.03 * L, .002)].mean(0)]
            ex.sort(key=lambda z: -z[1])
            lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
            d = 4 * vol / A
            M[i] = dict(pieza=int(i), centro_mm=(cen * 1000).round(1).tolist(), min_mm=(lo * 1000).round(1).tolist(), max_mm=(hi * 1000).round(1).tolist(),
                        largo_eje_mm=round(L * 1000, 1), extremos_mm=[(z * 1000).round(1).tolist() for z in ex], area_cm2=round(A * 1e4, 3),
                        volumen_cm3=round(vol * 1e6, 4), triangulos=len(t), bordes_sueltos=ab,
                        calibre_mm=round(d * 1000, 2), largo_tubo_mm=round(A / (np.pi * d) * 1000, 1) if d > 0 else None)
    assert sorted(M) == list(range(len(P)))
    print('piezas', len(M), 'muestras', sum(map(len, N.values())), round(time.time() - t0, 1), 's', flush=True)
    ids = sorted(N); D = G / 'datos'; D.mkdir(exist_ok=True)
    mu = np.concatenate([N[i] for i in ids]).astype('f4'); fin = np.cumsum([0] + [len(N[i]) for i in ids]); np.save(D / 'muestras.npy', mu); np.save(D / 'muestras_ini.npy', fin)
    # Distancia mínima entre superficies de cada par a menos de CERCA, repartida en procesos sin ventana
    piel = len(P) - 1; tr = [(k, PROCESOS) for k in range(PROCESOS)]
    with Pool(PROCESOS) as z: toq = sorted((t for l in z.imap_unordered(toques, tr) for t in l if piel not in (t['a'], t['b'])), key=lambda t: (t['a'], t['b']))
    for n, x in (('medidas', [M[i] for i in ids]), ('toques', toq)):
        with open(D / f'{n}.jsonl', 'w', encoding='utf8') as h:
            for l in x: h.write(json.dumps(l, ensure_ascii=False) + '\n')
    print('pares', len(toq), round(time.time() - t0, 1), 's')


if __name__ == '__main__': main()
