# Camino de la sonda de Forssmann por las venas del modelo: codo izquierdo -> aurícula derecha. Escribe sonda.json (cm, ejes de Unreal)
import sys, json, struct, heapq; sys.path.insert(0, '%USERPROFILE%/AppData/Local/Temp/claude/s/142530605703/scratchpad/pl'); import numpy as np
d = open('@BODY_DESIGN_ROOT@/Unreal/Fuente/vena.glb', 'rb').read(); m = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + m]); o = 28 + m
def lee(a):
    a = j['accessors'][a]; v = j['bufferViews'][a['bufferView']]; n = {'VEC3': 3, 'VEC2': 2, 'SCALAR': 1, 'VEC4': 4}[a['type']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[a['componentType']]
    s = v.get('byteStride', 0) or n * np.dtype(t).itemsize; b = o + v.get('byteOffset', 0) + a.get('byteOffset', 0); return np.stack([np.ndarray(a['count'], t, d, b + i * np.dtype(t).itemsize, (s,)) for i in range(n)], 1)
p = j['meshes'][0]['primitives'][0]['attributes']; P = lee(p['POSITION']).astype('f8') * 100; U = np.round(lee(p['TEXCOORD_0'])[:, 0]).astype(int)
PZ = json.load(open('@BODY_DESIGN_ROOT@/Unreal/Fuente/piezas.json', encoding='utf8'))
for i in (1441, 1434, 1433, 1693, 1690, 1745): q = P[U == i]; print(i, PZ[i][3], len(q), q.min(0).round(1) if len(q) else '', q.max(0).round(1) if len(q) else '')
Q = P[np.isin(U, (1441, 1434, 1433, 1693, 1690, 1745))]; Q = np.unique(np.round(Q / .3).astype(int), axis=0) * .3
a = P[U == 1441].mean(0); fin = np.array([-1.7, 45.5, 2.0]); vcs = P[U == 1745]; ab = vcs[vcs[:, 1] < vcs[:, 1].min() + 1].mean(0)
D2 = ((Q[:, None] - Q[None]) ** 2).sum(-1); s, e = [int(((Q - x) ** 2).sum(1).argmin()) for x in (a, ab)]; dist = {s: 0}; ant = {}; h = [(0, s)]
while h:
    w, i = heapq.heappop(h)
    if i == e: break
    if w > dist[i]: continue
    for k in np.nonzero(D2[i] < 6.25)[0]:
        c = w + D2[i, k]   # al cuadrado: prefiere pasos cortos, no salta de vena
        if c < dist.get(int(k), 1e9): dist[int(k)] = c; ant[int(k)] = i; heapq.heappush(h, (c, int(k)))
c = [e]
while c[-1] != s: c.append(ant[c[-1]])
C = Q[c[::-1]]; C = np.array([Q[((Q - x) ** 2).sum(1) < .8 ** 2].mean(0) for x in C]); C = np.vstack([C, fin])
for _ in range(6): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.linspace(0, L[-1], 40); R = np.stack([np.interp(t, L, C[:, k]) for k in range(3)], 1)
print('largo', L[-1].round(1), 'cm'); json.dump(dict(largo=float(L[-1]), pts=R[:, [0, 2, 1]].round(2).tolist()), open('sonda.json', 'w')); print(R[::5].round(1).tolist())
