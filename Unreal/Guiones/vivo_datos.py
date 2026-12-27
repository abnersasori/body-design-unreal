# Exporta la red de arterias, el corazón y la cavidad a Content/Datos/vivo.bin, y añade UV2 (nodo de la red, pared) a los GLB
import json, base64, struct, re, sys, numpy as np, os
from pathlib import Path as _P; _R = _P(__file__).resolve().parents[2]; src = sys.argv[1] if len(sys.argv) > 1 else str(_R / 'Unreal_complemento/3_origen_modelos'); U = (_R / 'Unreal').as_posix() + '/'
def js(q): t = open(f'{src}/cuerpo/datos/{q}.js', encoding='utf8').read(); i = t.index('=') + 1; return json.loads(t[i:].rstrip().rstrip(';'))
R, K, V = js('red'), js('corazon'), js('cavidad'); b = lambda s, t: np.frombuffer(base64.b64decode(s), t)
P = json.load(open(U + 'Fuente/piezas.json', encoding='utf8')); A = {}; n = R['n']
A['x'] = b(R['x'], '<f4'); A['r'] = b(R['r'], '<f4'); A['l'] = b(R['l'], '<f4'); A['g'] = b(R['g'], '<f4'); A['p'] = b(R['p'], '<u2').astype('<i4'); A['reg'] = b(R['reg'], 'u1').astype('<i4')
# --- Correcciones de la red coronaria y territorios de riego
NN = [R['nn'][i] for i in b(R['ni'], '<u2')]; X = A['x'].reshape(-1, 3); A['p'] = A['p'].copy(); A['g'] = A['g'].copy(); A['l'] = A['l'].copy()
def cuelga(rama, tronco):   # la rama pasa a salir del punto más cercano del vaso correcto
    i = NN.index(rama); c = [k for k in range(1, i) if tronco in NN[k]]; k = min(c, key=lambda k: np.linalg.norm(X[k] - X[i])); print(rama, ':', NN[A['p'][i]], '->', NN[k], 'a %.1f mm' % (1000 * np.linalg.norm(X[k] - X[i]))); A['p'][i] = k; A['l'][i] = max(np.linalg.norm(X[k] - X[i]), 1e-4)
