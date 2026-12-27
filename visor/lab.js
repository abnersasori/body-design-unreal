// El Laboratorio: los aparatos con los que se descubrió cada cosa, en 3D y moviéndose.
//
// Regla: aquí NO se dibuja ningún resultado. Las agujas, las trazas y las manchas de luz salen
// de datos/laboratorio.js, que a su vez sale de las simulaciones de tes/sim. Si el cálculo cambia,
// el aparato se mueve distinto. Lo único inventado es la forma de la mesa y de los soportes.
//
// Cada escena responde tres cosas: cómo se montó, qué se midió y cómo se supo qué era.
import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

const L = window.LAB;
const $ = id => document.getElementById(id);
const nf = (x, d = 2) => x.toLocaleString('es', {minimumFractionDigits: d, maximumFractionDigits: d});

// ---------------------------------------------------------------- piezas sueltas
const mat = (col, {rug = .55, met = 0, emi = 0, op = 1, lado = 0} = {}) => new T.MeshStandardMaterial({
  color: col, roughness: rug, metalness: met, transparent: op < 1, opacity: op,
  emissive: emi ? col : 0x000000, emissiveIntensity: emi, side: lado ? T.DoubleSide : T.FrontSide});

function pieza(g, m, pos, rot) {
  const o = new T.Mesh(g, m);
  if (pos) o.position.set(...pos);
  if (rot) o.rotation.set(...rot);
  return o;
}
const caja = (x, y, z, m, pos, rot) => pieza(new T.BoxGeometry(x, y, z), m, pos, rot);
const cil = (r1, r2, h, m, pos, rot, n = 28) => pieza(new T.CylinderGeometry(r1, r2, h, n), m, pos, rot);
const esf = (r, m, pos, n = 26) => pieza(new T.SphereGeometry(r, n, n), m, pos);
const toro = (r, t, m, pos, rot) => pieza(new T.TorusGeometry(r, t, 12, 40), m, pos, rot);

// una línea que se va dibujando: se le dan los puntos y cuántos se ven
function traza(col, max = 4000, ancho = 2) {
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(new Float32Array(max * 3), 3));
  const o = new T.Line(g, new T.LineBasicMaterial({color: col, linewidth: ancho}));
  o.frustumCulled = false; g.setDrawRange(0, 0);
  o.pon = pts => {
    const a = g.attributes.position.array;
    for (let i = 0; i < pts.length && i < max; i++) a.set(pts[i], i * 3);
    g.setDrawRange(0, Math.min(pts.length, max)); g.attributes.position.needsUpdate = true;
  };
  return o;
}

// un texto plano que mira a la cámara, dibujado en un lienzo
function cartel(txt, {ancho = 256, alto = 64, fondo = 'rgba(8,10,14,.55)', tinta = '#e8eef5', px = 30, h = .022} = {}) {
  const c = document.createElement('canvas'); c.width = ancho * 2; c.height = alto * 2;
  const x = c.getContext('2d'); x.scale(2, 2);
  const pinta = t => {
    x.clearRect(0, 0, ancho, alto);
    if (fondo !== 'none') { x.fillStyle = fondo; x.fillRect(0, 0, ancho, alto); }
    x.fillStyle = tinta; x.font = `600 ${px}px system-ui,sans-serif`;
    x.textBaseline = 'middle'; x.textAlign = 'center';
    String(t).split('\n').forEach((s, i, a) => x.fillText(s, ancho / 2, alto / 2 + (i - (a.length - 1) / 2) * px * 1.15));
    sp.material.map.needsUpdate = true;
  };
  const tex = new T.CanvasTexture(c); tex.colorSpace = T.SRGBColorSpace;
  const sp = new T.Sprite(new T.SpriteMaterial({map: tex, depthTest: false, transparent: true}));
  sp.scale.set(ancho / alto * h, h, 1); sp.pinta = pinta; pinta(txt);
  return sp;
}

// un gráfico en un lienzo, pegado a un plano: se usa para el papel del quimógrafo y la pantalla
function panel(an, al, pix = 2) {
  // el marco se dibuja aparte, detras: sin el, el panel oscuro se pierde sobre el fondo negro
  const c = document.createElement('canvas'); c.width = an * pix; c.height = al * pix;
  const g = c.getContext('2d'); g.scale(pix, pix);
  const tex = new T.CanvasTexture(c); tex.colorSpace = T.SRGBColorSpace;
  const m = new T.Mesh(new T.PlaneGeometry(1, al / an), new T.MeshBasicMaterial({map: tex, toneMapped: false}));
  m.g = g; m.an = an; m.al = al; m.tex = tex;
  m.limpia = col => { g.fillStyle = col; g.fillRect(0, 0, an, al); tex.needsUpdate = true; };
  const marco = new T.Mesh(new T.PlaneGeometry(1.045, al / an * 1.06),
    new T.MeshBasicMaterial({color: 0x39424f, toneMapped: false}));
  marco.position.z = -.002; m.add(marco);
  return m;
}

// ---------------------------------------------------------------- las cuatro escenas
// Cada una devuelve {raiz, paso(t), ficha, mandos}. 'paso' recibe segundos desde que se abrió.

