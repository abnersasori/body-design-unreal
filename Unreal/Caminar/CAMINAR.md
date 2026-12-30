# Cómo camina el cuerpo, qué se rompe con un derrame y cómo vuelve

26 de diciembre de 2026. Todo lo marcado **[modelo]** sale de nuestra simulación. Lo marcado **[personas]** está medido en gente y lleva su fuente.

## En corto

- Una red pequeña (38 pesos) aprendió a caminar con 16 músculos, sin movimiento grabado y sin reloj. Aguanta 15 s en 22 de 24 pruebas, a 0,71 m/s. **[modelo]**
- Si a un lado le llega solo el 80 % de la orden, se cae en 2 s: 0 de 24. **[modelo]**
- Si vuelve a practicar con esa lesión, camina otra vez: 21 de 24. No recupera su paso; encuentra otro, más lento y desigual. **[modelo]**
- Si además pierde el control de cada músculo por separado, también vuelve, pero no aguanta mucho: 24 de 24 pruebas de 15 s, y se cae al minuto y medio o a los dos minutos y medio si se le deja seguir, porque agota la pierna buena. La pierna dañada se queda con 3 órdenes básicas en vez de 4 o 5, parecido a lo medido en personas. **[modelo]**
- Con el 60 % de la orden también vuelve a caminar: 21 de 24 la mejor de tres redes. Las otras dos se caen más. **[modelo]**

## 1. Por qué caminar es tan complejo

En cada paso el cuerpo se deja caer hacia delante y se atrapa con la otra pierna. Hay que resolver a la vez:

1. Sostener el peso con una rodilla que tiende a doblarse.
2. Que el tronco no se vaya, aunque la cadera tire de él.
3. Empujar con la pantorrilla justo antes de despegar.
4. Doblar la rodilla de la otra pierna para no arrastrar el pie, y frenarla a tiempo.
5. Decidir dónde pisar según la velocidad.

Y todo llega tarde: la señal tarda en ir del pie a la médula y volver. En el modelo son 35 ms para el tobillo, 20 para la rodilla y 10 para la cadera (elegidos por nosotros, del orden de los medidos).

### El calendario de los músculos **[modelo]**

Fuerza de cada músculo, en % de su máximo. Cada columna es una décima del ciclo, desde que un talón pisa hasta que vuelve a pisar (1,27 s).

| | 0-10 | 10-20 | 20-30 | 30-40 | 40-50 | 50-60 | 60-70 | 70-80 | 80-90 | 90-100 |
|---|---|---|---|---|---|---|---|---|---|---|
| Glúteo | 9 | **44** | 14 | 11 | 7 | 5 | 6 | 4 | 2 | 3 |
| Isquios | 6 | **56** | 33 | 26 | 10 | 6 | 5 | 22 | 16 | 9 |
| Sóleo | 1 | 2 | 3 | 7 | 16 | 41 | **83** | **77** | 31 | 6 |
| Psoas | 1 | 7 | 13 | 14 | 34 | 37 | 26 | **62** | 53 | 19 |
| Recto | 1 | 1 | 1 | 1 | 2 | 2 | 2 | 8 | **29** | 10 |
| Tibial | 18 | 14 | 15 | 12 | 10 | 8 | 5 | 4 | 8 | 17 |
| Rodilla (grados) | 3 | 10 | 2 | 4 | 0 | 0 | -3 | 1 | 29 | **57** |

Se lee así: al pisar, glúteo e isquios frenan el tronco. El cuerpo pasa por encima del pie. El sóleo empuja. El psoas lanza la pierna y la rodilla se dobla.

## 2. Cómo está hecha la red

- **Entradas:** fuerza de cada tendón, largo de cada fibra, ángulo de la rodilla, giro del tronco, peso en cada pie.
- **Salidas:** la orden a 8 músculos por pierna.
- **Dos juegos de pesos:** uno para la pierna que apoya y otro para la que vuela. El propio suelo decide cuál manda.
- **De dónde parte:** del modelo de reflejos de Geyer y Herr, que Song y Geyer ampliaron a diez grupos de reflejos y 82 parámetros. [1]
- **Cómo aprende:** se prueban 32 versiones, se quedan las mejores y se mezclan (CMA-ES, el mismo método que usan ellos). Corre en esta computadora.