cuelga('Posterior interventricular branch of right coronary artery', 'Trunk of right coronary'); cuelga('Left inferior phrenic artery', 'Abdominal aorta')
cor = [k for k in range(n) if A['reg'][k] == 1]; nocor = [k for k in cor if 'lingular' in NN[k] or 'phrenic' in NN[k]]; ling = [k for k in cor if 'lingular' in NN[k]]
print('suma g antes', A['g'].sum(), 'en coronarias', A['g'][cor].sum()); Gc = A['g'][[k for k in cor if k not in nocor]].sum() + A['g'][ling].sum(); A['g'][ling] = 0; vas = np.array([k for k in cor if k not in nocor]); A['reg'] = A['reg'].copy(); A['reg'][[k for k in nocor if 'phrenic' in NN[k]]] = 7
vox = np.repeat(K['rle'][0::2], K['rle'][1::2]); hx, hy, hz = K['n']; mus = np.nonzero(vox >= 1)[0]; cen = np.array(K['lo']) + (np.stack([mus // (hy * hz), mus // hz % hy, mus % hz], 1) + .5) * K['h']
due = np.empty(len(mus), int); 
for q in range(0, len(mus), 4000): due[q:q + 4000] = vas[((cen[q:q + 4000, None] - X[vas][None]) ** 2).sum(-1).argmin(1)]
terr = np.full(len(vox), -1); terr[mus] = due; A['terr'] = terr.astype('<i4'); A['g'][vas] = 0; cu = np.bincount(due, minlength=n); A['g'] = (A['g'] + Gc * cu / cu.sum()).astype('<f4'); print('corazón', round(float(Gc), 4), 'suma g', A['g'].sum())
ab = lambda i, r: any(j == r for j in cad(i))
def cad(i):
    while i > 0: yield i; i = A['p'][i]
lv = np.isin(vox, (3, 5)); S_ = {}
for k in vas:
    if NN[k].startswith('Trunk') or 'Circumflex' in NN[k] or 'Posterior inter' in NN[k]: baj = {v for v in vas if k in cad(v)}; S_[int(k)] = np.isin(terr[lv], list(baj)).mean()
print('VI que riega:', [(k, round(100 * S_[k])) for k in (5, 7, 8, 9, 12, 15, 17) if k in S_])
CLOT = 8; baj = {v for v in vas if CLOT in cad(v)}; m3 = np.isin(terr, list(baj)) & np.isin(vox, (2, 3, 4, 5)); S_inf = float(np.isin(terr[lv], list(baj)).mean())
# zona sin riego extendida fuera del músculo y suavizada, para mover y colorear la pared
num = m3.reshape(hx, hy, hz).astype('f8'); den = (vox >= 2).reshape(hx, hy, hz).astype('f8')
for _ in range(9):
    for e in range(3):
        for q in (num, den): q[:] = (q + np.roll(q, 1, e) + np.roll(q, -1, e)) / 3
A['isqm'] = np.where(den > 1e-9, num / np.maximum(den, 1e-9), 0).astype('<f4').ravel()
def cara(sel):   # punto de la superficie de delante más cercano al centro de la zona
    q = cen[sel]; c = q.mean(0); f = q[:, 2] > np.quantile(q[:, 2], .8); f = q[f]; return f[((f - [c[0], c[1], f[:, 2].mean()]) ** 2).sum(1).argmin()].tolist()
mv = vox[mus]; PT = dict(coag=X[CLOT].tolist(), inf=cara(np.isin(due, list(baj)) & (mv >= 2)), san=cara(~np.isin(due, list(baj)) & np.isin(mv, (2, 3, 4, 5))))
def org(i, p):   # grupo de cada pieza para el video y el mapa de alteraciones
    s, e, k = p[0], p[3], p[5]; r = lambda x: re.search(x, e, re.I)
    if k == 7: return dict(viscera=1, arteria=2, vena=12).get(s, 1)
    if s == 'reconstruido' and r('lobe|lung|pulmon|lingul|segment') and not r('arter|vein|liver'): return 4
    if s in ('arteria', 'reconstruido'): return 3
    if s == 'viscera': return 4 if r('bronch|lung|lobe of') and not r('liver|prostate') else 5 if r('kidney') and not r('adrenal') else 7 if r('intestin|colon|stomach|liver|duoden|jejun|ileum|rectum|cecum|append') else 13
    if s == 'nervio': return 6 if r('gyrus|brain|cerebr|cerebell|pons|medulla|thalam|lobul|cuneus|insula|corpus|ventricle') and not r('nerve') else 14
    return dict(piel=8, hueso=9, musculo=10, vena=11, union=9, fascia=10)[s]
A['org'] = np.array([org(i, p) for i, p in enumerate(P)], '<i4'); print('grupos', np.bincount(A['org']), 'infarto', S_inf, PT)
for k, s in zip('PQ2c', R['e']['a']): A['e' + k] = b(s, '<f4')
A['rle'] = np.array(K['rle'], '<i4'); A['ci'] = b(V['id'], 'u1').astype('<i4'); A['ca'] = b(V['a'], '<i2').astype('<i4'); A['cm'] = b(V['m'], '<i2').astype('<i4'); A['im'] = np.array(V['im'], '<i4')
S = dict(pt=PT, sinf=S_inf, clot=CLOT, n=n, V=R['e']['V'], Pla=R['e']['Pla'], t=R['e']['t'], nodos=R['m'], h=K['h'], volVI=K['volVI'], ch=V['h'], cN=V['N'], cmx=V['mx']); [S.update({k: K[k]}) for k in ('lo', 'n', 'cvi', 'cvd', 'sa') if k != 'n']; S['hn'] = K['n']; S['clo'] = V['lo']; S['cn'] = V['n']; S['cca'] = V['ca']
of, li = [0] * (len(P) + 1), []; por = {}
for s in ('arteria', 'reconstruido', 'viscera'):
    f = U + f'Fuente/{s}.glb'; d = open(f, 'rb').read(); m = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + m]); o = 28 + m; bn = d[o:]; ac = j['accessors']; bv = j['bufferViews']; N = ac[0]['count']
    if 'TEXCOORD_2' in j['meshes'][0]['primitives'][0]['attributes']: bn = bn[:bv[-1]['byteOffset']]; ac.pop(); bv.pop()
    u0 = np.frombuffer(bn, '<f4', N * 2, bv[3]['byteOffset']).reshape(-1, 2); pz = np.rint(u0[:, 0]).astype(int); uv = np.zeros((N, 2), '<f4'); uv[:, 0] = -1
    if s != 'viscera':
        v = b(R['va' if s == 'arteria' else 'vr'], '<u2'); assert len(v) == N, (len(v), N); uv[:, 0] = np.where(v < 60000, v.astype('f4'), -1)
        for q in np.unique(pz):
            z = v[pz == q]; 
            if (z < 60000).mean() > .5: por[int(q)] = np.unique(z[z < 60000]).astype(int).tolist()
    else:
        w = np.array([1 if re.match(r'wall of (left|right) atrium', p[3], re.I) else 2 if re.match(r'wall of ventricle', p[3], re.I) else 0 for p in P]); uv[:, 1] = w[pz]; print('paredes', [P[i][2] for i in np.nonzero(w)[0]])
    bv.append(dict(buffer=0, byteOffset=len(bn), byteLength=N * 8, target=34962)); ac.append(dict(bufferView=len(bv) - 1, componentType=5126, count=N, type='VEC2')); j['meshes'][0]['primitives'][0]['attributes']['TEXCOORD_2'] = len(ac) - 1; bn += uv.tobytes(); j['buffers'][0]['byteLength'] = len(bn)
    J = json.dumps(j).encode(); J += b' ' * (-len(J) % 4); open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(J) + len(bn)) + struct.pack('<II', len(J), 0x4E4F534A) + J + struct.pack('<II', len(bn), 0x004E4942) + bn); print(s, N)
