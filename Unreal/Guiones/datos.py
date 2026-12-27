# Centro, tamaño y sistemas de cada pieza, calculados desde los GLB (cm de Unreal: X izquierda, Y frente, Z arriba)
import json, struct, numpy as np, collections
P = json.load(open('../Fuente/piezas.json', encoding='utf8')); S = []; [S.append(p[0]) for p in P if p[0] not in S]
N = len(P); lo = np.full((N, 3), 1e9); hi = -lo
for s in S:
    b = open(f'../Fuente/{s}.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 28 + n; a = j['accessors']; v = j['bufferViews']; g = lambda i, t, c: np.frombuffer(b, t, a[i]['count'] * c, o + v[i]['byteOffset']).reshape(-1, c)
    p = g(0, '<f4', 3)[:, [0, 2, 1]] * 100.; k = np.rint(g(3, '<f4', 2)[:, 0]).astype(int); u = np.unique(g(5, '<u4', 1)); np.minimum.at(lo, k[u], p[u]); np.maximum.at(hi, k[u], p[u])
assert (hi > lo - 1e-6).all(); ti = [S.index(p[0]) for p in P]; assert ti == sorted(ti) and [p[1] for p in P] == list(range(N))
FX = [('oseo', 'Óseo'), ('musc', 'Muscular'), ('circ', 'Circulatorio'), ('resp', 'Respiratorio'), ('dig', 'Digestivo'), ('nerv', 'Nervioso'), ('sent', 'Sentidos'), ('uri', 'Urinario'), ('rep', 'Reproductor'), ('endo', 'Endocrino'), ('def', 'Defensas')]
A, B, R = [], [], [0]
for k, _ in FX:
    i = 0
    while i < N:
        if k in P[i][4]:
            q = i
            while q < N and k in P[q][4]: q += 1
            A.append(i); B.append(q - i); i = q
        else: i += 1
    R.append(len(A))
json.dump(dict(sis=S, nom=[p[2] for p in P], tej=ti, cen=((lo + hi) / 2).round(3).tolist(), tam=(hi - lo).round(3).tolist(), s0=[ti.index(i) for i in range(len(S))], sn=[ti.count(i) for i in range(len(S))], fx=[f[1] for f in FX], fa=A, fb=B, fr=R), open('datos.json', 'w', encoding='utf8'), ensure_ascii=False)
print(S, len(A), lo.min(0), hi.max(0)); print(open('importado.json').read()[:300])