// 1883 · Sydney Ringer, University College London
function escenaRinger() {
  const raiz = new T.Group();
  const madera = mat(0x6b4a2f, {rug: .8}), laton = mat(0xb9913f, {rug: .32, met: .85}),
        vidrio = mat(0xbfd8de, {rug: .07, met: 0, op: .28}), negro = mat(0x14100f, {rug: .5}),
        carne = mat(0xa8484a, {rug: .62}), liq = mat(0x9fc6cf, {rug: .15, op: .55}),
        papel = mat(0xece3d2, {rug: .9});

  raiz.add(caja(1.5, .05, .9, madera, [0, -.02, 0]));                       // la mesa
  for (const x of [-.68, .68]) for (const z of [-.38, .38])
    raiz.add(cil(.022, .022, .5, madera, [x, -.27, z]));

  // el soporte y el frasco de donde cae el líquido
  raiz.add(caja(.16, .02, .12, negro, [-.42, .012, 0]));
  raiz.add(cil(.012, .012, .62, laton, [-.42, .31, 0]));
  const frasco = cil(.07, .07, .16, vidrio, [-.3, .52, 0]);
  const dentro = cil(.062, .062, .12, liq, [-.3, .5, 0]);
  raiz.add(frasco, dentro);
  raiz.add(cil(.072, .05, .04, vidrio, [-.3, .615, 0]));
  // el tubo de goma hasta la cánula
  const cam = new T.CatmullRomCurve3([new T.Vector3(-.3, .44, 0), new T.Vector3(-.26, .3, .02),
    new T.Vector3(-.16, .26, 0), new T.Vector3(-.055, .3, 0), new T.Vector3(-.02, .26, 0)]);
  raiz.add(pieza(new T.TubeGeometry(cam, 40, .008, 10), mat(0x3a2f2b, {rug: .85})));
  raiz.add(cil(.004, .004, .07, vidrio, [-.015, .225, 0]));                 // la cánula de vidrio

  // el corazón de rana: aurícula arriba, ventrículo abajo, colgando de la cánula
  const cora = new T.Group(); cora.position.set(-.015, .17, 0);
  const aur = esf(.021, mat(0x8e3f45, {rug: .6}), [0, .022, 0]); aur.scale.set(1.25, .72, 1.1);
  const ven = esf(.026, carne, [0, -.012, 0]); ven.scale.set(1, 1.25, .95);
  const ap = esf(.004, carne, [0, -.046, 0]);
  cora.add(aur, ven, ap);
  cora.scale.setScalar(1.9); cora.position.y = .155;
  raiz.add(cora);

  // el hilo que sube del ápex a la palanca
  const hilo = traza(0xe8e2d4, 4, 1); raiz.add(hilo);

  // el quimógrafo: tambor ahumado que gira, palanca y plumilla
  raiz.add(caja(.2, .02, .16, negro, [.42, .012, 0]));
  raiz.add(cil(.014, .014, .54, laton, [.42, .27, 0]));
  const tambor = cil(.115, .115, .3, papel, [.42, .33, 0]);
  const hoja = panel(360, 300, 2);
  const tex = hoja.material.map; tex.wrapS = T.RepeatWrapping;
  tambor.material = new T.MeshStandardMaterial({map: tex, roughness: .92});
  raiz.add(tambor);
  // el eje y el engranaje del reloj
  raiz.add(cil(.03, .03, .05, laton, [.42, .5, 0]));
  raiz.add(toro(.028, .005, laton, [.42, .53, 0], [Math.PI / 2, 0, 0]));

  // la palanca: un brazo que gira sobre un pivote; el corazón tira de un extremo
  const pivote = new T.Group(); pivote.position.set(.2, .34, .13);
  const brazo = cil(.0035, .0035, .3, laton, [.0, 0, 0], [0, 0, Math.PI / 2]);
  brazo.position.x = .0;
  const contrapeso = cil(.012, .012, .01, laton, [-.13, 0, 0], [0, 0, Math.PI / 2]);
  const plum = cil(.0025, .0008, .035, negro, [.148, 0, -.016], [Math.PI / 2, 0, 0]);
  pivote.add(brazo, contrapeso, plum);
  raiz.add(pivote, toro(.012, .004, laton, [.2, .34, .13], [0, Math.PI / 2, 0]));

  // los rótulos de las piezas
  const rot = (t, p, an = 300) => { const s = cartel(t, {ancho: an, alto: 52, px: 30}); s.position.set(...p); s.scale.multiplyScalar(1); raiz.add(s); return s; };
  const rFr = rot('Frasco del líquido', [-.3, .68, 0], 420);
  rot('Cánula en la aorta', [-.14, .3, .1], 400);
  rot('Ventrículo de rana', [-.02, .09, .09], 440);
  rot('Tambor ahumado', [.42, .56, 0], 380);
  rot('Palanca y plumilla', [.26, .42, .18], 420);

  // el líquido que se está usando ahora
  const CLAVE = [['1e-06', 'Agua destilada', 'Sin calcio: 0,000001 mM', 0x9fc6cf],
                 ['0.0097', 'Destilada con sal', '0,0097 mM de calcio', 0xa9cfd2],
                 ['0.97', 'Agua de la New River', '0,97 mM: lo que traía el agua de Londres', 0xc9d2a8],
                 ['2', 'Suero con calcio', '2 mM de calcio', 0xd9b48a]];
  let cual = 3, t0 = 0, pulso = 0, puntos = [];
  const T_LAT = .87;                                   // un latido del modelo dura 870 ms

  const ficha = () => {
    const k = CLAVE[cual], d = L.ringer.traza[k[0]], f = Math.max(...d.f), v = Math.max(...d.v);
    const cur = L.ringer.curva.find(c => Math.abs(c.cao - parseFloat(k[0])) < 1e-9);
    return `<h2>1883 · El corazón de rana de Ringer</h2>
      <p class="n">Cómo se montó</p>
      <p>Se mete una cánula por la aorta y el líquido entra en el corazón por su propio peso. Un hilo va del ápex a una palanca con plumilla, que raya el tambor ahumado mientras gira. Cada contracción deja una marca.</p>
      <p class="n">Qué se mide</p>
      <p>La altura de cada raya es cuánto se acortó el ventrículo. El tambor da la hora: el papel avanza siempre a la misma velocidad.</p>
      <p class="n">Qué está pasando ahora</p>
      <dl><dt>Líquido</dt><dd>${k[1]}. ${k[2]}.</dd>
      <dt>Fuerza de la contracción</dt><dd>${nf(f * 100, 1)} % del máximo</dd>
      <dt>Impulso eléctrico</dt><dd>llega a ${nf(v, 0)} mV${f < .01 ? ', y aun así no hay contracción' : ''}</dd>
      <dt>Calcio dentro, en el pico</dt><dd>${nf(cur.ca, 3)} µM</dd></dl>
      <p class="n">Cómo se supo que era el calcio</p>
      <p>Ringer creía usar agua destilada. En 1883 descubrió que su ayudante usaba agua de la tubería, de la New River Water Company, con 38,9 ppm de calcio. Con agua destilada de verdad, el corazón fallaba en minutos. Al volver a añadir calcio, latía otra vez. El cambio de líquido es el experimento.</p>
      <p class="n">Lo que calcula esta escena</p>
      <p>La plumilla no está dibujada: sube con la fuerza que da mi modelo de célula con ese calcio en el líquido. <b>Ojo:</b> es una célula humana, no de rana. A la rana le bastaba el calcio del agua de Londres; a mi modelo le hace falta cerca del doble para contraerse de verdad.</p>`;
  };

  const mandos = () => `<p class="n">Cambia el líquido, como hizo él</p>
    <div id="labsel">${CLAVE.map((k, i) => `<button data-liq="${i}" ${i === cual ? 'class="sel"' : ''}>${k[1]}</button>`).join('')}</div>
    <p class="n" id="labnota">El tambor sigue girando; mira la traza.</p>`;

  function elige(i) {
    cual = i; puntos = []; t0 = -1;
    dentro.material = mat(CLAVE[i][3], {rug: .15, op: .55});
    hoja.limpia('#1d1a17');
    rFr.pinta(CLAVE[i][1]);
  }
  elige(3);

  // el papel del tambor: la traza real, raya a raya
  const g = hoja.g;
  function raya(fr, h) {
    const x = fr * hoja.an, y = hoja.al - 30 - h * (hoja.al - 70);
    g.strokeStyle = '#efe7d8'; g.lineWidth = 2.2; g.lineJoin = 'round';
    g.beginPath(); g.moveTo(x, y); g.lineTo(x, y); g.stroke();
    hoja.tex.needsUpdate = true;
  }
  let prev = null;
  function pinta(fr, h) {
    const x = fr * hoja.an, y = hoja.al - 30 - h * (hoja.al - 70);
    if (prev) { g.strokeStyle = '#efe7d8'; g.lineWidth = 2.2; g.beginPath(); g.moveTo(prev[0], prev[1]); g.lineTo(x, y); g.stroke(); }
    prev = [x, y]; hoja.tex.needsUpdate = true;
  }

  function paso(t) {
    if (t0 < 0) { t0 = t; prev = null; }
    const k = CLAVE[cual][0], d = L.ringer.traza[k];
    const dur = T_LAT * 2.2;                             // se ve algo más lento que la vida real
    const ph = ((t - t0) % dur) / dur, ms = ph * d.t[d.t.length - 1];
    // interpola la fuerza calculada en ese instante
    let i = 1; while (i < d.t.length - 1 && d.t[i] < ms) i++;
    const u = (ms - d.t[i - 1]) / Math.max(1e-6, d.t[i] - d.t[i - 1]);
    const F = d.f[i - 1] + u * (d.f[i] - d.f[i - 1]);
    const Fm = Math.max(...L.ringer.traza['2'].f);        // se escala contra el mejor caso
    const h = F / Fm; ult_h = h;
    // el ventrículo se acorta de verdad: 1 de fuerza = 14 % más corto
    ven.scale.set(1 + .09 * h, 1.25 - .19 * h, .95 + .09 * h);
    ap.position.y = -.046 + .012 * h;
    aur.scale.set(1.25 - .1 * h, .72 + .14 * h, 1.1 - .08 * h);
    // la palanca gira lo que tira el hilo
    pivote.rotation.z = -.42 * h;
    const pp = new T.Vector3(.148, 0, -.016).applyEuler(pivote.rotation).add(pivote.position);
    hilo.pon([[-.015, .07, 0], [-.01, .2, .02], [.09, .3, .09], [pp.x - .13, pp.y, pp.z]]);
    // el tambor gira y la plumilla raya el papel
    const vuelta = (t - t0) / (dur * 3.4);
    tambor.rotation.y = -vuelta * Math.PI * 2;
    tex.offset.x = vuelta;
    pinta((vuelta % 1), h);
    // el líquido baja despacio y se rellena
    dentro.scale.y = .55 + .45 * (1 - ((t - t0) / 26 % 1));
    dentro.position.y = .5 - .06 * (1 - dentro.scale.y);
  }

  const tambRot = () => {};
  let ult_h = 0;
  raiz.userData = {mira: new T.Vector3(.05, .28, 0), dist: 1.75,
    medida: () => ({liquido: CLAVE[cual][1], cao: CLAVE[cual][0], altura: ult_h, palanca: pivote.rotation.z})};
  return {raiz, paso, ficha, mandos, clic: e => { const b = e.target.closest('[data-liq]'); if (b) { elige(+b.dataset.liq); return true; } }, tambRot};
}

