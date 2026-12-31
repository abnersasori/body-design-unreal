# Prepara la cavidad del ventrículo y un latido medido del modelo para cav.cpp
import sys, json, struct, csv; sys.path.insert(0, '%USERPROFILE%/AppData/Local/Temp/claude/s/142530605703/scratchpad/pl'); import numpy as np
b = open('@BODY_DESIGN_ROOT@/Unreal/Content/Datos/vivo.bin', 'rb').read(); m = struct.unpack('<I', b[:4])[0]; S = json.loads(b[4:4 + m]); B = b[4 + m:]
ar = lambda k, t='<i4': np.frombuffer(B, t, S['ar'][k][1], S['ar'][k][0]); N = S['cn']; ci = ar('ci'); print('ci', len(ci), ci.min(), ci.max(), ci[:12], 'ca', ar('ca')[:9], 'cm', ar('cm')[:9])
rl = ar('rle'); VX = np.repeat(rl[0::2], rl[1::2]).reshape(S['hn']); print('vx', np.unique(VX, return_counts=True)); q = ci.reshape(-1, 3); print(q.min(0), q.max(0))
C = np.array(S['clo']) + (q + .5) * S['ch']; print('cavidad cm', (C.min(0) * 100).round(1), (C.max(0) * 100).round(1), 'centro', S['cvi'])
np.save('cav.npy', C)
for k in ('ca', 'cm'): v = ar(k).reshape(-1, 3); print(k, v.min(0), v.max(0), np.linalg.norm(v, axis=1).max(), C[np.linalg.norm(v, axis=1).argmax()] * 100)
im = ar('im'); CM = C[im].mean(0); CA = np.array(S['cca']); print('mitral', CM * 100, 'aorta', CA * 100, 'separadas', np.linalg.norm(CM - CA) * 100, 'extension mitral', C[im].std(0) * 100)
O = np.zeros(N); O[tuple(q.T)] = 1
def bl(a):
    for x in range(3): a = (np.roll(a, 1, x) + 2 * a + np.roll(a, -1, x)) / 4
    return a
O = bl(O); so = np.sort(O.ravel())[::-1]; umb = float(so[len(q)]); print('umbral', umb)
IS = ar('isqm', '<f4').reshape(S['hn']); LO = np.array(S['lo']); cv = np.array(S['cvi']); I = np.argwhere(VX >= 2); r = LO + (I + .5) * S['h'] - cv; L = np.linalg.norm(r, axis=1); s = (L < .045); I, r, L = I[s], r[s], L[s]; w = IS[tuple(I.T)]; d = r / L[:, None]
NT, NF = 25, 48; WA = np.zeros((NT, NF), 'f4')
for a in range(NT):
    for c in range(NF): t = np.pi * a / (NT - 1); p = (c / NF - .5) * 2 * np.pi; e = np.array([np.sin(t) * np.cos(p), np.cos(t), np.sin(t) * np.sin(p)]); g = np.exp(-(1 - d @ e) / .05); WA[a, c] = (g * w).sum() / max(g.sum(), 1e-9)
print('fraccion sin riego por angulo', (WA * np.sin(np.pi * np.arange(NT) / (NT - 1))[:, None]).sum() / (np.sin(np.pi * np.arange(NT) / (NT - 1)).sum() * NF))
T = 60 / 70; NP = 120
for nom, toma, sano in (('sano', 'h2', 1), ('infarto', 'n1', 0)):
    F = [{a: float(x) for a, x in r.items()} for r in csv.DictReader(open(f'../video/{sys.argv[1]}/{toma}.csv'))][-150:]; ph = np.array([f['latido'] for f in F]) / T % 1; o = np.argsort(ph)
    def per(k): y = np.array([f[k] for f in F])[o]; x = ph[o]; z = np.interp(np.arange(NP) / NP, np.r_[x - 1, x, x + 1], np.r_[y, y, y]); g = np.exp(-(np.arange(-4, 5) / 1.2) ** 2); return sum(np.roll(z, j) * h for j, h in zip(range(-4, 5), g)) / g.sum()
    vi, h, i = per('vi'), per('dvh'), per('dvi'); i = h if sano else i; f = float((WA * np.sin(np.pi * np.arange(NT) / (NT - 1))[:, None]).sum() / (np.sin(np.pi * np.arange(NT) / (NT - 1)).sum() * NF)); V = 97.6 - (h * (1 - f) + i * f); Q = (np.roll(V, -1) - np.roll(V, 1)) / (2 * T / NP); print(nom, 'V', V.min().round(1), V.max().round(1), 'modelo 1D', vi.min().round(1), vi.max().round(1), 'Q', Q.min().round(), Q.max().round())
    open(nom + '.dat', 'wb').write(np.array(N, '<i4').tobytes() + (np.array(S['clo']) * 100).astype('<f8').tobytes() + struct.pack('<dd', S['ch'] * 100, umb) + (cv * 100).astype('<f8').tobytes() + (np.stack([CM, CA]) * 100).astype('<f8').tobytes() + struct.pack('<ddd', 1.5, 1.1, T) + struct.pack('<iii', NP, NT, NF) + O.astype('<f4').tobytes() + WA.tobytes() + h.astype('<f4').tobytes() + i.astype('<f4').tobytes() + Q.astype('<f4').tobytes() + struct.pack('<i', len(q)) + q.astype('<i4').tobytes())