for i in range(len(P)): of[i] = len(li); li += por.get(i, [])
of[-1] = len(li); A['of'] = np.array(of, '<i4'); A['li'] = np.array(li, '<i4'); ar = {}; B = b''
for k, a in A.items(): ar[k] = [len(B), int(a.size)]; B += a.astype('<f4' if a.dtype.kind == 'f' else '<i4').tobytes()
S['ar'] = ar; J = json.dumps(S).encode(); J += b' ' * (-len(J) % 4); os.makedirs(U + 'Content/Datos', exist_ok=True); open(U + 'Content/Datos/vivo.bin', 'wb').write(struct.pack('<I', len(J)) + J + B); print('vivo.bin', len(B) // 1000, 'KB; arterias con nodos', len(por))
print('kind>6:', {s: sum(1 for p in P if p[0] == s and p[5] == 7) for s in ('viscera', 'arteria', 'vena')}); print([(P[i][2], len(v)) for i, v in por.items() if 'ar' in P[i][2].lower()][:3])
# glóbulo rojo (disco bicóncavo de radio 1 cm)
a, c = 14, 9; v = []; 
for i in range(c + 1):
    t = np.pi * i / c
    for k in range(a):
        r = np.sin(t); q = 2 * np.pi * k / a; y = np.sign(np.cos(t)) * np.sqrt(max(0, 1 - r * r)) * (.17 + .62 * r * r - .35 * r ** 4) if 0 < i < c else np.sign(np.cos(t)) * .17; v.append((r * np.cos(q), y, r * np.sin(q)))
v = np.array(v, '<f4') * .01; f = []
for i in range(c):
    for k in range(a): p, q = i * a + k, i * a + (k + 1) % a; f += [p, p + a, q, q, p + a, q + a]
f = np.array(f, '<u4').reshape(-1, 3); nn = np.zeros_like(v); w = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); [np.add.at(nn, f[:, k], w) for k in range(3)]; s = np.sign((nn * v).sum(1)); 
if s.sum() < 0: f = f[:, ::-1]; nn = -nn
nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12); bl = [v.tobytes(), nn.astype('<f4').tobytes(), f.astype('<u4').tobytes()]; o = 0; bv = []
for i, z in enumerate(bl): bv.append(dict(buffer=0, byteOffset=o, byteLength=len(z), target=34963 if i == 2 else 34962)); o += len(z)
j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name='globulo')], meshes=[dict(name='globulo', primitives=[dict(attributes=dict(POSITION=0, NORMAL=1), indices=2, material=0)])], materials=[dict(name='M_g')], accessors=[dict(bufferView=0, componentType=5126, count=len(v), type='VEC3', min=v.min(0).tolist(), max=v.max(0).tolist()), dict(bufferView=1, componentType=5126, count=len(v), type='VEC3'), dict(bufferView=2, componentType=5125, count=f.size, type='SCALAR')], bufferViews=bv, buffers=[dict(byteLength=o)])
J = json.dumps(j).encode(); J += b' ' * (-len(J) % 4); bn = b''.join(bl); open(U + 'Fuente/globulo.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(J) + len(bn)) + struct.pack('<II', len(J), 0x4E4F534A) + J + struct.pack('<II', len(bn), 0x004E4942) + bn); print('globulo', len(v), f.shape)
