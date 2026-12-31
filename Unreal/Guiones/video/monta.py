# Montaje: python monta.py toma [toma...]  |  --ojo toma:seg ... (hoja de cuadros)
import sys, os, csv, json, wave, struct, subprocess, numpy as np
sys.path.insert(0, '%USERPROFILE%/AppData/Local/Temp/claude/s/142530605703/scratchpad/pl')
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from voces import V, dur
D = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); FF = 'C:/ffmpeg/ffmpeg-2025-10-12-git-0bc54cddb1-essentials_build/bin/ffmpeg.exe'; NW = subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS
TX = dict(V); W3, H, W = 1304, 1080, 1920; F0 = 'C:/Windows/Fonts/'; _f = {}
def fo(s, b=0):
    if (s, b) not in _f: _f[s, b] = ImageFont.truetype(F0 + ('segoeuib.ttf' if b else 'segoeui.ttf'), s)
    return _f[s, b]
FON, TIN, SUA, LIN = (24, 15, 19), (247, 236, 236), (189, 169, 173), (70, 50, 57); ROJ, AMA, AZU, VER, MOR = (232, 72, 84), (240, 180, 60), (90, 160, 245), (80, 205, 140), (185, 120, 225)
nu = lambda x, d=0: f'{x:.{d}f}'.replace('.', ',')
# ---- corazón en rejilla (para ultrasonido y resonancia)
b = open('@BODY_DESIGN_ROOT@/Unreal/Content/Datos/vivo.bin', 'rb').read(); m = struct.unpack('<I', b[:4])[0]; S = json.loads(b[4:4 + m]); B = b[4 + m:]
ar = lambda k, t: np.frombuffer(B, t, S['ar'][k][1], S['ar'][k][0]); rl = ar('rle', '<i4'); VX = np.repeat(rl[0::2], rl[1::2]).reshape(S['hn']); IS = ar('isqm', '<f4').reshape(S['hn']); LO = np.array(S['lo']); CV = np.array(S['cvi']); f_ = S['sinf']
rng = np.random.default_rng(3); RU2 = rng.rayleigh(1, (900, 900)).astype('f4'); RU = rng.rayleigh(1, S['hn'] and (260, 260)).astype('f4')
def blan(a):
    for ax in range(3): a = (np.roll(a, 1, ax) + 2 * a + np.roll(a, -1, ax)) / 4
    return a
def muy(a):
    for _ in range(9): a = blan(a)
    return a
MV, MA, MI = blan(blan((VX >= 2) * 1.)), blan(blan((VX == 1) * 1.)), muy(IS * (VX >= 2)) / np.maximum(muy((VX >= 2) * 1.), 1e-4)
def tri(A, q):
    g = np.clip((q - LO) / S['h'] - .5, 0, np.array(S['hn']) - 1.001); i = g.astype(int); f = g - i; s = 0
    for k in range(8): o = np.array([k & 1, k >> 1 & 1, k >> 2]); s = s + np.where(o, f, 1 - f).prod(-1) * A[i[..., 0] + o[0], i[..., 1] + o[1], i[..., 2] + o[2]]
    return s
EA = np.array([.62, -.6, .5]); EA /= np.linalg.norm(EA); ED = np.cross([0, 1, 0], EA); ED /= np.linalg.norm(ED); EU = np.cross(EA, ED)
_n = 420; _u = ((np.arange(_n) + .5) / _n - .5) * .098; _X, _Y = np.meshgrid(_u, -_u); _P = CV + EA * .004 + _X[..., None] * ED + _Y[..., None] * EU; _A = np.arctan2(_Y, _X)
def _ang():   # fracción sin riego de la pared en cada dirección, suavizada 20 grados: así el movimiento no rasga la pared
    m = tri((VX >= 2) * 1., _P) > .5; m &= np.hypot(_X, _Y) < .04; i = tri(IS * (VX >= 2), _P); k = ((_A + np.pi) / (2 * np.pi) * 360).astype(int) % 360; q = np.bincount(k[m], i[m], 360); c = np.bincount(k[m], minlength=360); z = np.arange(-60, 61); g = np.exp(-(z / 14.) ** 2)
    q, c = [sum(np.roll(v, j) * h for j, h in zip(z, g)) for v in (q, c)]; return np.clip(q / np.maximum(c, 1e-6), 0, 1)