// 1962-1978 · Shimomura, y Allen y Blinks
function escenaAequorina() {
  const raiz = new T.Group();
  const acero = mat(0xb6bcc2, {rug: .28, met: .9}), negro = mat(0x15161a, {rug: .45}),
        agua = mat(0x2b5f6b, {rug: .08, op: .5}), vidrio = mat(0xcfe3e8, {rug: .05, op: .22});

  // --- el fregadero del laboratorio, con agua de mar
  raiz.add(caja(.62, .05, .46, acero, [-.42, 0, 0]));
  const seno = caja(.44, .17, .3, acero, [-.42, -.085, 0]);
  raiz.add(seno);
  const nivel = caja(.42, .001, .28, agua, [-.42, -.045, 0]);
  raiz.add(nivel);
  raiz.add(cil(.012, .012, .16, acero, [-.42, .12, -.16]));            // el grifo
  raiz.add(cil(.01, .01, .07, acero, [-.42, .195, -.12], [Math.PI / 2, 0, 0]));
  // el vaso con el extracto de medusa
  const vaso = cil(.045, .04, .09, vidrio, [-.12, .09, .06]);
  const extr = cil(.04, .036, .05, mat(0xd8d2a8, {rug: .2, op: .7}), [-.12, .07, .06]);
  raiz.add(vaso, extr);
  // el destello: una luz azul que de verdad ilumina la escena
  const luzF = new T.PointLight(0x7fd2ff, 0, 1.6, 2); luzF.position.set(-.42, -.02, 0);
  raiz.add(luzF);
  const brillo = esf(.1, new T.MeshBasicMaterial({color: 0x9fe0ff, transparent: true, opacity: 0}), [-.42, -.03, 0]);
  raiz.add(brillo);

  // --- el montaje de Allen y Blinks: trabécula, guía de luz y fotomultiplicador
  raiz.add(caja(.56, .04, .4, negro, [.42, 0, 0]));
  const bano = cil(.07, .07, .06, vidrio, [.3, .05, 0]);
  raiz.add(bano, cil(.064, .064, .045, mat(0xa8c8cc, {rug: .1, op: .45}), [.3, .045, 0]));
  // la trabécula: un hilito de músculo entre dos ganchos
  const tra = cil(.004, .004, .055, mat(0xb05a58, {rug: .62}), [.3, .05, 0], [0, 0, Math.PI / 2]);
  raiz.add(tra);
  raiz.add(cil(.002, .002, .03, acero, [.272, .05, 0], [0, 0, Math.PI / 2]));
  raiz.add(cil(.002, .002, .03, acero, [.328, .05, 0], [0, 0, Math.PI / 2]));
  // la guía de luz de lucita, que lleva el brillo al detector
  const gcam = new T.CatmullRomCurve3([new T.Vector3(.3, .012, 0), new T.Vector3(.36, -.01, 0),
    new T.Vector3(.46, -.01, 0), new T.Vector3(.54, .03, 0)]);
  raiz.add(pieza(new T.TubeGeometry(gcam, 30, .013, 12), mat(0xdfe9ec, {rug: .12, op: .55})));
  // el tubo fotomultiplicador
  raiz.add(cil(.035, .035, .13, negro, [.58, .085, 0]));
  raiz.add(cil(.038, .038, .012, acero, [.58, .025, 0]));
  // el transductor de fuerza, por el otro lado
  raiz.add(caja(.05, .04, .04, negro, [.21, .05, 0]));
  // la pantalla con las dos curvas
  const pant = panel(420, 260, 2); pant.scale.setScalar(.52);
  pant.position.set(.42, .36, -.22); raiz.add(pant);
  pant.limpia('#0d1116');

  const rot = (t, p, an = 340) => { const s = cartel(t, {ancho: an, alto: 52, px: 30}); s.position.set(...p); s.scale.multiplyScalar(1); raiz.add(s); return s; };
  rot('Fregadero con agua de mar', [-.42, .17, 0], 520);
  rot('Extracto de medusa', [-.12, .19, .06], 420);
  rot('Trabécula con aequorina', [.3, .13, 0], 480);
  rot('Guía de luz', [.46, -.07, 0], 280);
  rot('Fotomultiplicador', [.6, .19, 0], 400);
  rot('Transductor de fuerza', [.18, .13, 0], 460);

  let fase = 0, t0 = -1, ultimo = 0;
  const ficha = () => `<h2>1962 · La medusa que midió el calcio</h2>
    <p class="n">Cómo empezó</p>
    <p>Shimomura tiró el extracto sobrante de medusa en un fregadero con agua de mar. Soltó un destello azul. Como la composición del agua de mar se conoce, dedujo enseguida cuál de sus iones lo causaba: el calcio. Aquel verano procesaron unas diez mil medusas para sacar unos pocos miligramos.</p>
    <p class="n">Cómo se comprobó que era el calcio</p>
    <p>Se le añadió EDTA, que atrapa calcio. El brillo se apagó. Se devolvió calcio y volvió. No es que brille con el agua salada: brilla con ese ion.</p>
    <p class="n">Cómo se usó en el músculo</p>
    <p>Allen y Blinks, en 1978, inyectaron aequorina en trabéculas de corazón de rana. Un tubo de lucita lleva el poco brillo que sale hasta un fotomultiplicador, y por el otro lado un transductor mide la fuerza. Así se ve el orden: primero la electricidad, después el calcio, al final la fuerza.</p>
    <p class="n">Lo que enseña la pantalla</p>
    <p>En azul, la luz que daría la aequorina. En rojo, el calcio de verdad de mi modelo. <b>No son la misma curva:</b> la luz va con el calcio elevado a 2,5, así que el pico sale exagerado y los valores bajos casi no se ven. Por eso hubo que calibrarla antes de creerle una cifra.</p>
    <dl><dt>Calcio en reposo</dt><dd>${nf(L.latido.ca[0], 3)} µM</dd>
    <dt>Calcio en el pico</dt><dd>${nf(Math.max(...L.latido.ca), 2)} µM</dd>
    <dt>La luz, en cambio</dt><dd>sube ${nf(Math.max(...L.latido.luz), 0)} veces</dd></dl>`;

  const mandos = () => `<p class="n">Las dos partes del descubrimiento</p>
    <div id="labsel"><button data-ae="0" ${!fase ? 'class="sel"' : ''}>El destello del fregadero</button><button data-ae="1" ${fase ? 'class="sel"' : ''}>La trabécula que late</button></div>`;

  function dibuja(frac) {
    const d = L.latido, n = d.t.length, g = pant.g, A = pant.an, H = pant.al;
    g.fillStyle = '#0d1116'; g.fillRect(0, 0, A, H);
    g.strokeStyle = '#2b3542'; g.lineWidth = 1;
    for (let i = 1; i < 4; i++) { g.beginPath(); g.moveTo(30, 18 + i * (H - 54) / 4); g.lineTo(A - 10, 18 + i * (H - 54) / 4); g.stroke(); }
    const hasta = Math.max(2, Math.floor(frac * n));
    const T1 = d.t[n - 1], x = i => 30 + d.t[i] / T1 * (A - 44), y = (v, mx) => H - 30 - v / mx * (H - 54);
    const mxL = Math.max(...d.luz), mxC = Math.max(...d.ca);
    for (const [arr, mx, col] of [[d.luz, mxL, '#7fd2ff'], [d.ca, mxC, '#ff6b6b']]) {
      g.strokeStyle = col; g.lineWidth = 2.4; g.beginPath();
      for (let i = 0; i < hasta; i++) (i ? g.lineTo : g.moveTo).call(g, x(i), y(arr[i], mx));
      g.stroke();
    }
    g.font = '600 15px system-ui'; g.textAlign = 'left';
    g.fillStyle = '#7fd2ff'; g.fillText('luz de la aequorina', 34, 22);
    g.fillStyle = '#ff6b6b'; g.fillText('calcio real', 34, 44);
    g.fillStyle = '#6d7885'; g.font = '500 13px system-ui';
    g.fillText('cada una a su propia escala: lo que se compara es la forma', 34, 64);
    g.fillStyle = '#8c98a6'; g.font = '600 15px system-ui';
    g.textAlign = 'right'; g.fillText(Math.round(T1) + ' ms', A - 12, H - 10);
    pant.tex.needsUpdate = true;
  }
  dibuja(1);

  function paso(t) {
    if (t0 < 0) t0 = t;
    const u = (t - t0) % 4 / 4;
    if (!fase) {
      // el destello: el extracto cae y el agua se enciende
      const cae = u < .3 ? u / .3 : 1;
      vaso.position.set(-.12 - .3 * cae, .09 + .05 * Math.sin(cae * Math.PI) - .1 * cae, .06 - .06 * cae);
      extr.position.copy(vaso.position).y -= .02;
      vaso.rotation.z = cae * 1.9; extr.rotation.z = cae * 1.9;
      extr.scale.y = 1 - .8 * cae;
      const b = u > .3 ? Math.exp(-(u - .3) * 7) : 0;
      luzF.intensity = b * 2.6; brillo.material.opacity = b * .5;
      brillo.scale.setScalar(.6 + b * .7);
    } else {
      luzF.intensity = 0; brillo.material.opacity = 0;
      vaso.position.set(-.12, .09, .06); extr.position.set(-.12, .07, .06);
      vaso.rotation.z = extr.rotation.z = 0; extr.scale.y = 1;
      // la trabécula se acorta con la fuerza calculada, y el detector ve la luz
      const d = L.latido, ms = u * d.t[d.t.length - 1];
      let i = 1; while (i < d.t.length - 1 && d.t[i] < ms) i++;
      const F = d.f[i], lz = d.luz[i] / Math.max(...d.luz);
      tra.scale.y = 1 - .16 * F / Math.max(...d.f);
      tra.material.color.setRGB(.69 + .2 * lz, .35, .34 + .3 * lz);
      luzF.position.set(.3, .05, 0); luzF.intensity = lz * .55;
      if (Math.abs(u - ultimo) > .02) { dibuja(u); ultimo = u; }
    }
  }
  raiz.userData = {mira: new T.Vector3(0, .05, 0), dist: 2.1};
  return {raiz, paso, ficha, mandos,
    vista: () => fase ? {mira: new T.Vector3(.4, .08, 0), dist: 1.25} : {mira: new T.Vector3(-.34, 0, 0), dist: 1.3},
    clic: e => { const b = e.target.closest('[data-ae]'); if (b) { fase = +b.dataset.ae; t0 = -1; return true; } }};
}

