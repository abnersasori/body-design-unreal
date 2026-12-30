# Tomas para la grabadora de Unreal. python guion.py [segundos fijos por toma] [solo tomas...]
import json, os, sys; from voces import V, dur
D = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
f = float(sys.argv[1]) if len(sys.argv) > 1 else 0; solo = sys.argv[2:]
N = dict(otro=0, cor=1, coro=2, art=3, pul=4, rin=5, cer=6, tubo=7, piel=8, hueso=9, mus=10, vena=11, vcor=12, vis=13, ner=14)
def e(**k): r = [k.get('resto', 0)] * 15; [r.__setitem__(N[q], v) for q, v in k.items() if q != 'resto']; return r
CUER = [0, 0, -8, 330, -90, 4]; COR = [2.2, 2, 44.5]; INF = [5.0, 5.5, 43.5]
base = dict(resto=2.0, cor=1, coro=1, vcor=1, piel=2.16, hueso=2.10)
V_ = dict(V)
T = dict(
 h1=dict(c=[[0, 0, -8, 400, -128, 2], [0, 0, 0, 345, -78, 5]], e=e(resto=1, piel=0)),
 h2=dict(c=[[0, 0, 0, 345, -78, 5], COR + [38, -80, 6]], e=e(**{**base, 'pul': 2.10, 'art': 2.12}), r=.35),
 c1=dict(c=[COR + [38, -80, 6], COR + [30, -58, 8]], e=e(**base), r=.35),
 c2=dict(c=[COR + [30, -58, 8], [4.3, 3.2, 46.6, 15, -62, 12]], e=e(**{**base, 'cor': 2.42, 'vcor': 2.2}), a=(0, 0.02), at=.1 + V_['c2'].find('se forma un') / len(V_['c2']) * dur('c2')),
 c3=dict(c=[[4.3, 3.2, 46.6, 15, -62, 12], [4, 3.5, 44, 27, -62, 6]], e=e(**base), a=(.02, 1)),
 t1=dict(c=[[4, 3.5, 44, 27, -62, 6], [4.2, 5.5, 43.2, 13, -72, 2]], e=e(**base), a=(1, 1), r=.2),
 t2=dict(c=[[4.2, 5.5, 43.2, 13, -72, 2], [3.6, 4, 43.6, 22, -95, 4]], e=e(**base), a=(1, 1), r=.25),
 n1=dict(c=[[3.6, 4, 43.6, 22, -95, 4], [2, 2, 44.5, 34, -88, 4]], e=e(**base), a=(1, 1), r=.35),
 p1=dict(c=[[2, 2, 44.5, 34, -88, 4], [0, 0, 46, 64, -98, 2]], e=e(**{**base, 'pul': 2.55}), a=(1, 1), r=.35),
 k1=dict(c=[[0, 0, 46, 64, -98, 2], [0, -1, 31, 62, 62, 4]], e=e(**{**base, 'pul': 2.2, 'rin': 1, 'art': 1}), a=(1, 1), r=.35),
 k2=dict(c=[[0, -1, 31, 62, 62, 4], [0, 0, 37, 88, -84, 2]], e=e(**{**base, 'pul': 2.55, 'rin': 1, 'art': 2.35}), a=(1, 1), r=.35, ret=200),
 q1=dict(c=[[0, 0, 37, 88, -84, 2], [0, 0, 0, 330, -104, 4]], e=e(resto=2.03, cor=1, coro=1, vcor=1, piel=2.2, hueso=2.16, pul=2.2, rin=1, art=2.3, cer=2.2), a=(1, 1), r=.35),
 m1=dict(c=[[27, 1, 22, 60, -78, 4], COR + [46, -86, 6]], e=e(resto=2.0, cor=1, coro=1, vcor=1, vena=2.6, piel=2.16, hueso=2.12), a=(1, 1), r=.35, pts=json.load(open(D + '/sonda.json'))['pts']),
 m2=dict(c=[COR + [46, -86, 6], COR + [40, -96, 6]], e=e(**base), a=(1, 1), r=.35),
 m3=dict(c=[COR + [40, -96, 6], COR + [34, -84, 4]], e=e(**base), a=(1, 1), r=.35),
 m4=dict(c=[COR + [34, -84, 4], COR + [34, -76, 4]], e=e(**base), a=(1, 1), r=.35),
 m5=dict(c=[COR + [34, -76, 4], [0, 2, 46.5, 21, -112, 6]], e=e(**base), a=(1, 1), r=.35),
 m6=dict(c=[[2.6, 2, 44.5, 24, -62, 6], [2.6, 2, 44.5, 24, -62, 6]], e=e(resto=0, coro=3), a=(1, 1), r=.35, ang=True),
 m7=dict(c=[COR + [30, -66, 4], COR + [27, -60, 4]], e=e(**base), a=(1, 1), r=.35),
 m8=dict(c=[COR + [27, -60, 4], COR + [27, -52, 4]], e=e(**base), a=(1, 1), r=.35),
 m9=dict(c=[COR + [27, -52, 4], COR + [44, -84, 4]], e=e(**base), a=(1, 1), r=.35),
 z1=dict(c=[COR + [44, -84, 4], [0, 0, -6, 380, -62, 3]], e=e(resto=2.04, cor=1, coro=1, vcor=1, piel=2.2, hueso=2.16, pul=2.2, rin=1, art=2.35, cer=2.25), a=(1, 1), r=.35))
L = []; T['m6s'] = {**T['m6'], 'a': (1, 1)}   # la misma angiografía con todo el árbol lleno, para marcar lo que falta
for k in [q for q, _ in V] + ['m6s']:
    if solo and k not in solo: continue
    t = T[k]; a = t.get('a', (0, 0)); L.append(dict(n=k, d=f or round(dur(k[:2]) + .55, 3), r=t.get('r', .4), a0=a[0], a1=a[1], ret=t.get('ret', 0), sang='ang' in t, ang='ang' in t, glob=False, c0=t['c'][0], c1=t['c'][1], e=t['e'], pts=t.get('pts', []), at=t.get('at', 0)))
S = D + ('/prueba' if f else '/tomas'); os.makedirs(S, exist_ok=True)
json.dump(dict(salida=S, ffmpeg='C:/ffmpeg/ffmpeg-2025-10-12-git-0bc54cddb1-essentials_build/bin/ffmpeg.exe', tomas=L), open(D + '/tomas.json', 'w')); print(len(L), 'tomas', round(sum(t['d'] for t in L), 1), 's')