WA = _ang()[((_A + np.pi) / (2 * np.pi) * 360).astype(int) % 360]
def corte(dvh, dvi, g, n=420):   # eje corto: perpendicular al eje del ventrículo, como en el hospital
    r = (_P - CV) * 100; L = np.linalg.norm(r, axis=-1); w = WA * g; dv = dvh + (dvi - dvh) * w; k = np.cbrt(np.maximum(L ** 3 + dv * .2387, 1e-3)) / np.maximum(L, .01); Q = CV + r * k[..., None] / 100
    mu = tri(MV, Q); im = Image.fromarray(((mu > .5) * 255).astype('u1'))
    for x_ in ((0, 0), (n - 1, 0), (0, n - 1), (n - 1, n - 1)):
        if im.getpixel(x_) == 0: ImageDraw.floodfill(im, x_, 128)
    return mu, w, Q, np.asarray(im) == 0, tri(MA, Q)
def suave(a, r): return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(r))).astype('f4') / 255
def eco(F):
    mu, w, Q, cav, au = corte(F['dvh'], F['dvi'], F['grado']); i = (Q[..., 0] * 4200).astype(int) % 260, (Q[..., 2] * 4200).astype(int) % 260; a = np.where(mu > .5, .42, np.where(cav, .03, .13)); a = a + .55 * np.exp(-((mu - .5) / .13) ** 2); n = len(a); a = suave(np.clip(a * np.where(cav, RU2[:n, :n], RU[i]) * .95, 0, 1), 1.2); n = len(a); y, x = np.mgrid[0:n, 0:n] / n; d = np.hypot(x - .5, y + .06); t = np.abs(np.arctan2(x - .5, y + .06)); a *= (t < .66) & (d < 1.03) & (d > .1); a *= 1.15 - .45 * d
    return Image.fromarray((np.clip(a, 0, 1)[..., None] * np.array([235, 240, 250])).astype('u1'))
def reso(F, viejo=None):
    m_, w, Q, cav, au = corte(28, -10, 0); w = tri(MI, Q); mu = m_ > .5; a = np.where(mu, .10, np.where(cav, .52, .24)); a = np.where(mu & (w > .5), .1 + .85 * F, a); a = suave(a, 2.2) + rng.normal(0, .022, a.shape); return Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).convert('RGB')
# ---- tiempos: cuándo dice la voz cada frase
def cuando(k, fr):
    if fr is None: return 0
    i = TX[k].find(fr); assert i >= 0, (k, fr); return .1 + i / len(TX[k]) * dur(k)
def parr(d, t, x, y, w, f, c):
    l = ''
    for p in t.split():
        if d.textlength(l + ' ' + p, f) > w and l: d.text((x, y), l, c, f); y += f.size * 1.32; l = p
        else: l = (l + ' ' + p).strip()
    d.text((x, y), l, c, f); return y + f.size * 1.32