No es una red profunda: es una sola capa con conexiones elegidas según la anatomía. Lo que se aprende es cuánto pesa cada conexión.

### Lo que aprendió mal por el camino

| Trampa | Cómo se cerró |
|---|---|
| Quedarse parada: así no se cae | Si no avanza, cuenta como caída |
| Andar sobre los talones con el tobillo trabado | Ese apoyo cuenta como caída |
| Aprenderse de memoria un solo temblor | Cada intento se prueba con varios |

## 3. El derrame

Un derrame corta parte de la señal que baja del cerebro a un lado del cuerpo. En el modelo se puede cambiar cuánta orden llega al lado izquierdo y cuánto exageran sus reflejos de estirar.

24 pruebas de 15 s en cada caso, con temblores que la red nunca vio **[modelo]**:

| Caso | Aguanta | Velocidad | Paso izq. / der. | Sóleo izq. / der. |
|---|---|---|---|---|
| Sana | 20 de 24 | 0,79 m/s | 0,52 / 0,54 m | 3648 / 3421 N |
| Sana, con más práctica (control) | 22 de 24 | 0,71 | 0,50 / 0,52 | 3720 / 3659 |
| Llega el 80 %, sin practicar | **0 de 24** | se cae a los 1,9 s | | |
| Control con más práctica, llega el 80 % | **0 de 24** | se cae a los 1,5 s | | |
| Llega el 80 %, practicó con la lesión | **21 de 24** | 0,60 | 0,45 / 0,36 | 2517 / 3346 |
| 80 % y reflejos 1,5 veces, sin practicar | **0 de 24** | se cae a los 1,9 s | | |
| 80 % y reflejos 1,5 veces, practicó | **22 de 24** | 0,66 | 0,49 / 0,38 | 2544 / 3737 |
| Llega el 60 %, sin practicar | **0 de 24** | se cae a los 1,3 s | | |
| Llega el 60 %, practicó | **21 de 24** | 0,70 | 0,57 / 0,41 | 441 / 3807 |

**La fila de control importa.** La red sana con más práctica también se cae con la lesión. Lo que salva a la otra no es haber entrenado más, sino haber entrenado con la lesión puesta.

### Qué cambia en el paso recuperado

- El sóleo dañado llega al 42 % de su fuerza; en el otro lado, al 71 %.
- El ciclo se alarga de 1,27 a 1,56 s.
- La rodilla dañada se dobla menos al volar: 36 grados de media en su mejor décima, contra 57 en la red sana.

### Si la señal vuelve de golpe

La red que aprendió con el 80 % se cae si de pronto recibe el 90 o el 100 % (0 de 12 en los dos). Lo aprendido vale para la señal que había. En el modelo, señal y práctica tienen que subir juntas.

### El control por grupos

Un derrame no solo debilita. También corta la vía fina que mueve cada músculo por su cuenta. Quedan vías más burdas, que mueven grupos enteros. En el brazo se describe así, aunque no pudimos comprobar la fuente [6]; llevarlo a la pierna es una suposición nuestra.

En el modelo, una parte de la orden (la **mezcla**) deja de ir a cada músculo y va a su grupo:

- **Estirar:** glúteo, recto, vastos, gemelo y sóleo.
- **Doblar:** psoas, isquios y tibial.

| Señal | Mezcla | Sin practicar | Después de practicar | Paso izq. / der. | Sóleo izq. / der. |
|---|---|---|---|---|---|
| 80 % | 20 % | 0 de 24 | **24 de 24** | 0,52 / 0,39 m | 672 / 3886 N |
| 80 % | 40 % | 0 de 24 | **22 de 24** | 0,55 / 0,37 | 622 / 3775 |
| 100 % | 20 % | 0 de 24 | **24 de 24** | 0,51 / 0,59 | 3329 / 3673 |

No sirve para ordenar qué daño es peor: el primer caso falló 24 de 24 en su primer entrenamiento y solo salió al partir de lo que ya sabía otra red. El resultado depende mucho de por dónde empieza a aprender.

**Órdenes básicas** (hasta explicar el 90 % de cada músculo):