// 1993 · Cheng, Lederer y Cannell: el confocal y las chispas
function escenaConfocal() {
  const raiz = new T.Group();
  const negro = mat(0x101216, {rug: .4}), acero = mat(0xaab0b8, {rug: .25, met: .9}),
        vidrio = mat(0xcfe3e8, {rug: .05, op: .25});

  raiz.add(caja(1.1, .04, .7, negro, [0, -.02, 0]));                 // la mesa antivibratoria
  for (const x of [-.48, .48]) for (const z of [-.28, .28]) raiz.add(cil(.03, .034, .18, acero, [x, -.13, z]));

  // el brazo del microscopio
  raiz.add(caja(.12, .5, .14, negro, [-.02, .25, -.2]));
  raiz.add(caja(.24, .07, .2, negro, [.06, .46, -.14]));
  // el objetivo 40x, apuntando hacia abajo a la célula
  const obj = cil(.022, .034, .11, acero, [.12, .13, 0]);
  raiz.add(obj, cil(.036, .036, .016, negro, [.12, .195, 0]));
  raiz.add(cil(.014, .014, .006, vidrio, [.12, .076, 0]));

  // la platina y el cubreobjetos con la célula
  raiz.add(caja(.34, .012, .26, acero, [.12, .04, 0]));
  raiz.add(caja(.17, .002, .1, vidrio, [.12, .048, 0]));
  // la célula: un ladrillo largo con sus estrías cada 1,9 µm
  const cel = caja(.15, .013, .032, mat(0x7a2f36, {rug: .55, op: .92}), [.12, .056, 0]);
  raiz.add(cel);
  const EST = 19;
  for (let i = 0; i < EST; i++) {
    const z = (i / (EST - 1) - .5) * .145;
    raiz.add(caja(.0012, .0135, .031, mat(0x5c2027, {rug: .6}), [.12 + z, .056, 0]));
  }
  // el láser, el espejo dicroico y el detector
  raiz.add(caja(.14, .05, .05, mat(0x1d4f8a, {rug: .4}), [-.34, .3, .14]));
  const rayo = cil(.0025, .0025, .49, new T.MeshBasicMaterial({color: 0x4aa8ff, transparent: true, opacity: .75}), [-.1, .3, .07], [Math.PI / 2, 0, Math.PI / 2 - .29]);
  const baja = cil(.0025, .0025, .17, new T.MeshBasicMaterial({color: 0x4aa8ff, transparent: true, opacity: .6}), [.12, .215, 0]);
  raiz.add(rayo, baja);
  const dicro = caja(.002, .07, .07, mat(0x9fd9c0, {rug: .05, op: .45}), [.12, .3, 0], [0, 0, Math.PI / 4]);
  raiz.add(dicro);
  raiz.add(cil(.0025, .0025, .16, new T.MeshBasicMaterial({color: 0x6bff9e, transparent: true, opacity: .6}), [.12, .39, 0]));
  raiz.add(cil(.03, .03, .05, negro, [.12, .49, 0]));                 // el agujero de aguja
  raiz.add(caja(.06, .06, .08, negro, [.12, .56, 0]));                // el detector

  // la chispa: una bola de luz en la célula
  const chis = esf(.012, new T.MeshBasicMaterial({color: 0x9bffd0, transparent: true, opacity: 0}), [.12, .056, 0]);
  raiz.add(chis);
  const luzC = new T.PointLight(0x9bffd0, 0, .4, 2); raiz.add(luzC);

  // la pantalla con el barrido de línea
  const pant = panel(430, 300, 2); pant.scale.setScalar(.62);
  pant.position.set(-.46, .46, -.3); pant.rotation.y = .42; raiz.add(pant);

  const rot = (t, p, an = 340) => { const s = cartel(t, {ancho: an, alto: 52, px: 30}); s.position.set(...p); s.scale.multiplyScalar(1); raiz.add(s); return s; };
  rot('Láser de 488 nm', [-.34, .36, .14], 380);
  rot('Espejo dicroico', [.12, .26, .11], 360);
  rot('Objetivo 40x', [.21, .14, 0], 300);
  rot('Célula con fluo-3', [.12, .005, .07], 400);
  rot('Agujero de aguja', [.23, .49, 0], 380);
  rot('Detector', [.12, .63, 0], 240);

  let modo = 0, t0 = -1, ult = -1;
  const C = L.chispa;

  const vis = () => modo === 1 ? C.lado : C.centro;
  const ficha = () => `<h2>1993 · La chispa de calcio</h2>
    ${modo < 2 ? `<dl><dt>Ancho que ve el microscopio</dt><dd>${nf(vis().ancho)} µm</dd>
    <dt>Brillo del pico</dt><dd>${nf(vis().pico)} veces el reposo</dd>
    <dt>Duración</dt><dd>${nf(vis().dura, 0)} ms</dd></dl>
    <p>${modo ? 'Es <b>la misma chispa</b>. El láser pasa a 0,5 µm de lado y 0,75 µm de altura: no toca el centro brillante, y por eso se ve más apagada, más ancha y más lenta.' : 'El láser pasa justo por el centro. Prueba a moverlo a un lado: la chispa no cambia, lo que se ve sí.'}</p>` : `<p>Tres segundos de una célula en reposo. Cada mancha es una chispa en un sitio y un momento al azar. Las apagadas son chispas que el láser rozó.</p>`}
    <p class="n">Cómo se monta</p>
    <p>La célula lleva un colorante que brilla más cuando agarra calcio. Entra luz azul por el objetivo, el colorante devuelve luz verde y el espejo dicroico las separa. El agujero de aguja quita casi todo lo que no viene del plano enfocado.</p>
    <p class="n">Qué se mide</p>
    <p>El láser recorre <b>una sola línea</b>, una y otra vez. Cada pasada es una fila de la imagen: a lo ancho, la posición; hacia abajo, el tiempo.</p>
    <p class="n">Contra lo medido</p>
    <dl><dt>Mi modelo, promedio con el láser al azar</dt><dd>${nf(C.pob.pico)} veces · ${nf(C.pob.ancho)} µm · ${nf(C.pob.dura, 0)} ms</dd>
    <dt>Rata adulta (Zhang 2013)</dt><dd>1,63 veces · 1,74 µm · 26 ms</dd>
    <dt>Células humanas cultivadas de células madre (Zhang 2013)</dt><dd>1,64 veces · 2,31 µm · 31 ms</dd></dl>
    <p>El ancho promedio va de 1,8 a 2,6 µm según qué valores publicados se usen, contando las chispas que pasan de 1,3 veces el reposo.</p>
    <p class="n">Lo que sigue sin cuadrar</p>
    <p>Por el centro exacto, el modelo da de 1,2 a 1,7 µm, y las chispas brillantes medidas en rata rondan 2. Es un problema abierto desde 1998: las explicaciones propuestas son varios grupos de canales a la vez o un calcio que se reparte de otra forma dentro de la célula.</p>`;

  const mandos = () => `<p class="n">Por dónde pasa el láser</p>
    <div id="labsel">${['Por el centro', 'Por un lado', 'El barrido entero'].map((t, i) => `<button data-cf="${i}" ${modo === i ? 'class="sel"' : ''}>${t}</button>`).join('')}</div>`;

  // la imagen de la chispa: posición abajo, tiempo a la derecha
  function pintaChispa(hasta) {
    const g = pant.g, A = pant.an, H = pant.al, im = vis().im, nt = im.length, nx = im[0].length;
    g.fillStyle = '#07090c'; g.fillRect(0, 0, A, H);
    const x0 = 42, y0 = 26, an = A - x0 - 14, al = H - y0 - 34;
    const mx = C.centro.pico;            // misma escala en las dos vistas, para poder comparar
    for (let i = 0; i < Math.min(nt, hasta); i++) for (let j = 0; j < nx; j++) {
      const v = Math.max(0, (im[i][j] - 1) / (mx - 1));
      // escala de color: negro -> verde -> blanco, como la que usaban
      g.fillStyle = `rgb(${Math.round(255 * Math.max(0, v * 1.7 - .7))},${Math.round(255 * Math.min(1, v * 1.5))},${Math.round(255 * Math.max(0, v * 1.4 - .45))})`;
      g.fillRect(x0 + j / nx * an, y0 + i / nt * al, an / nx + .7, al / nt + .7);
    }
    g.strokeStyle = '#3a4450'; g.strokeRect(x0, y0, an, al);
    g.fillStyle = '#9aa6b4'; g.font = '600 15px system-ui'; g.textAlign = 'center';
    g.fillText('posición a lo largo de la línea  ·  ' + nf(nx * C.paso_x, 1) + ' µm', x0 + an / 2, H - 12);
    g.save(); g.translate(16, y0 + al / 2); g.rotate(-Math.PI / 2);
    g.fillText('tiempo · ' + nf(nt * C.paso_t, 0) + ' ms', 0, 0); g.restore();
    pant.tex.needsUpdate = true;
  }
  function pintaLinea() {
    const g = pant.g, A = pant.an, H = pant.al, im = L.linea.im, nt = im.length, nx = im[0].length;
    g.fillStyle = '#07090c'; g.fillRect(0, 0, A, H);
    const x0 = 42, y0 = 26, an = A - x0 - 14, al = H - y0 - 34;
    for (let i = 0; i < nt; i++) for (let j = 0; j < nx; j++) {
      const v = Math.max(0, Math.min(1, (im[i][j] - 1) / 1.1));
      g.fillStyle = `rgb(${Math.round(255 * Math.max(0, v * 1.7 - .8))},${Math.round(255 * Math.min(1, v * 1.4))},${Math.round(255 * Math.max(0, v * 1.3 - .5))})`;
      g.fillRect(x0 + j / nx * an, y0 + i / nt * al, an / nx + .8, al / nt + .8);
    }
    g.strokeStyle = '#3a4450'; g.strokeRect(x0, y0, an, al);
    g.fillStyle = '#9aa6b4'; g.font = '600 15px system-ui'; g.textAlign = 'center';
    g.fillText(L.linea.um + ' µm de célula', x0 + an / 2, H - 12);
    g.save(); g.translate(16, y0 + al / 2); g.rotate(-Math.PI / 2);
    g.fillText(L.linea.s + ' s', 0, 0); g.restore();
    pant.tex.needsUpdate = true;
  }

  function paso(t) {
    if (t0 < 0) { t0 = t; ult = -1; }
    const u = (t - t0) % 5 / 5;
    // el láser barre la misma línea una y otra vez
    const s = (t * 3.1 % 1 - .5) * .145;
    baja.position.x = .12 + s; chis.position.x = .12 + (modo === 2 ? s : 0);
    rayo.material.opacity = .55 + .25 * Math.sin(t * 9);
    baja.position.z = modo === 1 ? .012 : 0;
    if (modo < 2) {
      // una chispa: crece y se apaga con el perfil calculado
      const im = C.centro.im, nt = im.length, k = Math.min(nt - 1, Math.floor(u * nt * 1.8));
      const v = (im[k][C.x0] - 1) / (C.centro.pico - 1);
      chis.material.opacity = Math.max(0, v) * .85;
      chis.scale.setScalar(.5 + 1.5 * Math.max(0, v));
      luzC.position.copy(chis.position); luzC.intensity = Math.max(0, v) * .5;
      const h = Math.floor(u * nt * 1.8);
      if (h !== ult) { pintaChispa(h); ult = h; }
    } else {
      chis.material.opacity = .25 + .2 * Math.sin(t * 6); chis.scale.setScalar(.8);
      luzC.intensity = .12;
      if (ult !== -2) { pintaLinea(); ult = -2; }
    }
  }
  raiz.userData = {mira: new T.Vector3(.02, .2, 0), dist: 1.7};
  return {raiz, paso, ficha, mandos,
    vista: () => modo === 2 ? {mira: new T.Vector3(-.1, .3, 0), dist: 1.25} : {mira: new T.Vector3(.08, .2, 0), dist: 1.6},
    clic: e => { const b = e.target.closest('[data-cf]'); if (b) { modo = +b.dataset.cf; t0 = -1; ult = -1; return true; } }};
}