def mez(c, a, f=FON): return tuple(int(f[i] + (c[i] - f[i]) * a) for i in range(3))
# ---- franja: (tipo, frase que la enciende, ...)
SANO = dict(sv=71, fe=58, cap=12.7, rinon=985, sis=124, cerebro=671, corazon=358, digestivo=1232)
G = dict(
 h1=('Un infarto, paso a paso', [('p', 'qué lo causa', '1. Qué lo causa', TIN), ('p', 'qué le hace al corazón', '2. Qué le hace al corazón', TIN), ('p', 'cómo termina afectando', '3. Cómo afecta al pulmón y al riñón', TIN)]),
 h2=('El corazón es una bomba', [('n', 'expulsa setenta', 'Expulsa por latido', 'sv', 'ml', 0), ('n', 'sube la presión', 'Presión máxima', 'sis', 'mmHg', 0), ('curva', 'sube la presión')]),
 c1=('Quién alimenta a la bomba', [('p', 'las coronarias', 'Coronaria derecha', ROJ), ('p', 'las coronarias', 'Descendente anterior', ROJ), ('p', 'las coronarias', 'Circunfleja (por detrás)', ROJ), ('t', 'Cada una riega', 'Cada una riega su propio pedazo de músculo.')]),
 c2=('La causa', [('vaso', 'se rompe una placa'), ('p', 'se rompe una placa', 'Se rompe una placa de grasa', AMA), ('p', 'se forma un coágulo', 'Se forma un coágulo', AMA), ('p', 'La arteria queda', 'La arteria queda tapada', ROJ)]),
 c3=('El músculo sin sangre', [('g', 'cuarenta por ciento', '40 %', 'del ventrículo izquierdo'), ('t', 'cuarenta por ciento', 'Se calcula dando a cada trozo de músculo su coronaria más cercana.')]),
 t1=('En el tejido', [('p', 'está sano', 'Sano: se enciende y aprieta', AMA), ('p', 'El morado ya', 'Sin sangre: no aprieta', MOR), ('p', 'se estira', 'Se estira en vez de encogerse', MOR), ('s', 'En menos de un minuto', 'Tennant y Wiggers, 1935')]),
 t2=('Una carrera entre dos músculos', [('carrera', 'El sano empuja')]),
 n1=('Lo que pierde el corazón', [('c', 'ya no salen', 'Expulsa por latido', 'sv', 'ml', 0), ('c', 'De todo lo que', 'De lo que entra, saca', 'fe', '%', 0), ('curva', 'ya no salen')]),
 p1=('Atrás: el pulmón', [('t', 'estorba atrás', 'La sangre que no sale se acumula detrás del corazón.'), ('c', 'sube de doce', 'Presión en los capilares del pulmón', 'cap', 'mmHg', 1), ('limite', 'Mientras más sube')]),
 k1=('Adelante: el riñón', [('t', 'falta sangre', 'A los órganos les llega menos.'), ('c', 'Al riñón', 'Sangre a los riñones', 'rinon', 'ml/min', 0), ('organos', 'falta sangre')]),
 k2=('El cuerpo se defiende', [('p', 'guarda agua', 'El riñón guarda agua y sal: +200 ml', AZU), ('c', 'El flujo se recupera', 'Sangre a los riñones', 'rinon', 'ml/min', 0), ('c', 'Pero mira el pulmón', 'Capilares del pulmón', 'cap', 'mmHg', 1), ('limite', 'sube hasta')]),
 q1=('Cuatro ventanas', [('p', 'cuatro ventanas', '1929  Catéter: presión', ROJ), ('p', 'cuatro ventanas', '1953  Ultrasonido: movimiento', AZU), ('p', 'cuatro ventanas', '1958  Angiografía: arterias', AMA), ('p', 'cuatro ventanas', '1999  Resonancia: músculo muerto', MOR)]),
 m1=('1. El catéter', [('g', 'mil novecientos veintinueve', '1929', 'Werner Forssmann'), ('p', 'sesenta y cinco', '65 cm, del codo al corazón', TIN), ('p', 'una radiografía', 'La radiografía mostró la punta', TIN), ('t', 'sesenta y cinco', 'En este cuerpo, el camino por sus venas mide 54 cm.'), ('t', 'Estaba dentro', 'Recibió el Nobel en 1956, con Cournand y Richards.')]),
 m2=('¿Mide bien?', [('columna', 'una columna de líquido')]),
 m3=('2. El ultrasonido', [('g', 'mil novecientos cincuenta', '1953', 'Edler y Hertz, Lund'), ('p', 'pidieron prestado', 'Aparato de un astillero', TIN), ('eco', 'El sonido rebota')]),
 m4=('¿Qué pared es cada eco?', [('p', 'corazones aislados', 'Corazones aislados', TIN), ('p', 'una aguja', 'Una aguja como referencia', TIN), ('eco2', 'En la nuestra')]),
 m5=('3. La angiografía', [('g', 'mil novecientos cincuenta', '1958', 'Mason Sones, Cleveland'), ('p', 'La sonda se metió', 'La sonda entró sola en la coronaria', AMA), ('p', 'se podían ver', 'Se pueden ver una por una', TIN)]),
 m6=('Nuestra angiografía', [('p', 'El contraste avanza', 'El contraste llena las ramas', TIN), ('p', 'se corta', 'Se corta en el coágulo', ROJ), ('p', 'Lo que falta', 'En morado: lo que no se llena', MOR), ('t', 'Lo que falta', 'Imagen simulada con esta misma red de arterias.')]),
 m7=('4. La resonancia', [('mri', 'El contraste de la'), ('p', 'ahí brilla', 'Brilla: músculo muerto', AMA)]),
 m8=('¿Y cómo se comprobó?', [('g', 'mil novecientos noventa', '1999', 'Kim y colegas, en perros'), ('p', 'lo que brillaba', 'Lo que brilla en la imagen', AMA), ('p', 'con el músculo que', 'contra el músculo muerto real', MOR), ('g', 'cero punto noventa', 'R = 0,99', '1 sería coincidencia perfecta')]),
 m9=('Se cruzan entre sí', [('p', 'la presión', 'Presión', ROJ), ('p', 'el sonido', 'Ultrasonido', AZU), ('p', 'el contraste', 'Angiografía', AMA), ('p', 'la resonancia', 'Resonancia', MOR), ('t', 'entonces sí', 'Las cuatro señalan el mismo pedazo de músculo.')]),
 z1=('La verdad de este video', [('p', 'salen de un cálculo', 'Calculado: presión, flujo, zona sin sangre', VER), ('p', 'son simuladas', 'Simulado: las cuatro imágenes médicas', AMA), ('p', 'faltan los reflejos', 'Falta: reflejos del cuerpo, como el pulso', ROJ), ('t', 'Ahora, la verdad', 'El fondo es una foto: todavía no es una cámara en vivo. Los colores están exagerados.')]))
