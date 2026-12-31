import json, os, subprocess, sys, wave
D = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/v'; P = '%USERPROFILE%/Documents/Codex/2026-11-26/ha/work/voz-arcotecho'
V = [
 ('h1', 'Este es un cuerpo humano a tamaño real, parado en un estacionamiento. Lo voy a ir abriendo. Hoy vamos a seguir un infarto: qué lo causa, qué le hace al corazón, y cómo termina afectando al pulmón y al riñón.'),
 ('h2', 'El corazón es una bomba. En cada latido expulsa setenta y un mililitros de sangre, y sube la presión hasta ciento veinticuatro. Mira el destello amarillo: es la electricidad que le ordena apretar.'),
 ('c1', '¿Y quién alimenta a la bomba? Estas arterias: las coronarias. Cada una riega su propio pedazo de músculo. Y las vecinas casi nunca alcanzan a reemplazarla.'),
 ('c2', 'Aquí está la causa. En la descendente anterior se rompe una placa de grasa, y encima se forma un coágulo. La arteria queda tapada.'),
 ('c3', 'Todo el músculo que dependía de ella se queda sin sangre. Lo pinto de morado. En este corazón es el cuarenta por ciento del ventrículo izquierdo.'),
 ('t1', 'Acércate al tejido. Este de acá está sano: se enciende, y aprieta. El morado ya no aprieta. En menos de un minuto, en vez de encogerse, se estira.'),
 ('t2', 'Ahora es una carrera entre dos músculos. El sano empuja la sangre hacia afuera. El dañado cede, y se traga una parte de ese empuje. Mientras más grande es la zona morada, más pierde el corazón.'),
 ('n1', 'El resultado: ya no salen setenta y un mililitros, salen sesenta y dos. De todo lo que le entra, antes sacaba el cincuenta y ocho por ciento. Ahora, el treinta y siete.'),
 ('p1', 'Y la sangre que no sale, estorba atrás. Atrás están los pulmones. La presión en sus vasos más finos sube de doce punto siete a quince y medio. Mientras más sube, más líquido se quiere escapar hacia el aire.'),
 ('k1', 'Hacia adelante pasa lo contrario: falta sangre. Al riñón le llegaban casi mil mililitros por minuto. Ahora le llegan unos ochocientos setenta.'),
 ('k2', 'El riñón no sabe que hubo un infarto. Solo siente que le llega menos, y guarda agua y sal. Le sumo doscientos mililitros. El flujo se recupera. Pero mira el pulmón: sube hasta casi dieciocho. El cuerpo se defiende, y lo paga el pulmón.'),
 ('q1', '¿Y cómo se sabe todo esto en una persona viva? Con cuatro ventanas. De cada una te digo cómo se descubrió, y cómo se comprobó que no miente.'),
 ('m1', 'La primera mide la presión. En mil novecientos veintinueve, Werner Forssmann se metió una sonda por una vena del codo. La empujó sesenta y cinco centímetros, y se tomó una radiografía para ver dónde estaba la punta. Estaba dentro de su propio corazón.'),
 ('m2', '¿Cómo saben que mide bien? La comparan con algo que no falla: una columna de líquido. Un metro de agua siempre pesa lo mismo: setenta y cuatro milímetros de mercurio. Si el aparato marca otra cosa, está mal, y se ajusta.'),
 ('m3', 'La segunda usa sonido. En mil novecientos cincuenta y tres, Edler y Hertz pidieron prestado a un astillero un aparato que revisaba metales. El sonido rebota en cada pared, y lo que tarda en volver dice a qué distancia está.'),
 ('m4', '¿Y cómo sabían qué pared era cada eco? Probaron con corazones aislados, y con una aguja puesta adentro. Si la aguja está aquí, su eco tiene que salir aquí. En la nuestra se ve la falla: esta pared se engrosa, y esta no.'),
 ('m5', 'La tercera salió por accidente. En mil novecientos cincuenta y ocho, Mason Sones iba a inyectar contraste en la aorta. La sonda se metió sola en la coronaria derecha. El paciente no sufrió daño, y Sones entendió que se podían ver una por una.'),
 ('m6', 'Así se vería la nuestra. El contraste avanza, llena las ramas, y se corta justo en el coágulo. Lo que falta en la imagen es lo que está tapado.'),
 ('m7', 'La cuarta muestra el músculo muerto. El contraste de la resonancia se queda atrapado donde las células se rompieron, y ahí brilla.'),
 ('m8', 'La prueba fue directa. En mil novecientos noventa y nueve compararon, en perros, lo que brillaba en la imagen con el músculo que de verdad había muerto. La coincidencia fue de cero punto noventa y nueve. Uno sería perfecta.'),
 ('m9', 'Ninguna es perfecta sola. Por eso se cruzan. Si la presión, el sonido, el contraste y la resonancia señalan el mismo pedazo de músculo, entonces sí se puede confiar.'),
 ('z1', 'Ahora, la verdad de este video. Las presiones, los flujos y la zona sin sangre salen de un cálculo sobre esta anatomía. Las cuatro imágenes médicas son simuladas, a partir del mismo corazón. Y faltan los reflejos del cuerpo, como acelerar el pulso. Eso es lo que sigue.'),
]
def dur(k):
    with wave.open(f'{D}/{k}.wav') as w: return w.getnframes() / w.getframerate()
if __name__ == '__main__':
    solo = sys.argv[1:]; L = [json.dumps({'text': t, 'output_file': f'{D}/{k}.wav'}, ensure_ascii=False) for k, t in V if not solo or k in solo]
    r = subprocess.run([P + '/bin/piper/piper.exe', '-m', P + '/voz.onnx', '--json-input', '--length_scale', '1.0', '--noise_scale', '0.5', '--noise_w', '0.6', '--sentence_silence', '0.28', '-q'], input=('\n'.join(L) + '\n').encode(), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS, cwd=P + '/bin/piper')
    if r.returncode: print(r.stderr.decode(errors='replace')[-600:])
    print(' '.join(f'{k}={dur(k):.1f}' for k, _ in V)); print('total', round(sum(dur(k) for k, _ in V), 1), 's')
