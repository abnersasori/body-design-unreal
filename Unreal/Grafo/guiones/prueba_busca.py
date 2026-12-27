# Preguntas con respuesta conocida: dice cuántas acierta el buscador. Python 3.13.
import sys
from busca import Buscador
sys.stdout.reconfigure(encoding='utf8'); B = Buscador(); P = [  # pregunta, id esperado
 ('¿dónde va la arteria renal izquierda?', 'left-renal-artery'), ('¿dónde está la vesícula?', 'gallbladder'), ('¿por dónde pasa el nervio ciático derecho?', 'right-sciatic-nerve'),
 ('vena que devuelve la sangre de las piernas al corazón', 'inferior-vena-cava'), ('hueso del muslo derecho', 'right-femur'), ('¿dónde va el uréter izquierdo?', 'left-ureter'),
 ('nervio que mueve el diafragma, lado izquierdo', 'left-phrenic-nerve'), ('tubo por donde baja la comida al estómago', 'esophagus'), ('¿de dónde sale la arteria femoral profunda izquierda?', 'left-deep-femoral-artery'),
 ('la aorta en el abdomen', 'abdominal-aorta'), ('hueso del talón izquierdo', 'left-calcaneus'), ('¿dónde está el colédoco?', 'common-bile-duct'), ('vena porta', 'hepatic-portal-vein'),
 ('rótula derecha', 'right-patella'), ('¿dónde queda la glándula tiroides?', 'thyroid-gland'), ('hilio del riñón izquierdo', 'hilum-of-left-kidney'), ('arteria que lleva sangre al estómago por la izquierda', 'left-gastric-artery'),
 ('left renal vein', 'left-renal-vein'), ('conducto que lleva los espermatozoides, lado derecho', 'right-deferent-duct'), ('nervio de la visión del ojo izquierdo', 'left-optic-nerve')]
# segunda tanda: escrita después de ajustar los pesos con la primera, para medir de verdad
P2 = [('¿dónde está el bazo?', 'spleen'), ('arteria de la muñeca derecha donde se toma el pulso', 'right-radial-artery'), ('¿qué nervio mueve la lengua? lado izquierdo', 'left-hypoglossal-nerve'), ('¿dónde va la vena renal derecha?', 'right-renal-vein'),
 ('hueso del brazo izquierdo entre el hombro y el codo', 'left-humerus'), ('¿dónde está la arteria que riega el apéndice?', 'appendicular-artery'), ('nervio que sale del túnel del carpo, mano derecha', 'right-median-nerve'), ('¿por dónde pasa la vena ácigos?', 'azygos-vein'),
 ('válvula entre la aurícula y el ventrículo izquierdos', 'anterior-leaflet-of-mitral-valve'), ('¿dónde va el nervio radial izquierdo?', 'left-radial-nerve'), ('tendón de Aquiles derecho', 'right-calcaneal-tendon'), ('¿de dónde sale el tronco celíaco?', 'celiac-trunk'),
 ('conducto que recoge la linfa', 'thoracic-duct'), ('disco entre la cuarta y la quinta lumbar', 'intervertebral-disk-of-fourth-lumbar-vertebra'), ('arteria que irriga la vesícula biliar', 'cystic-artery'), ('bronquio principal izquierdo', 'left-main-bronchus')]
# tercera tanda: escrita después de la última mejora; es la cifra que vale
P3 = [('¿dónde está el páncreas?', 'pancreas'), ('arteria que riega el bazo', 'splenic-artery'), ('nervio que mueve el bíceps izquierdo', 'left-musculocutaneous-nerve'), ('¿dónde va la vena safena mayor derecha?', 'right-great-saphenous-vein'),
 ('hueso de la mejilla izquierda', 'left-zygomatic-bone'), ('vena donde se saca sangre en el codo derecho', 'right-median-cubital-vein'), ('¿por dónde pasa el nervio cubital derecho?', 'right-ulnar-nerve'), ('la bolsa de la orina', 'urinary-bladder'),
 ('vena que recoge la sangre del riñón derecho', 'right-renal-vein'), ('¿dónde va la arteria tibial anterior izquierda?', 'left-anterior-tibial-artery'), ('glándula encima del riñón izquierdo', 'left-adrenal-gland'), ('agujero por donde sale la médula del cráneo', 'foramen-magnum'),
 ('séptima vértebra cervical', 'seventh-cervical-vertebra'), ('músculo de la pantorrilla profundo derecho', 'right-soleus'), ('¿dónde está el cayado de la aorta?', 'arch-of-aorta'), ('lóbulo superior del pulmón derecho', 'upper-lobe-of-right-lung')]
T = [  # tramo, partes que tienen que salir como falta
 ('¿qué falta entre el hilio del riñón y la vejiga?', {'left-renal-pelvis', 'left-ureteropelvic-junction', 'left-ureteric-orifice'}), ('¿qué falta entre el conducto hepático común y el duodeno?', {'common-bile-duct', 'hepatopancreatic-ampulla'}),
 ('¿qué falta entre la arteria poplítea y la arteria tibial posterior del lado derecho?', set()), ('de la vejiga a la uretra', {'internal-urethral-orifice'})]
ok = 0; ini = 0
for i, (q, e) in enumerate(P + P2 + P3):
    if i == len(P): print(f'--- primera tanda: {ok} de {len(P)}'); ini = ok
    if i == len(P + P2): print(f'--- segunda tanda: {ok - ini} de {len(P2)}'); ini = ok
    r = [k for _, k, _ in B.parecidos(q, 5)]; n = r.index(e) + 1 if e in r else 0; ok += n == 1; print('BIEN' if n == 1 else f'puesto {n}' if n else 'NO', '|', q, '|', r[0])
print(f'--- tercera tanda: {ok - ini} de {len(P3)}'); import re
for q, e in T:
    t = B.responde(q); m = re.search(r'Falta por construir: (.*)', t); f = {k for k, v in B.N.items() if m and v['es'] in m[1].split(', ')}; b = e <= f; ok += b; print('BIEN' if b else 'NO', '|', q, '|', m and m[1])
print(f'{ok} de {len(P + P2 + P3) + len(T)}')