# letreros pegados al cuerpo: (punto, texto, frase, color, dx, dy)
LE = dict(m6=[('c', 'Aquí se corta', 'se corta', ROJ, 150, -190)], h2=[('h', 'Corazón', None, ROJ, 190, -210)], c2=[('c', 'Coágulo', 'se forma un coágulo', AMA, 200, -200)], c3=[('i', 'Sin sangre', 'se queda sin sangre', MOR, 240, 150)], t1=[('s', 'Sano', 'está sano', AMA, -230, 170), ('i', 'Sin sangre', 'El morado', MOR, 230, -190)], t2=[('s', 'Empuja', 'El sano empuja', AMA, -230, 170), ('i', 'Cede', 'El dañado cede', MOR, 230, -190)], n1=[('i', 'Sin sangre', None, MOR, 230, -190)],
 p1=[('p', 'Pulmón derecho', 'Atrás están los pulmones', AZU, -150, -260), ('q', 'Pulmón izquierdo', 'Atrás están los pulmones', AZU, 150, -260)], k1=[('k', 'Riñón derecho', 'Al riñón', MOR, 170, 170), ('j', 'Riñón izquierdo', 'Al riñón', MOR, -170, 170)], k2=[('q', 'Pulmón', 'Pero mira el pulmón', AZU, 170, -200)], m1=[('z', 'Punta de la sonda', 'se metió una sonda', AMA, 170, -150)], m4=[('i', 'No se engrosa', 'esta no', MOR, 230, -190)], m7=[('i', 'Músculo muerto', 'el músculo muerto', MOR, 230, -190)], q1=[], m9=[('i', 'El mismo pedazo', 'señalan', MOR, 230, -190)])