| | Pierna dañada | Otra pierna |
|---|---|---|
| Sana (dos redes) | 4 y 5 | 4 y 5 |
| Solo debilidad, 80 % | 4 | 4 |
| Con mezcla (las tres redes) | **3, 3 y 4** | 5, 5 y 5 |
| Personas, media [3] | 2,7 | 3,5 |

La mezcla la pusimos nosotros, así que podía ser un resultado regalado. Lo comprobamos mezclando en el papel las órdenes de redes que caminan, sin practicar: siguen saliendo 4. Bajan a 3 al reaprender. Aun así la mezcla ya empuja en esa dirección: es un indicio, no una prueba.

Repetimos el conteo en todas las redes reentrenadas que caminan, no solo en las elegidas: las de [más abajo](#practicar-con-más-temblores) y otras tres por caso, de 30 minutos con 4 temblores. En la pierna dañada:

| Caso | Redes | Órdenes básicas |
|---|---|---|
| 80 % y mezcla 40 % | 5 | 2, 2, 2, 3 y 3 |
| 100 % y mezcla 20 % | 9 | 3 en seis; 4, 5 y 5 en las otras |
| 60 % sin mezcla | 9 | 3 en una; 4 o 5 en las otras ocho |

Con mezcla bajan a 3 o menos 11 de 14 redes; sin ella, 1 de 9. La tendencia se repite, pero una sola red puede salirse de ella.

Con más daño (80 % y 40 %) el paso también cambia: la pierna dañada suelta el peso antes, cerca del 60 % del ciclo, y la otra carga hasta el 70 %. La rodilla dañada se dobla 39 grados al volar y la otra 61 (medias por décima de ciclo).

### Cuánto aguanta sin parar

Todo lo anterior son paseos de 15 s. Al dejarlo seguir **[modelo]**:

| Paso (el de la app) | Con el gasto viejo | Con el gasto corregido |
|---|---|---|
| Sano, `sano_largo.txt` | 105 a 141 s | más de 900 s (4 de 4; ahí se paró la prueba) |
| Recuperado, `n20.txt.media` | 27 a 45 s | 89 a 164 s (8 intentos) |
| Derrame sin practicar, con los pesos sanos | 1 s | 1 s (4 intentos) |

**Qué estaba mal.** El modelo gastaba 5,7 J por kilo y metro. En personas sanas se miden 2,4 ± 0,4 netos, a 1,2 m/s ([Das Gupta 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6620279)). Tres ajustes, solo al caminar, en `Camina.h`:

- `precio = 0,5`: lo que cuesta tirar. Ajustado para que el total dé 2,5.
- `alarga = 0,3`: lo que cuesta mientras la fibra se estira frenando. **Supuesto**: no pudimos leer los artículos que lo miden.
- `calma = 0,5`: solo se junta lactato si falta más de la mitad de la reserva rápida. **Supuesto.**

La comparación no es exacta: el modelo anda a 0,65 m/s, casi la mitad de rápido, y solo cuenta los músculos de las piernas.

**Por qué el recuperado sí se cansa.** Se le agota la pierna buena. La activación media de su psoas es del 59 %, contra el 29 % en la pierna dañada, porque compensa. A los 110 s es el único músculo que ha perdido fuerza (10 %). Gasta 3,3 J por kilo y metro, un tercio más que el sano.

**Lo que no funcionó.** Reentrenarlo 45 minutos con la puntuación corregida dio una red peor (25 a 95 s). Solo hubo 31 generaciones, y la de mejor nota caía a los 4 a 15 s en pruebas nuevas: se había aprendido las 4 pruebas del entrenamiento.

**Los otros tres casos.** 8 intentos de hasta 300 s, con cansancio. Ninguno llega a los 300:

| Caso | Red anterior | Red nueva |
|---|---|---|
| 60 % | 2 a 39 s | 8 a 237 s |
| 80 % y mezcla 40 % | 5 a 33 s | 5 a 137 s |
| 100 % y mezcla 20 % | 10 a 38 s | 57 a 246 s |

### Practicar con más temblores

Para ver si aprenderse las 4 pruebas era el problema, entrenamos cada caso con 4 y con 16 temblores: tres semillas, 45 minutos cada una, el mismo punto de partida (`sano_largo.txt`) y la puntuación corregida. Cuántas de 200 pruebas nuevas de 30 s aguanta cada red **[modelo]**:

| Caso | Red anterior | Con 4 temblores | Con 16 temblores |
|---|---|---|---|
| 60 % | 36 | 43, 126 y 45 | 72, **187** y 40 |
| 80 % y mezcla 40 % | 46 | 0, 0 y 95 | 0, 0 y **167** |
| 100 % y mezcla 20 % | 31 | 140, 129 y 126 | 197, 194 y **199** |

- Con 16 sale mejor en 6 de las 9 parejas, empata en 2 (las dos se caen siempre) y pierde en 1. Donde más se nota es en el tercer caso.
- El tiempo fue el mismo, así que con 16 hubo menos generaciones, a veces la mitad. Aun así salió mejor.
- Con el 60 % el resultado sigue dependiendo de la semilla.
- Con el 80 % y mezcla del 40 % fallan dos de tres semillas, con 4 y con 16. Más temblores no lo arregla y no sabemos la causa.
- En `pesos/` están las marcadas en negrita. Como se eligieron con esas mismas pruebas, las medimos en otras 200 que no se habían usado: 184, 154 y 200. Las anteriores, en esas mismas: 43, 46 y 38.
- La red anterior y las nuevas no se diferencian solo en los temblores: también cambian la puntuación, el punto de partida y las horas. No sabemos cuánto aporta cada cosa.

Los números cambian de una computadora a otra: la red anterior del tercer caso aguanta 12, 11 o 17 de 24 según dónde se mida. Compara siempre en la misma.

### Un fallo nuestro en la puntuación

Hasta el 27 de diciembre, caerse al final de la prueba puntuaba mejor que no caerse. Está corregido, pero de las redes de este documento **solo `sano_largo.txt`, `g60`, `n40` e `y20` se entrenaron sin ese fallo**. Los tres últimos eran los casos que habían salido mal, y mejoraron al repetirlos. Tampoco los tomes como el límite de la recuperación.

## 4. Comparado con personas

| Medido en personas | ¿Sale en el modelo? |
|---|---|
| Quienes menos empujan con la pierna afectada tienden a dar con ella pasos más largos. No ocurre en todos. [2] | **Sí** |
| La velocidad baja y el paso se vuelve desigual. [3] | **Sí** |
| Un reflejo exagerado en recto o vastos puede dejar la rodilla rígida (también es una simulación). [4] | No probado por separado |
| Las piernas sanas suelen necesitar 4 órdenes básicas: el 55 % necesitó 4 y el 37,5 % necesitó 3. [3] | **Parecido**: 4 o 5 según la red |
| En la pierna afectada esas órdenes se mezclan: el 45 % necesitó 2 y el 36 % necesitó 3. [3] | Con solo debilidad, **no**. Con control por grupos, **a menudo**: 3 o menos en 11 de 14 redes |
| El 95 % llegó a su mejor marcha en 11 semanas (804 pacientes; dato leído solo en un resumen). [5] | No se puede comparar: el modelo no tiene semanas |

Que las órdenes se mezclen no sale de debilitar la señal. Hizo falta quitar el control por separado.

## 5. Lo que no hay que creerle

- Es más frágil que una persona: no tiene brazos que ayuden, ni vista, ni bastón, ni reserva de neuronas. Que se caiga con el 80 % no dice que un paciente se caiga con el 80 %.
- Se mueve en un plano: no puede caerse de lado.
- Va lento: pedimos 1,25 m/s y da 0,71.
- Casi no usa el gemelo ni los vastos, que en una persona sí trabajan.
- El pie vuela con la punta caída (hasta 30 grados).
- El sóleo empuja hacia el 65 % del ciclo, tarde para una persona.
- El 60 % y las mezclas de 80/40 y 100/20 muestran la mejor de tres redes, no la típica. Los demás casos vienen de un solo entrenamiento. Otro podría encontrar un paso distinto.
- La red sana aún se cae en 2 de cada 24 pruebas. Que un caso con derrame saque 24 de 24 no significa que camine mejor: entrenó más.

## 6. Lo que sigue

1. Repetir con varios entrenamientos los casos que faltan (80 %, 80 % con reflejos exagerados, y 80 % con mezcla del 20 %), y averiguar por qué el 80 % con mezcla del 40 % falla en dos de tres.
2. Subir la señal poco a poco mientras practica, como una recuperación por semanas.
3. Que use gemelo y vastos, y que levante la punta del pie.
4. Entrenar con derrame y músculos cansados, para que reparta mejor el esfuerzo entre las dos piernas.

Ya está en la app: modo Cuerpo, panel Caminar.

## 7. Repetirlo

La red, `Camina.h`, vive en `Source/BodyDesign`, para que la app y estas pruebas usen la misma. En esta carpeta: `aguanta.cpp` (cuánto camina sin parar), `gasto.cpp` (la energía de cada músculo), `pesos.py` (pasa los pesos a la app), `entrena.cpp`, `mide.cpp` (las tablas), `ciclo.cpp` (el calendario), `vuelca.cpp` y `nmf.py` (contar órdenes), y `pesos/`.

Usa `Esqueleto.h` y `Musculo.h` de `Source/BodyDesign`. Se compila con `g++ -O3 -march=native -std=c++17 -static -I. -I../Source/BodyDesign`; a `ciclo.cpp` se le añade `-include array`.

| Archivo de `pesos/` | Qué es |
|---|---|
| `sano.txt` | la red sana |
| `s100.txt.media` | la sana con más práctica |
| `r80.txt.media` | recuperada con el 80 % |
| `r80e.txt.media` | recuperada con el 80 % y reflejos exagerados |
| `g60.txt.media` | caso grave, 60 % |
| `n20.txt.media` | 80 % y mezcla 20 % |
| `n40.txt.media` | 80 % y mezcla 40 % |
| `y20.txt.media` | 100 % y mezcla 20 % |
| `sano_largo.txt` | la sana de la app, entrenada también con músculos cansados |
| `talones.txt` | la que andaba de talones |

Ejemplo: `mide pesos/r80.txt.media 15 24 .8 1` (pesos, segundos, pruebas, orden que llega, reflejo). Un número más al final es la mezcla.

Las tres redes nuevas salen de `entrena semilla 9 2700 15 .1 salida.txt pesos/sano_largo.txt 16 llega 1 1 mezcla`, con semilla 12 para `g60` y 13 para `n40` e `y20`; aquí se guarda `salida.txt.media`. El límite es de tiempo, así que otra computadora hará más o menos generaciones y no dará la misma red (aquí fueron 569, 614 y 373).

`aguanta` acepta al final la orden que llega y la mezcla: `aguanta y20 pesos/y20.txt.media 0 8 300 1 .2`.

El video `caminando.mp4` lo dibuja `video.py`, sin abrir ventana, con los paseos que saca `pista.cpp`. Su tercera parte es el caso del 80 % con mezcla del 20 %.

## Fuentes

1. Song y Geyer, 2015. [Artículo](https://www.ri.cmu.edu/app/uploads/2017/11/SongGeyer15JPhysiol.pdf). Leído.
2. Balasubramanian y otros, 2007. [Artículo](https://sites.utexas.edu/neptune/wp-content/uploads/sites/6031/2020/07/apmr881.pdf). Leído solo el resumen.
3. Clark y otros, 2010: 55 personas tras un derrame y 20 sanas. [Artículo](https://pmc.ncbi.nlm.nih.gov/articles/PMC2822696). Leído en parte.
4. Jansen y otros, 2014. [Artículo](https://pmc.ncbi.nlm.nih.gov/articles/PMC4030738). Leído en parte.
5. Estudio de Copenhague. [Resumen](https://pubmed.ncbi.nlm.nih.gov/7811170/). No pude abrirlo; el dato viene del buscador.
6. Vías del tronco del cerebro tras un derrame, en el brazo. **Sin comprobar:** la idea viene del resumen de un buscador y no pude abrir los artículos. Candidatos: [uno](https://pmc.ncbi.nlm.nih.gov/articles/PMC3544866), [dos](https://pmc.ncbi.nlm.nih.gov/articles/PMC5878212) y [tres](https://pmc.ncbi.nlm.nih.gov/articles/PMC6021513).