// La célula por dentro: de dónde sale ese calcio
function escenaCelula() {
  const raiz = new T.Group();
  const memb = mat(0xd9b06a, {rug: .5, op: .14, lado: 1}),
        reti = mat(0x6f8fb5, {rug: .45, op: .55, lado: 1});

  // un trozo de célula: la membrana con su túbulo metido hacia dentro
  const cuerpo = caja(.9, .34, .34, memb, [0, .17, 0]);
  raiz.add(cuerpo);
  // el túbulo T: un tubo que entra desde la superficie
  raiz.add(cil(.028, .028, .3, memb, [-.1, .19, 0]));
  // el depósito (retículo) pegado al túbulo
  const dep = caja(.2, .1, .22, reti, [.07, .19, 0]);
  raiz.add(dep);
  // los canales L en el túbulo y los de suelta en el depósito
  const canL = [], canR = [];
  for (let i = 0; i < 6; i++) {
    const a = i / 6 * Math.PI * 2;
    const c = cil(.009, .009, .016, mat(0x2f8f6b, {rug: .3}), [-.1 + Math.cos(a) * .03, .19 + Math.sin(a) * .06, Math.sin(a) * .03], [0, 0, Math.PI / 2]);
    raiz.add(c); canL.push(c);
  }
  for (let i = 0; i < 8; i++) {
    const c = esf(.011, mat(0xb5522f, {rug: .35}), [-.035, .19 + (i % 4 - 1.5) * .025, (i < 4 ? -1 : 1) * .05]);
    raiz.add(c); canR.push(c);
  }
  // los filamentos que se acortan
  const fil = [];
  for (let i = 0; i < 5; i++) {
    const f = cil(.006, .006, .5, mat(0x9a4a52, {rug: .55}), [.26, .09 + i * .035, (i - 2) * .05], [0, 0, Math.PI / 2]);
    raiz.add(f); fil.push(f);
  }
  // el calcio: puntos que se mueven de verdad, de donde salen a donde van
  const N = 420;
  const pg = new T.BufferGeometry(); const pos = new Float32Array(N * 3);
  pg.setAttribute('position', new T.BufferAttribute(pos, 3));
  const pts = new T.Points(pg, new T.PointsMaterial({color: 0x7fe8ff, size: .017, transparent: true, opacity: .95}));
  raiz.add(pts);
  const P = Array.from({length: N}, () => ({x: 0, y: 0, z: 0, v: 0, de: 0}));

  const pant = panel(420, 260, 2); pant.scale.setScalar(.6);
  pant.position.set(0, .62, -.16); raiz.add(pant);

  const rot = (t, p, an = 340) => { const s = cartel(t, {ancho: an, alto: 52, px: 30}); s.position.set(...p); s.scale.multiplyScalar(1); raiz.add(s); return s; };
  rot('Túbulo T', [-.1, .38, 0], 240);
  rot('Canales L', [-.22, .27, .1], 280);
  rot('Depósito de calcio', [.07, .3, .13], 440);
  rot('Puertas de suelta', [-.02, .08, .14], 420);
  rot('Filamentos', [.33, .25, 0], 280);

  let t0 = -1, ult = -1;
  const d = L.latido, mxC = Math.max(...d.ca), mxF = Math.max(...d.f);

  const ficha = () => `<h2>De dónde sale el calcio</h2>
    <p class="n">Cómo se encadena</p>
    <p>El impulso abre los canales L del túbulo. Entra <b>poco</b> calcio. Ese poco llega a las puertas del depósito y las abre, y el depósito suelta mucho más. Ese calcio agarra los filamentos y la célula se acorta.</p>
    <p class="n">Qué se mide aquí</p>
    <dl><dt>Lo que entra de fuera, en todo el latido</dt><dd>${nf(d.area.jCaL, 1)} µM</dd>
    <dt>Lo que suelta el depósito</dt><dd>${nf(d.area.jRel, 1)} µM</dd>
    <dt>Ganancia</dt><dd>${nf(d.area.ganancia)} veces</dd>
    <dt>Calcio en el pico</dt><dd>${nf(mxC)} µM, desde ${nf(d.ca[0], 3)} en reposo</dd></dl>
    <p class="n">Un error que tuve que corregir</p>
    <p>La ganancia se mide con <b>todo</b> el calcio que pasa en el latido, no con los picos. Comparando picos salía 14 veces, que es falso: el depósito suelta de golpe y el canal gotea más tiempo. Por áreas sale ${nf(d.area.ganancia)}, que es lo que coincide con la cuenta ya comprobada.</p>
    <p class="n">Cómo se supo</p>
    <p>Cerrando el canal L: si no entra ese poco, el depósito no suelta nada. Eso es lo que enseña que el gatillo es el que manda, no la cantidad.</p>
    <p class="n">Qué es cálculo y qué no</p>
    <p>El calcio, el voltaje y los flujos salen del modelo de ten Tusscher y Panfilov de 2006, una célula de ventrículo humano. La fuerza es un añadido mío, de primer orden sobre la troponina: sirve para ver el orden de los sucesos, no para dar kilos.</p>`;

  const mandos = () => `<p class="n">Mira el orden</p><p class="n">Primero la raya verde (entra poco), después la naranja (suelta mucho), al final la roja (se acorta).</p>`;

  function dibuja(frac) {
    const g = pant.g, A = pant.an, H = pant.al, n = d.t.length;
    g.fillStyle = '#0d1116'; g.fillRect(0, 0, A, H);
    const hasta = Math.max(2, Math.floor(frac * n)), T1 = d.t[n - 1];
    const x = i => 34 + d.t[i] / T1 * (A - 48), y = (v, mx) => H - 30 - v / mx * (H - 56);
    const S = [[d.jcal, Math.max(...d.jcal), '#5fe3a1', 'entra por el canal'],
               [d.jrel, Math.max(...d.jrel), '#ffa95f', 'suelta el depósito'],
               [d.f, mxF, '#ff6b6b', 'fuerza']];
    g.strokeStyle = '#2b3542'; g.beginPath(); g.moveTo(34, H - 30); g.lineTo(A - 14, H - 30); g.stroke();
    for (const [arr, mx, col] of S) {
      g.strokeStyle = col; g.lineWidth = 2.3; g.beginPath();
      for (let i = 0; i < hasta; i++) (i ? g.lineTo : g.moveTo).call(g, x(i), y(arr[i], mx));
      g.stroke();
    }
    g.font = '600 14px system-ui'; g.textAlign = 'left';
    S.forEach(([, , col, lab], i) => { g.fillStyle = col; g.fillText(lab, 38, 18 + i * 17); });
    g.fillStyle = '#8c98a6'; g.textAlign = 'right'; g.fillText(Math.round(T1) + ' ms', A - 14, H - 12);
    pant.tex.needsUpdate = true;
  }
  dibuja(1);

  function paso(t) {
    if (t0 < 0) { t0 = t; ult = -1; }
    const u = (t - t0) % 6 / 6, ms = u * d.t[d.t.length - 1];
    let i = 1; while (i < d.t.length - 1 && d.t[i] < ms) i++;
    const jc = d.jcal[i] / Math.max(...d.jcal), jr = d.jrel[i] / Math.max(...d.jrel), F = d.f[i] / mxF;
    // los canales se abren de verdad cuando el flujo sube
    canL.forEach((c, k) => { c.scale.y = 1 + 1.4 * jc; c.material.emissive.setRGB(0, jc * .8, jc * .5); c.material.emissiveIntensity = jc; });
    canR.forEach(c => { c.scale.setScalar(1 + .8 * jr); c.material.emissive.setRGB(jr, jr * .35, 0); c.material.emissiveIntensity = jr; });
    // los filamentos se acortan con la fuerza
    fil.forEach((f, k) => { f.scale.y = 1 - .17 * F; f.position.x = .26 - .04 * F; });
    dep.scale.set(1 - .12 * jr, 1, 1 - .12 * jr);
    // el calcio se mueve: unos entran por el canal, la mayoría sale del depósito
    for (let k = 0; k < N; k++) {
      const p = P[k];
      if (p.v <= 0) {
        const delDep = Math.random() < .82;
        if ((delDep ? jr : jc) < .06 + Math.random() * .5) continue;
        p.de = delDep ? 1 : 0;
        p.x = delDep ? -.035 : -.1; p.y = .19 + (Math.random() - .5) * .1; p.z = (Math.random() - .5) * .1;
        p.v = 1;
      }
      p.v -= .018; p.x += .004 + Math.random() * .004; p.y += (Math.random() - .5) * .004;
      p.z += (Math.random() - .5) * .004;
      pos[k * 3] = p.x; pos[k * 3 + 1] = p.y; pos[k * 3 + 2] = p.z;
    }
    pg.attributes.position.needsUpdate = true;
    pts.material.opacity = .25 + .7 * Math.max(jc, jr);
    const h = Math.floor(u * 60);
    if (h !== ult) { dibuja(u); ult = h; }
  }
  raiz.userData = {mira: new T.Vector3(0, .2, 0), dist: 1.9};
  return {raiz, paso, ficha, mandos, clic: () => false};
}