def franja(k, t, R, i):
    im = Image.new('RGB', (W - W3, H), FON); d = ImageDraw.Draw(im); F = R[i]; d.rectangle((0, 0, 2, H), LIN); y = parr(d, G[k][0], 40, 46, 540, fo(42, 1), TIN) + 22
    for z in G[k][1]:
        t0 = cuando(k, z[1]); a = float(np.clip((t - t0) / .35, 0, 1)); A = .28 + .72 * a; q = z[0]
        if q == 'p': d.rounded_rectangle((40, y, 576, y + 66), 10, mez((58, 38, 45), A), mez(z[3], a) if a > 0 else LIN, 2); d.text((62, y + 17), z[2], mez(TIN, A), fo(24 if len(z[2]) > 34 else 27, 1)); y += 82
        elif q == 't': y = parr(d, z[2], 40, y + 4, 536, fo(25), mez(SUA, A)) + 14
        elif q == 's': d.text((40, y + 4), z[2], mez(SUA, A), fo(20)); y += 42
        elif q == 'g': d.text((40, y - 8), z[2], mez(AMA, A), fo(76, 1)); d.text((42, y + 90), z[3], mez(TIN, A), fo(27)); y += 146
        elif q in 'nc':
            d.text((40, y), z[2], mez(SUA, A), fo(24)); v = F[z[3]] if a > 0 else SANO[z[3]]; s = nu(v, z[5])
            if q == 'c': s0 = nu(SANO[z[3]], z[5]); d.text((40, y + 44), s0, mez(SUA, A), fo(40)); x = 40 + d.textlength(s0, fo(40)) + 18; d.line((x, y + 72, x + 40, y + 72), mez(SUA, A), 3); d.polygon([(x + 40, y + 63), (x + 54, y + 72), (x + 40, y + 81)], mez(SUA, A)); x += 72
            else: x = 40
            if a > 0 or q == 'n': d.text((x, y + 22), s, mez(TIN if q == 'n' else ROJ, A), fo(64, 1)); d.text((x + d.textlength(s, fo(64, 1)) + 12, y + 52), z[4], mez(SUA, A), fo(28))
            y += 128
        elif q == 'curva':
            d.text((40, y), 'Presión (mmHg)', SUA, fo(22)); y += 48; h = 230; Y = lambda p: y + h - p / 150 * h
            for p in (0, 50, 100, 150): d.line((90, Y(p), 576, Y(p)), LIN, 1); d.text((40, Y(p) - 14), str(p), SUA, fo(19))
            q0 = max(0, i - 200)
            for c, co in (('pao', AZU), ('plv', ROJ)):
                P = [(576 - (i - j) * 486 / 200, Y(R[j][c])) for j in range(q0, i + 1)]
                if len(P) > 1: d.line(P, co, 4, joint='curve')
            d.text((90, y + h + 10), 'Rojo: ventrículo', ROJ, fo(22)); d.text((330, y + h + 10), 'Azul: aorta', AZU, fo(22)); y += h + 56
        elif q == 'vaso':   # corte de la arteria (esquema): placa que crece, se rompe y coágulo que tapa
            cx, cy, r = 308, y + 170, 150; b1, b2, b3 = [float(np.clip((t - cuando(k, z)) / T_, 0, 1)) for z, T_ in (('En la descendente', 1.2), ('encima se forma', 1.8), ('La arteria queda', .4))]
            d.ellipse((cx - r, cy - r, cx + r, cy + r), (196, 120, 112)); q_ = r - 26; d.ellipse((cx - q_, cy - q_, cx + q_, cy + q_), (150, 22, 34)); g = Image.new('L', im.size, 0); e = ImageDraw.Draw(g); e.ellipse((cx - q_, cy - q_, cx + q_, cy + q_), 255); h = np.asarray(g) > 0; yy, xx = np.mgrid[0:H, 0:W - W3]; luz = np.hypot(xx - cx - 44 * b1, yy - cy + 10 * b1) < q_ * (1 - .42 * b1); o_ = np.asarray(im).copy(); o_[h & ~luz] = (232, 190, 92); ro = np.hypot(xx - cx + 34, yy - cy) < 13; 
            if t > cuando(k, 'se rompe una placa'): o_[h & ro] = (120, 20, 20)
            co = np.hypot(xx - cx + 20, yy - cy + 4) < 150 * b2; o_[luz & h & co] = (62, 8, 16); im.paste(Image.fromarray(o_)); d = ImageDraw.Draw(im); d.text((40, y + 332), 'Corte de la arteria (esquema)', SUA, fo(20)); y += 378
        elif q == 'limite':
            v = F['cap']; X = lambda p: 40 + p / 25 * 536; d.rounded_rectangle((40, y + 34, 576, y + 74), 8, (48, 33, 39)); d.rounded_rectangle((40, y + 34, X(v), y + 74), 8, mez(AZU, A)); d.line((X(18), y + 24, X(18), y + 84), mez(AMA, A), 4); d.text((X(18) - 230, y - 8), '18: empieza a inundarse', mez(AMA, A), fo(22, 1)); y = parr(d, 'Desde ahí el líquido suele pasar al aire del pulmón.', 40, y + 96, 536, fo(22), mez(SUA, A)) + 14
        elif q == 'organos':
            d.text((40, y + 6), 'Cuánta sangre conserva cada órgano', mez(SUA, A), fo(24)); y += 54
            for n_, c_ in (('Riñones', 'rinon'), ('Intestino e hígado', 'digestivo'), ('Cerebro', 'cerebro'), ('Corazón', 'corazon')): v = F[c_] / SANO[c_]; d.text((40, y), n_, mez(TIN, A), fo(24, 1)); s = nu(100 * v) + ' %'; d.text((576 - d.textlength(s, fo(24, 1)), y), s, mez(TIN, A), fo(24, 1)); d.rounded_rectangle((40, y + 38, 576, y + 58), 6, (48, 33, 39)); d.rounded_rectangle((40, y + 38, 40 + 536 * min(v, 1), y + 58), 6, mez(ROJ, A)); y += 82
        elif q == 'carrera':
            j = i   # acumulado del latido: desde que el sano empieza a apretar hasta que deja de salir sangre
            while j > 0 and not (R[j]['dvh'] == min(x['dvh'] for x in R[max(0, j - 30):j + 31]) and R[j]['dvh'] < -40): j -= 1
            aq = [((x['dvh'] - R[j]['dvh']) * (1 - f_), -(x['dvi'] - R[j]['dvi']) * f_) for x in R[j:i + 1]]; e, r = max(aq, key=lambda z: z[0]); e, r = max(e, 0), max(r, 0)
            for n, v, co, fr in (('Músculo sano: empuja', e, AMA, 'El sano empuja'), ('Músculo sin sangre: cede', r, MOR, 'El dañado cede')):
                a = .28 + .72 * float(np.clip((t - cuando(k, fr)) / .35, 0, 1)); d.text((40, y), n, mez(co, a), fo(28, 1)); d.rounded_rectangle((40, y + 46, 576, y + 90), 8, (48, 33, 39)); d.rounded_rectangle((40, y + 46, 40 + max(8, min(1, v / 100) * 536), y + 90), 8, mez(co, a)); d.text((40, y + 98), nu(v) + ' ml en este latido', mez(TIN, a), fo(25)); y += 170
            a = .28 + .72 * float(np.clip((t - cuando(k, 'El dañado cede')) / .35, 0, 1)); d.line((40, y, 576, y), LIN, 2); y = parr(d, 'Lo que sale = lo que empuja el sano − lo que se traga el dañado', 40, y + 18, 536, fo(28, 1), mez(TIN, a)) + 10; d.text((40, y), nu(max(0, e - r)) + ' ml en este latido', mez(ROJ, a), fo(34, 1))
        elif q == 'columna':
            d.rounded_rectangle((90, y + 10, 160, y + 470), 12, None, SUA, 3); n = float(np.clip((t - t0) / 3, 0, 1)); d.rounded_rectangle((95, y + 465 - 450 * n, 155, y + 465), 8, mez(AZU, .75)); d.line((190, y + 14, 190, y + 466), SUA, 2); d.text((206, y + 220), '1 metro de agua', mez(TIN, A), fo(28, 1)); a2 = float(np.clip((t - cuando(k, 'setenta y cuatro')) / .35, 0, 1)); A2 = .28 + .72 * a2; d.text((206, y + 280), nu(73.6 * n if a2 else 0) if a2 else '…', mez(AMA, A2), fo(76, 1)); d.text((310, y + 326), 'mmHg, siempre', mez(SUA, A2), fo(26)); y = parr(d, 'Si el aparato marca otra cosa, se ajusta.', 40, y + 510, 536, fo(27), mez(TIN, .28 + .72 * float(np.clip((t - cuando(k, 'Si el aparato')) / .35, 0, 1))))
        elif q in ('eco', 'eco2', 'mri'):
            n = 536 if q == 'mri' else 520 if y < 520 else 460; g = (reso(float(np.clip((t - cuando(k, 'se queda atrapado')) / 1.5, 0, 1))) if q == 'mri' else eco(F)).resize((n, n), Image.BICUBIC); im.paste(Image.blend(Image.new('RGB', (n, n), FON), g, A), (40, int(y)))
            if q != 'mri' and k == 'm4':
                for fr, tx, co, px, py, tx_, ty_ in (('esta pared se engrosa', 'Se engrosa', AMA, .52, .80, .70, .90), ('esta no', 'No se engrosa', MOR, .50, .10, .60, .02)):
                    a3 = float(np.clip((t - cuando(k, fr)) / .35, 0, 1))
                    if a3 > 0: d.line((40 + px * n, y + py * n, 40 + tx_ * n, y + ty_ * n + 14), mez(co, a3), 3); d.text((40 + tx_ * n + 6, y + ty_ * n - 2), tx, mez(co, a3), fo(23, 1))
            y += n + 12; d.text((40, y), ('Resonancia' if q == 'mri' else 'Ultrasonido') + ' simulada con este corazón' if q == 'mri' else 'Ultrasonido simulado: corte del ventrículo', SUA, fo(20)); y += 40
    return im
FAL = {}
PU = dict(c=('cx', 'cy'), i=('ix', 'iy'), s=('sx', 'sy'), h=('hx', 'hy'), p=('px', 'py'), q=('qx', 'qy'), k=('kx', 'ky'), j=('jx', 'jy'), b=('bx', 'by'))
def cuadro(k, im, R, i):
    t = R[i]['t']; F = R[i]; e = W3 / F['W']; im = im.resize((W3, H), Image.BICUBIC) if im.size != (W3, H) else im
    if k == 'm6': a = np.asarray(im).astype('f4').max(-1) / 255; a = suave(np.clip(a * 1.5, 0, 1), 1.2); g = 205 * (1 - .82 * a) + rng.normal(0, 5, a.shape); im = Image.fromarray(np.clip(g, 0, 255).astype('u1')).convert('RGB'); w_ = float(np.clip((t - cuando(k, 'Lo que falta')) / .8, 0, 1))
    if k == 'm6' and w_ > 0:   # diferencia con la misma toma sin coágulo
        if not FAL:
            q_ = filas('m6s', 'tomas'); n0 = len(q_) - 80; FAL['f'] = q_[n0:]; FAL['x'] = [suave(np.asarray(z.resize((W3 // 2, H // 2))).astype('f4').max(-1) / 255 * 1.5, .8) for z in lee('m6s', 'tomas', q_, n0 / 30, 80)]
        T_ = 60 / 70; z_ = min(range(len(FAL['x'])), key=lambda j: abs((FAL['f'][j]['latido'] - F['latido'] + T_ / 2) % T_ - T_ / 2)); ll = np.asarray(Image.fromarray((FAL['x'][z_] * 255).astype('u1')).resize((W3, H), Image.BICUBIC)).astype('f4') / 255; ta = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).filter(ImageFilter.MaxFilter(9))).astype('f4') / 255
        fa = (np.clip((ll - .12) / .25, 0, 1) * np.clip(1 - ta / .2, 0, 1))[..., None] * w_ * .9; im = Image.fromarray((np.asarray(im) * (1 - fa) + np.array([150, 60, 200]) * fa).astype('u1'))
    d = ImageDraw.Draw(im)
    if k == 'm1':   # la sonda, por las venas del modelo; avanza mientras la voz lo cuenta
        a0, a1 = cuando(k, 'La empujó'), cuando(k, 'una radiografía'); u = float(np.clip((t - a0) / (a1 - a0), 0, 1)) * 39; Z = [(F[f'z{j}x'] * e, F[f'z{j}y'] * e) for j in range(40)]; j = min(int(u), 38); Q_ = Z[:j + 1] + [tuple(Z[j][c] + (u - j) * (Z[j + 1][c] - Z[j][c]) for c in (0, 1))]; F['sx_'], F['sy_'] = Q_[-1]
        if t > cuando(k, 'se metió una sonda'): d.line(Q_, (20, 12, 8), 11, joint='curve'); d.line(Q_, AMA, 6, joint='curve')
    for q, tx, fr, co, dx, dy in LE.get(k, []):
        a = np.clip((t - cuando(k, fr)) / .4, 0, 1)
        if a <= 0: continue
        x, y = (F['sx_'], F['sy_']) if q == 'z' else (F[PU[q][0]] * e, F[PU[q][1]] * e); w = d.textlength(tx, fo(30, 1)); X = np.clip(x + dx * a, 24 + w / 2, W3 - 30 - w / 2); Y = np.clip(y + dy * a, 50, H - 60); d.line((x, y, X, Y), co, 3); d.ellipse((x - 7, y - 7, x + 7, y + 7), None, co, 3); d.rounded_rectangle((X - w / 2 - 18, Y - 28, X + w / 2 + 18, Y + 28), 12, FON, co, 2); d.text((X - w / 2, Y - 21), tx, TIN, fo(30, 1))
    if k not in ('m6',):   # lentitud real de lo que se ve
        r = RIT.get(k, .4); s = f'{nu(1 / r, 1)} veces más lento'; d.rounded_rectangle((24, H - 58, 24 + d.textlength(s, fo(22)) + 28, H - 20), 9, FON); d.text((38, H - 54), s, SUA, fo(22))
    o = Image.new('RGB', (W, H)); o.paste(im, (0, 0)); o.paste(franja(k, t, R, i), (W3, 0)); return o
RIT = {t['n']: t['r'] for t in json.load(open(D + '/tomas_todas.json'))['tomas']}
def filas(k, dr): R = [{a: float(x) for a, x in r.items()} for r in csv.DictReader(open(f'{D}/{dr}/{k}.csv'))]; return R
def lee(k, dr, R, ss=0, n=None):
    w, h = int(R[0]['W']), int(R[0]['H']); p = subprocess.Popen([FF, '-v', 'error', '-ss', str(ss), '-i', f'{D}/{dr}/{k}.mp4'] + (['-frames:v', str(n)] if n else []) + ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, creationflags=NW)
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        yield Image.frombytes('RGB', (w, h), b)
def monta(k):
    R = filas(k, 'tomas'); os.makedirs(D + '/montado', exist_ok=True)
    p = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', f'{D}/v/{k}.wav', '-filter_complex', '[1:a]adelay=100,apad[a]', '-map', '0:v', '-map', '[a]', '-shortest', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', f'{D}/montado/{k}.mp4'], stdin=subprocess.PIPE, creationflags=NW); n = 0
    for i, im in enumerate(lee(k, 'tomas', R)):
        if i < len(R): p.stdin.write(cuadro(k, im, R, i).tobytes()); n += 1
    p.stdin.close(); p.wait(); print(k, n, 'cuadros', flush=True)
if __name__ == '__main__':
    if sys.argv[1] == '--ojo':
        dr = sys.argv[2]; L = []
        for z in sys.argv[3:]:
            k, s = z.split(':'); R = filas(k, dr); i = min(int(float(s) * 30), len(R) - 1)
            if dr == 'prueba': R[i]['t'] = float(s) if float(s) > 1.2 else 99
            for im in lee(k, dr, R, i / 30, 1): L.append(cuadro(k, im, R, i).resize((960, 540), Image.LANCZOS))
        c = 2; o = Image.new('RGB', (960 * c, 540 * ((len(L) + c - 1) // c))); [o.paste(x, (960 * (j % c), 540 * (j // c))) for j, x in enumerate(L)]; o.save(D + '/ojo.png'); print(len(L))
    else: [monta(k) for k in sys.argv[1:]]