// ---------------------------------------------------------------- el visor del laboratorio
const EXP = [
  {id: 'ringer', t: '1883 · El corazón de rana', s: 'Ringer descubre que sin calcio no hay latido', f: escenaRinger},
  {id: 'aequorina', t: '1962 · La medusa', s: 'Shimomura saca de una medusa la forma de ver el calcio', f: escenaAequorina},
  {id: 'confocal', t: '1993 · La chispa', s: 'Cheng ve el calcio salir de un grupo de canales', f: escenaConfocal},
  {id: 'celula', t: 'La célula hoy', s: 'Poco calcio entra y abre el depósito', f: escenaCelula},
];

export function abreLab(stage, guide, salir) {
  const cont = document.createElement('div');
  cont.id = 'lab'; cont.style.cssText = 'position:absolute;inset:0;background:#07090c';
  stage.appendChild(cont);

  const R = new T.WebGLRenderer({antialias: true, powerPreference: 'high-performance'});
  R.setPixelRatio(Math.min(2, devicePixelRatio)); R.outputColorSpace = T.SRGBColorSpace;
  R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.15;
  cont.appendChild(R.domElement);
  R.domElement.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;display:block';

  const esc = new T.Scene();
  esc.background = new T.Color(0x0a0d11);
  esc.fog = new T.Fog(0x0a0d11, 2.4, 6);
  const cam = new T.PerspectiveCamera(42, 1, .02, 40);
  const ctl = new OrbitControls(cam, R.domElement);
  ctl.enableDamping = true; ctl.dampingFactor = .09;

  esc.add(new T.HemisphereLight(0xcfe0ff, 0x241a16, .85));
  const key = new T.DirectionalLight(0xfff2e0, 2.1); key.position.set(-1.4, 2, 1.6); esc.add(key);
  const fill = new T.DirectionalLight(0x9fc2ff, .75); fill.position.set(1.8, .8, -1.2); esc.add(fill);
  // el suelo, para que las piezas no floten en el vacío
  const suelo = pieza(new T.CircleGeometry(4, 48), mat(0x14181d, {rug: .95}), [0, -.33, 0], [-Math.PI / 2, 0, 0]);
  esc.add(suelo);

  let act = null, grupo = null, i0 = 0, vivo = true, t0 = performance.now();

  // pone la cámara donde se ve bien lo que se está explicando
  function coloca(u) {
    cam.position.set(u.mira.x + u.dist * .55, u.mira.y + u.dist * .42, u.mira.z + u.dist * .85);
    ctl.target.copy(u.mira); ctl.update();
  }

  function pon(k) {
    if (grupo) { esc.remove(grupo); grupo.traverse(o => { o.geometry?.dispose?.(); }); }
    i0 = k; act = EXP[k].f(); grupo = act.raiz; esc.add(grupo);
    coloca(act.vista?.() ?? grupo.userData);
    t0 = performance.now();
    pinta();
  }

  // Solo reescribe el panel. NO rehace la escena: si la rehiciera, se perdería
  // el líquido o la vista que acaba de elegir el usuario.
  function pinta() {
    guide.innerHTML = `<div id="labtop">${EXP.map((e, j) => `<button data-exp="${j}" ${j === i0 ? 'class="sel"' : ''}>${e.t}</button>`).join('')}</div>` +
      act.mandos() + act.ficha() +
      `<p class="n">Arrastra para girar. Rueda para acercarte.</p><div id="nav"><button id="labsal">Volver al cuerpo</button></div>`;
  }

  guide.addEventListener('click', e => {
    const b = e.target.closest('[data-exp]');
    if (b) return pon(+b.dataset.exp);
    if (e.target.id === 'labsal') return salir();
    if (act?.clic(e)) { pinta(); const v = act.vista?.(); if (v) coloca(v); }
  });

  function medida() {
    const w = stage.clientWidth, h = stage.clientHeight;
    R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix();
  }
  const ro = new ResizeObserver(medida); ro.observe(stage); medida();

  function bucle() {
    if (!vivo) return;
    requestAnimationFrame(bucle);
    const t = (performance.now() - t0) / 1000;
    act?.paso(t); ctl.update(); R.render(esc, cam);
  }
  pon(0); bucle();

  return {
    cierra() { vivo = false; ro.disconnect(); ctl.dispose(); R.dispose(); cont.remove(); },
    ve: k => pon(k),
    mide: () => grupo?.userData?.medida?.() ?? null,
  };
}
